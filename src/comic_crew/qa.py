"""Deterministic quality-control checks for canonical comic scripts.

The LLM Prompt QA agent produces creative findings. This module complements it
with reproducible, testable checks for mechanical contradictions so the same
issues are caught on every run.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from . import config
from .prompts import (
    assemble_all_prompts,
    contains_lettering_terms,
    strip_lettering_terms,
)
from .schemas import (
    ComicPanel,
    ComicScriptOutput,
    QAFinding,
    QAReport,
    SEVERITY,
)

_ANIMAL_KEYWORDS = (
    "tiger",
    "wolf",
    "beast",
    "creature",
    "serpent",
    "dragon",
    "animal",
    "quadruped",
    "humanoid",
    "monster",
)

_AMBIGUITY_MARKERS = (" or ", "ambiguous", "unknown", "unclear", "tbd")

_LIGHTING_CONTRADICTIONS = (
    ("daylight", "night"),
    ("sunlight", "moonlight"),
    ("noon", "midnight"),
    ("bright", "pitch-black"),
)

PROMPT_CATEGORIES = {
    "prompt_lettering",
    "prompt_duplication",
    "prompt_missing_character",
    "prompt_spatial_continuity",
    "prompt_palette",
    "contradictory_lighting",
    "empty_prompt",
}


class _Findings:
    def __init__(self) -> None:
        self.items: List[QAFinding] = []

    def add(
        self,
        *,
        category: str,
        severity: SEVERITY,
        description: str,
        panel_number: Optional[int] = None,
        why_it_matters: str = "",
        recommended_correction: str = "",
        human_approval_required: bool = False,
        auto_fixed: bool = False,
    ) -> QAFinding:
        finding = QAFinding(
            issue_id=f"QA-{len(self.items) + 1:03d}",
            category=category,
            severity=severity,
            panel_number=panel_number,
            description=description,
            why_it_matters=why_it_matters,
            recommended_correction=recommended_correction,
            human_approval_required=human_approval_required,
            auto_fixed=auto_fixed,
        )
        self.items.append(finding)
        return finding


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _mentions(text: str, value: str) -> bool:
    if not value or len(value.strip()) < 3:
        return False
    return re.search(rf"\b{re.escape(value.strip())}\b", text or "", re.IGNORECASE) is not None


def _duplicate_clause_count(prompt: str) -> int:
    clauses = [c.strip().lower() for c in re.split(r"[;\n]+", prompt or "") if c.strip()]
    return len(clauses) - len(set(clauses))


def _panel_provider(script: ComicScriptOutput) -> str:
    for panel in script.panels:
        if panel.provider:
            return panel.provider
    return config.DEFAULT_PROMPT_PROVIDER


def _check_references(script: ComicScriptOutput, findings: _Findings) -> None:
    character_ids = set(script.character_map())
    environment_ids = set(script.environment_map())
    prop_ids = set(script.prop_map())

    for panel in script.panels:
        for character_id in panel.character_ids:
            if character_id not in character_ids:
                findings.add(
                    category="unknown_character_reference",
                    severity="critical",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} references unknown character "
                        f"'{character_id}'."
                    ),
                    why_it_matters="The prompt cannot lock a character that has no canonical sheet.",
                    recommended_correction=(
                        "Add the character to the cast or remove the reference."
                    ),
                    human_approval_required=True,
                )
        if panel.environment_id and panel.environment_id not in environment_ids:
            findings.add(
                category="unknown_environment_reference",
                severity="critical",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} references unknown environment "
                    f"'{panel.environment_id}'."
                ),
                recommended_correction="Define the environment or use an existing ID.",
                human_approval_required=True,
            )
        for prop_id in panel.prop_ids:
            if prop_id not in prop_ids:
                findings.add(
                    category="unknown_prop_reference",
                    severity="major",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} references unknown prop "
                        f"'{prop_id}'."
                    ),
                    recommended_correction="Define the prop or remove the reference.",
                )


def _check_characters(
    script: ComicScriptOutput,
    findings: _Findings,
    *,
    auto_fix: bool,
) -> None:
    used_ids = {cid for panel in script.panels for cid in panel.character_ids}
    for character in script.characters:
        if any(
            _mentions(panel.visual_action, character.name) for panel in script.panels
        ):
            used_ids.add(character.id)

    for character in script.characters:
        anatomy = (character.anatomy or "").strip()
        combined = f"{character.name} {character.visual_tokens}".lower()
        looks_nonhuman = any(keyword in combined for keyword in _ANIMAL_KEYWORDS)
        ambiguous = any(marker in anatomy.lower() for marker in _AMBIGUITY_MARKERS)
        if (looks_nonhuman and not anatomy) or ambiguous:
            findings.add(
                category="ambiguous_anatomy",
                severity="critical",
                description=(
                    f"Character '{character.name}' has an ambiguous or missing "
                    "canonical anatomy definition."
                ),
                why_it_matters=(
                    "Image models may switch between quadrupedal, humanoid, or "
                    "transforming interpretations across panels."
                ),
                recommended_correction=(
                    "Lock one anatomy (for example 'quadrupedal, 2.4 m at the "
                    "shoulder') and forbid transformations unless scripted."
                ),
                human_approval_required=True,
            )

        palette = {color.lower() for color in (script.art_bible.palette if script.art_bible else [])}
        extra_colors = [
            color
            for color in character.palette
            if palette and color.lower() not in palette
        ]
        if extra_colors:
            findings.add(
                category="palette_drift",
                severity="suggestion",
                description=(
                    f"Character '{character.name}' uses colors outside the locked "
                    f"Art Bible palette: {', '.join(extra_colors)}."
                ),
                why_it_matters=(
                    "Additional character colors can break the global palette unless "
                    "they are explicitly approved as identity accents."
                ),
                recommended_correction=(
                    "Approve these as intentional character accents or map them to "
                    "Art Bible swatches."
                ),
                human_approval_required=True,
            )

        if character.id not in used_ids:
            findings.add(
                category="unused_character",
                severity="info",
                description=(
                    f"Character '{character.name}' ({character.id}) is defined but "
                    "never appears visually in any panel."
                ),
                why_it_matters=(
                    "This may be intentional foreshadowing; confirm it is not a "
                    "missing visual reference."
                ),
                recommended_correction=(
                    "Keep as intentional foreshadowing, or add a panel reference if "
                    "the character must be seen."
                ),
                human_approval_required=True,
            )

    for panel in script.panels:
        action = panel.visual_action or ""
        for character in script.characters:
            if _mentions(action, character.name) and character.id not in panel.character_ids:
                fixed = False
                if auto_fix:
                    panel.character_ids.append(character.id)
                    fixed = True
                findings.add(
                    category="missing_character_reference",
                    severity="major",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} stages '{character.name}' in "
                        "the action but does not reference the character ID."
                    ),
                    why_it_matters=(
                        "The prompt assembler cannot inject locked visual tokens for "
                        "a character that is only named in prose."
                    ),
                    recommended_correction=(
                        f"Add '{character.id}' to the panel's character_ids."
                    ),
                    auto_fixed=fixed,
                )

        combined_lettering = " ".join(
            panel.lettering.combined() if panel.lettering else panel.dialogue_and_sfx
        )
        for character in script.characters:
            if (
                _mentions(combined_lettering, character.name)
                and character.id not in panel.character_ids
            ):
                findings.add(
                    category="offpanel_character_mention",
                    severity="info",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} mentions '{character.name}' in "
                        "lettering but does not depict them."
                    ),
                    why_it_matters=(
                        "Off-panel voices and foreshadowing are valid, but should be "
                        "confirmed by the writer."
                    ),
                    recommended_correction=(
                        "Confirm the off-panel mention is intentional."
                    ),
                )


def _check_composition(
    script: ComicScriptOutput,
    findings: _Findings,
    *,
    auto_fix: bool,
) -> None:
    for panel in script.panels:
        composition = panel.composition
        if composition is None:
            findings.add(
                category="missing_composition",
                severity="minor",
                panel_number=panel.panel_number,
                description=f"Panel {panel.panel_number} has no composition intent.",
                why_it_matters="Layout can drift because the primary visual message is undefined.",
                recommended_correction="Add a dominant visual idea and focal point.",
            )
            continue

        if not composition.dominant_visual_idea.strip():
            fixed = False
            if auto_fix:
                composition.dominant_visual_idea = panel.visual_action.strip()
                fixed = True
            findings.add(
                category="missing_dominant_idea",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} has no dominant visual idea."
                ),
                why_it_matters="Panels without one dominant idea read as visual noise.",
                recommended_correction=(
                    "State the single idea the reader should notice first."
                ),
                auto_fixed=fixed,
            )

        if len(composition.secondary_details) > config.MAX_SECONDARY_DETAILS:
            findings.add(
                category="competing_visual_elements",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} has "
                    f"{len(composition.secondary_details)} secondary details "
                    f"(limit {config.MAX_SECONDARY_DETAILS})."
                ),
                why_it_matters=(
                    "Too many competing actions split attention and obscure the "
                    "story beat."
                ),
                recommended_correction=(
                    "Pick one dominant visual idea and move the remaining details "
                    "to other panels or background texture."
                ),
                human_approval_required=True,
            )

        if not composition.focal_point.strip():
            findings.add(
                category="missing_focal_point",
                severity="minor",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} does not define a focal point."
                ),
                recommended_correction="Name where the eye should land first.",
            )


def _check_prompts(
    script: ComicScriptOutput,
    findings: _Findings,
    *,
    auto_fix: bool,
    allow_lettering: bool = False,
) -> None:
    characters = script.character_map()
    environments = script.environment_map()
    palette = [color for color in (script.art_bible.palette if script.art_bible else []) if color]

    seen_prompts: Dict[str, int] = {}
    for panel in script.panels:
        prompt = panel.image_generation_prompt or ""
        if not prompt.strip():
            findings.add(
                category="empty_prompt",
                severity="critical",
                panel_number=panel.panel_number,
                description=f"Panel {panel.panel_number} has an empty image prompt.",
                recommended_correction="Assemble the prompt from canonical references.",
            )
            continue

        if not allow_lettering and contains_lettering_terms(prompt):
            fixed = False
            if auto_fix:
                panel.image_generation_prompt = strip_lettering_terms(prompt)
                fixed = True
            findings.add(
                category="prompt_lettering",
                severity="critical",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} prompt contains lettering or "
                    "dialogue instructions."
                ),
                why_it_matters=(
                    "Image models render distorted text and conflict with the "
                    "separate lettering stage."
                ),
                recommended_correction=(
                    "Remove bubbles, captions, SFX, and text; keep lettering in the "
                    "canonical script only."
                ),
                auto_fixed=fixed,
            )

        duplicate_clauses = _duplicate_clause_count(prompt)
        style_repeated = bool(
            script.art_style_guide
            and prompt.lower().count(script.art_style_guide.strip().lower()[:40]) > 1
        )
        if duplicate_clauses > config.MAX_DUPLICATE_CLAUSES or style_repeated:
            findings.add(
                category="prompt_duplication",
                severity="minor",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} prompt repeats clauses or the Art "
                    "Bible."
                ),
                why_it_matters="Repetition wastes tokens and can amplify conflicting details.",
                recommended_correction=(
                    "Assemble the prompt from canonical references once per panel."
                ),
            )

        for character_id in panel.character_ids:
            character = characters.get(character_id)
            if character is None:
                continue
            anchor = character.visual_tokens.strip()[:32].lower()
            if anchor and anchor not in prompt.lower():
                findings.add(
                    category="prompt_missing_character",
                    severity="major",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} prompt omits locked visual "
                        f"tokens for '{character.name}'."
                    ),
                    why_it_matters="Unlocked characters drift between panels.",
                    recommended_correction=(
                        "Include the canonical visual_tokens for every visible "
                        "character."
                    ),
                )

        environment = environments.get(panel.environment_id)
        if environment is not None:
            anchor = (environment.name or environment.id).strip().lower()
            if anchor and anchor not in prompt.lower() and not _mentions(
                prompt, environment.id
            ):
                findings.add(
                    category="prompt_spatial_continuity",
                    severity="minor",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} prompt does not identify the "
                        f"locked environment '{environment.name}'."
                    ),
                    why_it_matters="Without a location anchor the model invents new geometry.",
                    recommended_correction=(
                        "Include the environment visual tokens and layout."
                    ),
                )

        if palette and not any(color.lower() in prompt.lower() for color in palette):
            findings.add(
                category="prompt_palette",
                severity="minor",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} prompt contains none of the locked "
                    "Art Bible palette values."
                ),
                why_it_matters="Color drifts from the art bible between panels.",
                recommended_correction="Include at least the key palette anchors.",
            )

        lower_prompt = prompt.lower()
        conflicts = [
            (first, second)
            for first, second in _LIGHTING_CONTRADICTIONS
            if first in lower_prompt and second in lower_prompt
        ]
        if conflicts:
            described = ", ".join(f"'{a}' vs '{b}'" for a, b in conflicts)
            findings.add(
                category="contradictory_lighting",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} prompt asks for contradictory "
                    f"lighting: {described}."
                ),
                why_it_matters="Contradictory lighting produces incoherent renders.",
                recommended_correction="Keep one lighting state per panel.",
            )

        normalized = _normalize(prompt)
        if normalized in seen_prompts:
            findings.add(
                category="duplicate_panel_prompt",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} prompt is identical to panel "
                    f"{seen_prompts[normalized]}."
                ),
                why_it_matters="Distinct story beats require distinct compositions.",
                recommended_correction="Give each panel its own camera, action, and staging.",
            )
        else:
            seen_prompts[normalized] = panel.panel_number


def _check_art_bible_conflicts(
    script: ComicScriptOutput,
    findings: _Findings,
) -> None:
    """Detect global rules that arms race with per-panel or character notes."""
    art_bible = script.art_bible
    if art_bible is None:
        return
    global_text = " ".join(
        [
            art_bible.global_style,
            art_bible.linework,
            art_bible.atmosphere,
            *art_bible.lighting_rules,
            *art_bible.shadow_rules,
        ]
    ).lower()
    locked_two_sources = any(
        marker in global_text
        for marker in ("exactly two", "two-source", "two source", "only two")
    )
    if not locked_two_sources:
        return

    panel_text = " ".join(
        [
            panel.lighting_and_mood
            + " "
            + (panel.continuity.lighting_state if panel.continuity else "")
            for panel in script.panels
        ]
    ).lower()
    character_text = " ".join(
        character.visual_tokens for character in script.characters
    ).lower()
    third_source = any(
        marker in f"{panel_text} {character_text}"
        for marker in (
            "third practical",
            "third source",
            "third light",
            "third lighting",
        )
    )
    if third_source:
        findings.add(
            category="lighting_source_conflict",
            severity="major",
            description=(
                "The Art Bible locks exactly two light sources, but character or "
                "panel notes introduce a third practical/source."
            ),
            why_it_matters=(
                "A third source changes the lighting rig and can make panels "
                "inconsistent with the locked visual style."
            ),
            recommended_correction=(
                "Either approve the third practical as a named exception in the Art "
                "Bible or remove it from the panel/character notes."
            ),
            human_approval_required=True,
        )


def _check_reference_package(
    script: ComicScriptOutput,
    findings: _Findings,
) -> None:
    """Validate reference prompts and the panel reference manifest."""
    manifest = script.reference_manifest
    if manifest is None:
        return

    assets = manifest.by_id()
    for asset in manifest.assets:
        if not asset.prompt.strip():
            findings.add(
                category="empty_reference_prompt",
                severity="critical",
                description=f"Reference asset '{asset.asset_id}' has an empty prompt.",
                recommended_correction="Regenerate the reference prompt.",
            )
        if contains_lettering_terms(asset.prompt):
            findings.add(
                category="reference_prompt_lettering",
                severity="major",
                description=(
                    f"Reference asset '{asset.asset_id}' contains lettering or "
                    "dialogue instructions in its artwork prompt."
                ),
                recommended_correction=(
                    "Keep reference prompts visual; move text instructions to the "
                    "negative prompt only."
                ),
            )

    for panel in script.panels:
        required = manifest.panel_requirements.get(panel.panel_number, [])
        if not required:
            continue
        missing_assets = [asset_id for asset_id in required if asset_id not in assets]
        if missing_assets:
            findings.add(
                category="missing_reference_asset",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} requires reference assets that are "
                    f"not in the manifest: {', '.join(missing_assets)}."
                ),
                recommended_correction="Add the missing reference prompts to the manifest.",
            )
        if not panel.reference_images:
            findings.add(
                category="missing_panel_reference_instructions",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} has no reference-image list attached."
                ),
                recommended_correction=(
                    "List the full-body, face, environment, and prop references to "
                    "supply with this panel."
                ),
            )
        if "REFERENCE IMAGES TO PROVIDE" not in panel.image_generation_prompt.upper():
            findings.add(
                category="missing_reference_section",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} prompt lacks the "
                    "'REFERENCE IMAGES TO PROVIDE' section."
                ),
                why_it_matters=(
                    "Image models do not remember previous generations; the prompt "
                    "must state which references to supply."
                ),
                recommended_correction=(
                    "Append the reference-image manifest section to the panel prompt."
                ),
            )


def _check_continuity(
    script: ComicScriptOutput,
    findings: _Findings,
) -> None:
    previous: Optional[ComicPanel] = None
    for panel in script.panels:
        continuity = panel.continuity
        if continuity is None:
            findings.add(
                category="missing_continuity",
                severity="minor",
                panel_number=panel.panel_number,
                description=f"Panel {panel.panel_number} has no continuity state.",
                why_it_matters="Spatial and prop relationships can reset between panels.",
                recommended_correction=(
                    "Add character positions, prop states, and a transition."
                ),
            )
            previous = panel
            continue

        if not continuity.environment_id:
            findings.add(
                category="missing_environment",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} continuity has no environment ID."
                ),
                recommended_correction="Reference the canonical environment.",
            )

        if panel.panel_number > 1 and not continuity.transition_from_previous.strip():
            findings.add(
                category="missing_transition",
                severity="minor",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} has no transition from the "
                    "previous panel."
                ),
                why_it_matters="Unexplained cuts make movement and time feel impossible.",
                recommended_correction=(
                    "Describe the camera, character, or time transition."
                ),
            )

        for prop_id in panel.prop_ids:
            if prop_id not in continuity.prop_states:
                findings.add(
                    category="unstated_prop_state",
                    severity="minor",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} does not state the state of "
                        f"prop '{prop_id}'."
                    ),
                    recommended_correction="Record the prop state for continuity.",
                )

        if (
            panel.environment_id
            and continuity.environment_id
            and panel.environment_id != continuity.environment_id
        ):
            findings.add(
                category="environment_mismatch",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} uses environment "
                    f"'{panel.environment_id}' but its continuity state records "
                    f"'{continuity.environment_id}'."
                ),
                recommended_correction=(
                    "Make the panel and continuity environment IDs match."
                ),
            )

        if previous is not None and previous.continuity is not None:
            prev = previous.continuity
            environment_changed = (
                prev.environment_id
                and continuity.environment_id
                and prev.environment_id != continuity.environment_id
            )
            if environment_changed and not continuity.transition_from_previous.strip():
                findings.add(
                    category="unexplained_location_change",
                    severity="major",
                    panel_number=panel.panel_number,
                    description=(
                        f"Panel {panel.panel_number} changes location from "
                        f"'{prev.environment_id}' to '{continuity.environment_id}' "
                        "without a transition."
                    ),
                    recommended_correction="Add a transition or return to the locked location.",
                )

            for prop_id, state in continuity.prop_states.items():
                previous_state = prev.prop_states.get(prop_id)
                if (
                    previous_state is not None
                    and previous_state != state
                    and not continuity.transition_from_previous.strip()
                ):
                    findings.add(
                        category="unexplained_prop_state_change",
                        severity="minor",
                        panel_number=panel.panel_number,
                        description=(
                            f"Prop '{prop_id}' changes from '{previous_state}' to "
                            f"'{state}' without a transition."
                        ),
                        recommended_correction=(
                            "Show or state the action that changes the prop."
                        ),
                    )

            if not continuity.transition_from_previous.strip():
                previous_states = {
                    state.character_id: state for state in previous.character_states
                }
                for state in panel.character_states:
                    prior = previous_states.get(state.character_id)
                    if prior is None:
                        continue
                    for field, label in (
                        ("position", "position"),
                        ("temporary_appearance", "temporary appearance"),
                    ):
                        previous_value = getattr(prior, field, "").strip()
                        current_value = getattr(state, field, "").strip()
                        if previous_value and current_value and previous_value != current_value:
                            findings.add(
                                category="unexplained_character_state_change",
                                severity="minor",
                                panel_number=panel.panel_number,
                                description=(
                                    f"Character '{state.character_id}' changes {label} "
                                    f"from '{previous_value}' to '{current_value}' "
                                    "without a transition."
                                ),
                                recommended_correction=(
                                    "Show or state the movement/appearance change in the "
                                    "transition."
                                ),
                            )

        previous = panel


def audit_and_fix(
    script: ComicScriptOutput,
    *,
    expected_panels: Optional[int] = None,
    auto_fix: bool = False,
    provider_lettering_supported: bool = False,
) -> tuple[ComicScriptOutput, QAReport]:
    """Run deterministic checks and optionally repair mechanical issues."""
    working = script.model_copy(deep=True)
    findings = _Findings()

    numbers = [panel.panel_number for panel in working.panels]
    if numbers != list(range(1, len(numbers) + 1)):
        findings.add(
            category="invalid_panel_numbering",
            severity="major",
            description=f"Panel numbering is not sequential: {numbers}.",
            recommended_correction="Renumber panels starting at 1.",
        )
    if expected_panels is not None and len(working.panels) != expected_panels:
        findings.add(
            category="panel_count_mismatch",
            severity="major",
            description=(
                f"Expected {expected_panels} panels but found {len(working.panels)}."
            ),
            recommended_correction="Add or remove panels to match the brief.",
        )

    for panel in working.panels:
        if not panel.camera_shot_and_angle.strip() or "?" in panel.camera_shot_and_angle:
            findings.add(
                category="unclear_camera",
                severity="major",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} has an unclear camera direction."
                ),
                recommended_correction="State shot size, angle, and lens explicitly.",
            )
        if not panel.environment_id and len(working.environments) == 1:
            if auto_fix:
                panel.environment_id = working.environments[0].id
                if panel.continuity is not None:
                    panel.continuity.environment_id = working.environments[0].id
            findings.add(
                category="missing_environment",
                severity="minor",
                panel_number=panel.panel_number,
                description=(
                    f"Panel {panel.panel_number} does not reference the only defined "
                    "environment."
                ),
                recommended_correction="Reference the canonical environment ID.",
                auto_fixed=auto_fix,
            )

    _check_references(working, findings)
    _check_characters(working, findings, auto_fix=auto_fix)
    _check_composition(working, findings, auto_fix=auto_fix)
    _check_continuity(working, findings)
    _check_prompts(
        working,
        findings,
        auto_fix=auto_fix,
        allow_lettering=provider_lettering_supported,
    )
    _check_art_bible_conflicts(working, findings)
    _check_reference_package(working, findings)

    if auto_fix:
        prompt_findings = [
            finding
            for finding in findings.items
            if finding.category in PROMPT_CATEGORIES
        ]
        if prompt_findings:
            rebuilt = assemble_all_prompts(
                working,
                provider=_panel_provider(working),
                include_lettering=provider_lettering_supported,
            )
            working = rebuilt
            for finding in prompt_findings:
                finding.auto_fixed = True

    fixed_count = sum(1 for f in findings.items if f.auto_fixed)
    summary = (
        f"{len(working.panels)} panel(s), "
        f"{sum(1 for f in findings.items if f.severity == 'critical')} critical, "
        f"{sum(1 for f in findings.items if f.severity == 'major')} major, "
        f"{sum(1 for f in findings.items if f.severity == 'minor')} minor, "
        f"{sum(1 for f in findings.items if f.severity == 'info')} info, "
        f"{sum(1 for f in findings.items if f.severity == 'suggestion')} suggestion; "
        f"{fixed_count} auto-fixed."
    )
    report = QAReport(
        findings=findings.items,
        page_level_summary=summary,
        checks_run=len(findings.items),
    )
    return working, report


def audit_script(
    script: ComicScriptOutput,
    *,
    expected_panels: Optional[int] = None,
) -> QAReport:
    """Return a QA report without modifying the script."""
    _, report = audit_and_fix(
        script, expected_panels=expected_panels, auto_fix=False
    )
    return report


def merge_qa_reports(*reports: Optional[QAReport]) -> QAReport:
    """Merge reports, de-duplicating by category/panel/description."""
    merged: List[QAFinding] = []
    index_by_key: Dict[tuple, int] = {}
    for report in reports:
        if report is None:
            continue
        for finding in report.findings:
            key = (
                finding.category,
                finding.panel_number,
                _normalize(finding.description),
            )
            if key in index_by_key:
                existing = merged[index_by_key[key]]
                if finding.auto_fixed and not existing.auto_fixed:
                    merged[index_by_key[key]] = finding
                continue
            index_by_key[key] = len(merged)
            merged.append(finding)

    for index, finding in enumerate(merged, start=1):
        finding.issue_id = f"QA-{index:03d}"

    fixed_count = sum(1 for f in merged if f.auto_fixed)
    summary = (
        f"{len(merged)} finding(s): "
        f"{sum(1 for f in merged if f.severity == 'critical')} critical, "
        f"{sum(1 for f in merged if f.severity == 'major')} major, "
        f"{sum(1 for f in merged if f.severity == 'minor')} minor, "
        f"{sum(1 for f in merged if f.severity == 'info')} info, "
        f"{sum(1 for f in merged if f.severity == 'suggestion')} suggestion; "
        f"{fixed_count} auto-fixed."
    )
    return QAReport(
        findings=merged,
        page_level_summary=summary,
        checks_run=len(merged),
    )

