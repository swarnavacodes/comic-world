"""Provider-specific prompt assembly from canonical comic data.

Canonical data lives in :mod:`comic_crew.schemas`. This module is the only
place that knows how to turn that data into a text-to-image prompt. Swapping
providers should not require touching story, continuity, or character logic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence

from .references import (
    apply_reference_bundle,
    build_reference_bundle,
    render_panel_reference_section,
)
from .schemas import (
    CharacterPanelState,
    CharacterSheet,
    ComicPanel,
    ComicScriptOutput,
    EnvironmentReference,
    PropReference,
)


@dataclass(frozen=True)
class PromptProviderConfig:
    """Capabilities and formatting rules for an image-generation provider."""

    name: str
    supports_reference_images: bool = False
    supports_lettering: bool = False
    include_palette: bool = True
    clause_separator: str = "; "


PROVIDERS: Dict[str, PromptProviderConfig] = {
    "generic": PromptProviderConfig(name="generic"),
    "google_flow": PromptProviderConfig(
        name="google_flow", supports_reference_images=True
    ),
    "sdxl": PromptProviderConfig(name="sdxl"),
}

DEFAULT_PROVIDER = "generic"

_LETTERING_PATTERN = re.compile(
    r"(?i)\b("
    r"speech\s*bubbles?|speech\s*balloons?|word\s*balloons?|caption[s]?|"
    r"lettering|sound\s*effects?|sfx|dialogue|watermarks?|title\s*card|"
    r"text\s+of\s+any\s+kind|panel\s*borders?"
    r")\b"
)

_NO_LETTERING = (
    "no speech bubbles, no captions, no lettering, no text, no watermarks, "
    "no panel borders"
)

_DEFAULT_NEGATIVE = (
    "no extra fingers, no deformed hands, no duplicate characters, "
    "no inconsistent character design"
)


def get_provider(name: str | None) -> PromptProviderConfig:
    """Resolve a provider name, falling back to the generic provider."""
    if not name:
        return PROVIDERS[DEFAULT_PROVIDER]
    return PROVIDERS.get(name.strip().lower(), PROVIDERS[DEFAULT_PROVIDER])


def contains_lettering_terms(text: str) -> bool:
    """Return True when a prompt includes *positive* lettering instructions.

    Negative constraints such as ``no captions`` are expected in every prompt
    and must not be reported as lettering leakage.
    """
    if not text:
        return False
    for clause in _split_clauses(text):
        lowered = clause.lower()
        if lowered.startswith("no "):
            continue
        cleaned = re.sub(
            r"\bno\s+(speech\s*bubbles?|speech\s*balloons?|word\s*balloons?|"
            r"captions?|lettering|sound\s*effects?|sfx|dialogue|watermarks?|"
            r"text|panel\s*borders?)\b",
            "",
            lowered,
        )
        if _LETTERING_PATTERN.search(cleaned):
            return True
    return False


def strip_lettering_terms(text: str) -> str:
    """Remove lettering-related clauses while preserving visual instructions."""
    if not text:
        return ""
    clauses = _split_clauses(text)
    kept = [
        clause
        for clause in clauses
        if clause.lower().startswith("no ") or not _LETTERING_PATTERN.search(clause)
    ]
    return _join(kept)


def _split_clauses(text: str) -> List[str]:
    return [part.strip() for part in re.split(r"[;\n]+", text) if part.strip()]


def _dedupe(clauses: Iterable[str]) -> List[str]:
    seen: set[str] = set()
    output: List[str] = []
    for clause in clauses:
        cleaned = re.sub(r"\s+", " ", clause).strip(" ,.;")
        if not cleaned:
            continue
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)
        output.append(cleaned)
    return output


def _join(clauses: Sequence[str], separator: str = "; ") -> str:
    return separator.join(_dedupe(clauses))


def _character_clause(
    character: CharacterSheet,
    *,
    include_palette: bool,
) -> str:
    parts = [f"{character.name} ({character.id}): {character.visual_tokens}"]
    if character.anatomy:
        parts.append(f"anatomy: {character.anatomy}")
    if include_palette and character.palette:
        parts.append(f"palette: {', '.join(character.palette)}")
    if character.distinctive_features:
        parts.append(
            "distinctive features: " + ", ".join(character.distinctive_features)
        )
    if character.default_visual_style:
        parts.append(character.default_visual_style)
    return " | ".join(parts)


def _character_state_clause(state: CharacterPanelState) -> str:
    labels = (
        ("expression", state.expression),
        ("pose", state.pose),
        ("gesture", state.gesture),
        ("position", state.position),
        ("emotional state", state.emotional_state),
        ("temporary appearance", state.temporary_appearance),
    )
    parts = [f"scene state for {state.character_id}"]
    parts.extend(f"{label}: {value}" for label, value in labels if value)
    return " | ".join(parts)


def _environment_clause(environment: EnvironmentReference) -> str:
    parts = [f"location {environment.name} ({environment.id})"]
    if environment.visual_tokens:
        parts.append(environment.visual_tokens)
    if environment.layout:
        parts.append(f"layout: {environment.layout}")
    if environment.light_sources:
        parts.append("fixed light sources: " + ", ".join(environment.light_sources))
    return " | ".join(parts)


def _prop_clause(prop: PropReference, state: str = "") -> str:
    parts = [f"prop {prop.name} ({prop.id})"]
    if prop.visual_tokens:
        parts.append(prop.visual_tokens)
    if state and prop.states.get(state):
        parts.append(f"state: {state} - {prop.states[state]}")
    elif state:
        parts.append(f"state: {state}")
    return " | ".join(parts)


def _continuity_clause(panel: ComicPanel) -> str:
    continuity = panel.continuity
    if continuity is None:
        return ""
    parts: List[str] = []
    positions = [
        f"{character_id}: {position}"
        for character_id, position in continuity.character_positions.items()
    ]
    if positions:
        parts.append("character positions: " + ", ".join(sorted(positions)))
    orientations = [
        f"{character_id}: {orientation}"
        for character_id, orientation in continuity.character_orientations.items()
    ]
    if orientations:
        parts.append("character orientation: " + ", ".join(sorted(orientations)))
    if continuity.lighting_state:
        parts.append(f"lighting state: {continuity.lighting_state}")
    if continuity.weather:
        parts.append(f"weather: {continuity.weather}")
    return " | ".join(parts)


def assemble_panel_prompt(
    script: ComicScriptOutput,
    panel: ComicPanel,
    *,
    provider: str | PromptProviderConfig = DEFAULT_PROVIDER,
    include_lettering: bool = False,
) -> tuple[str, str]:
    """Build ``(positive_prompt, negative_prompt)`` for one panel.

    Only panel-relevant canonical references are included. Dialogue, captions,
    and SFX are never included unless ``include_lettering`` is explicitly set.
    """
    config = provider if isinstance(provider, PromptProviderConfig) else get_provider(
        provider
    )
    characters = script.character_map()
    environments = script.environment_map()
    props = script.prop_map()

    clauses: List[str] = []

    art_bible = script.art_bible
    if art_bible and art_bible.global_style:
        clauses.append(art_bible.global_style)
        if art_bible.linework:
            clauses.append(f"linework: {art_bible.linework}")
        if config.include_palette and art_bible.palette:
            clauses.append("locked palette: " + ", ".join(art_bible.palette))
    else:
        clauses.append(script.art_style_guide)

    for character_id in panel.character_ids:
        character = characters.get(character_id)
        if character is not None:
            clauses.append(
                _character_clause(character, include_palette=config.include_palette)
            )

    for state in panel.character_states:
        clauses.append(_character_state_clause(state))

    environment = environments.get(panel.environment_id)
    if environment is not None:
        clauses.append(_environment_clause(environment))

    for prop_id in panel.prop_ids:
        prop = props.get(prop_id)
        if prop is None:
            continue
        state = ""
        if panel.continuity is not None:
            state = panel.continuity.prop_states.get(prop_id, "")
        clauses.append(_prop_clause(prop, state))

    if panel.composition is not None:
        composition = panel.composition
        if composition.dominant_visual_idea:
            clauses.append(
                f"dominant visual idea: {composition.dominant_visual_idea}"
            )
        if composition.focal_point:
            clauses.append(f"focal point: {composition.focal_point}")
        if composition.secondary_details:
            clauses.append(
                "secondary details: " + ", ".join(composition.secondary_details)
            )
        if composition.emotion:
            clauses.append(f"emotional read: {composition.emotion}")

    clauses.extend(
        [
            f"framing: {panel.panel_layout}",
            f"camera: {panel.camera_shot_and_angle}",
            f"lighting: {panel.lighting_and_mood}",
            f"action: {panel.visual_action}",
        ]
    )

    continuity_clause = _continuity_clause(panel)
    if continuity_clause:
        clauses.append(continuity_clause)

    if include_lettering:
        if panel.lettering is not None and panel.lettering.combined():
            clauses.append(
                "lettering overlay: " + " / ".join(panel.lettering.combined())
            )
    else:
        clauses.append(_NO_LETTERING)

    positive = _join(clauses, config.clause_separator)
    positive = strip_lettering_terms(positive) if not include_lettering else positive

    reference_section = render_panel_reference_section(script, panel)
    if reference_section:
        positive = f"{positive}\n\n{reference_section}"

    negative_parts = [_DEFAULT_NEGATIVE]
    if art_bible is not None:
        negative_parts.extend(art_bible.negative_rules)
    if not include_lettering:
        negative_parts.append(_NO_LETTERING)
    negative = _join(negative_parts, config.clause_separator)
    return positive, negative


def assemble_all_prompts(
    script: ComicScriptOutput,
    *,
    provider: str | PromptProviderConfig = DEFAULT_PROVIDER,
    include_lettering: bool = False,
) -> ComicScriptOutput:
    """Return a copy of ``script`` with every panel prompt rebuilt canonically."""
    config = provider if isinstance(provider, PromptProviderConfig) else get_provider(
        provider
    )
    updated = script.model_copy(deep=True)
    if updated.reference_manifest is None:
        apply_reference_bundle(
            updated,
            build_reference_bundle(updated, provider=config.name),
        )
    for panel in updated.panels:
        positive, negative = assemble_panel_prompt(
            updated, panel, provider=config, include_lettering=include_lettering
        )
        panel.image_generation_prompt = positive
        panel.negative_prompt = negative
        panel.provider = config.name
        required = (
            updated.reference_manifest.for_panel(panel.panel_number)
            if updated.reference_manifest is not None
            else []
        )
        panel.reference_images = [
            asset.file_name or asset.label for asset in required
        ]
    return updated
