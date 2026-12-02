"""Reusable reference-image prompt and manifest generation.

Reference prompts are derived from canonical character, environment, and prop
definitions. They are standalone prompts for manual image generation, not tied to
any provider API.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from .schemas import (
    ArtBible,
    CharacterReferenceSet,
    CharacterSheet,
    ComicPanel,
    ComicScriptOutput,
    EnvironmentReference,
    PropReference,
    ReferenceManifest,
    ReferencePrompt,
)

_REFERENCE_NEGATIVE = (
    "no text, no lettering, no speech bubbles, no captions, no sound effects, "
    "no watermark, no logo, no signature, no panel borders, no cropped head, "
    "no cropped feet, no extra limbs, no inconsistent costume"
)

_IDENTITY_PRESERVATION = (
    "Preserve the supplied character identity, costume, palette, proportions, "
    "and distinctive features exactly. Do not assume the image model remembers "
    "previous generations; provide these reference images with every panel."
)


@dataclass(frozen=True)
class ReferenceBundle:
    """All reusable references derived from one canonical script."""

    character_references: List[CharacterReferenceSet]
    environment_references: List[ReferencePrompt]
    prop_references: List[ReferencePrompt]
    manifest: ReferenceManifest


def _style_prefix(script: ComicScriptOutput) -> str:
    art_bible = script.art_bible
    if art_bible is None:
        return script.art_style_guide.strip()
    style_id = art_bible.style_id or "ART_BIBLE"
    parts = [f"{style_id}: {art_bible.global_style or script.art_style_guide}"]
    if art_bible.linework:
        parts.append(f"linework: {art_bible.linework}")
    if art_bible.palette:
        parts.append("locked palette: " + ", ".join(art_bible.palette))
    if art_bible.visual_references:
        parts.append("visual references: " + ", ".join(art_bible.visual_references))
    return "; ".join(parts)


def _negative(script: ComicScriptOutput) -> str:
    parts = [_REFERENCE_NEGATIVE]
    if script.art_bible and script.art_bible.negative_rules:
        parts.extend(script.art_bible.negative_rules)
    return "; ".join(parts)


def _character_identity(character: CharacterSheet) -> List[str]:
    parts = [f"canonical identity: {character.visual_tokens.strip()}"]
    if character.anatomy:
        parts.append(f"anatomy: {character.anatomy}")
    if character.palette:
        parts.append("character palette: " + ", ".join(character.palette))
    if character.distinctive_features:
        parts.append(
            "distinctive features: " + ", ".join(character.distinctive_features)
        )
    if character.default_visual_style:
        parts.append(f"rendering note: {character.default_visual_style}")
    return parts


def build_character_full_body_reference(
    script: ComicScriptOutput,
    character: CharacterSheet,
    *,
    provider: str = "generic",
) -> ReferencePrompt:
    """Build a full-body turnaround prompt for one character."""
    prompt = "; ".join(
        [
            _style_prefix(script),
            f"character reference sheet for {character.name} ({character.id})",
            (
                "full-body turnaround with front view, side view, three-quarter "
                "view, and back view"
            ),
            "head-to-toe framing, no cropping, consistent proportions in every view",
            "neutral mid-grey seamless reference-sheet background",
            "even diffuse studio light with a subtle neutral rim; no scene lighting",
            *_character_identity(character),
            "wardrobe, accessories, hair, and footwear fully visible and identical in every view",
            "standalone visual reference, not a story panel",
        ]
    )
    return ReferencePrompt(
        asset_id=f"char_{character.id}_full_body",
        asset_type="character_full_body",
        source_id=character.id,
        label=f"{character.name} full-body character reference",
        prompt=prompt,
        negative_prompt=_negative(script),
        file_name=f"characters/{character.id}_full_body_prompt.md",
        notes=(
            f"Create before panel production. Provider hint: {provider}. "
            "Use the face/expression sheet as a companion reference."
        ),
    )


def build_character_face_reference(
    script: ComicScriptOutput,
    character: CharacterSheet,
    *,
    provider: str = "generic",
) -> ReferencePrompt:
    """Build a face and expression sheet prompt for one character."""
    prompt = "; ".join(
        [
            _style_prefix(script),
            f"face and expression reference sheet for {character.name} ({character.id})",
            "front and three-quarter head views, close-up, neutral mid-grey background",
            (
                "six expressions: neutral, attentive, worried, angry, afraid, "
                "relieved, with consistent facial structure"
            ),
            "same hairstyle, hair color, eye color, skin tone, and identifying marks in every expression",
            *_character_identity(character),
            "no costume changes beyond a visible collar or shoulder",
            "consistent with the full-body reference sheet",
            "standalone visual reference, not a story panel",
        ]
    )
    return ReferencePrompt(
        asset_id=f"char_{character.id}_face",
        asset_type="character_face",
        source_id=character.id,
        label=f"{character.name} face and expression reference",
        prompt=prompt,
        negative_prompt=_negative(script),
        file_name=f"characters/{character.id}_face_expression_prompt.md",
        notes=(
            f"Create before panel production. Provider hint: {provider}. "
            "Keep the same identity as the full-body reference."
        ),
    )


def build_character_reference_set(
    script: ComicScriptOutput,
    character: CharacterSheet,
    *,
    provider: str = "generic",
) -> CharacterReferenceSet:
    return CharacterReferenceSet(
        character_id=character.id,
        full_body=build_character_full_body_reference(
            script, character, provider=provider
        ),
        face_expression=build_character_face_reference(
            script, character, provider=provider
        ),
    )


def build_environment_reference(
    script: ComicScriptOutput,
    environment: EnvironmentReference,
    *,
    provider: str = "generic",
) -> ReferencePrompt:
    """Build a reusable environment reference prompt."""
    parts = [
        _style_prefix(script),
        f"environment reference sheet for {environment.name} ({environment.id})",
        "wide establishing view plus a small top-down floor-plan inset",
        "empty of characters and story action",
    ]
    if environment.visual_tokens:
        parts.append(f"canonical environment: {environment.visual_tokens}")
    if environment.layout:
        parts.append(f"locked layout: {environment.layout}")
    if environment.light_sources:
        parts.append("fixed light sources: " + "; ".join(environment.light_sources))
    if environment.key_objects:
        parts.append("key objects: " + ", ".join(environment.key_objects))
    parts.append("consistent architecture, materials, and object positions")
    parts.append("neutral reference presentation, not a dramatic story panel")
    return ReferencePrompt(
        asset_id=f"env_{environment.id}",
        asset_type="environment",
        source_id=environment.id,
        label=f"{environment.name} environment reference",
        prompt="; ".join(parts),
        negative_prompt=_negative(script),
        file_name=f"environments/{environment.id}_reference_prompt.md",
        notes=(
            f"Create before panel production. Provider hint: {provider}. "
            "Use this to preserve room geometry across panels."
        ),
    )


def build_prop_reference(
    script: ComicScriptOutput,
    prop: PropReference,
    *,
    provider: str = "generic",
) -> ReferencePrompt:
    """Build a reusable prop reference prompt."""
    parts = [
        _style_prefix(script),
        f"prop reference sheet for {prop.name} ({prop.id})",
        "orthographic front, side, and top views on a neutral mid-grey background",
        "isolated object with no hand or character unless the prop is worn",
    ]
    if prop.visual_tokens:
        parts.append(f"canonical prop: {prop.visual_tokens}")
    if prop.states:
        state_text = "; ".join(
            f"{state}: {description}" for state, description in prop.states.items()
        )
        parts.append(f"named states: {state_text}")
    if prop.notes:
        parts.append(prop.notes)
    parts.append("consistent scale, materials, texture, colors, and orientation")
    parts.append("standalone visual reference, not a story panel")
    return ReferencePrompt(
        asset_id=f"prop_{prop.id}",
        asset_type="prop",
        source_id=prop.id,
        label=f"{prop.name} prop reference",
        prompt="; ".join(parts),
        negative_prompt=_negative(script),
        file_name=f"props/{prop.id}_reference_prompt.md",
        notes=(
            f"Create before panel production. Provider hint: {provider}. "
            "Use the relevant named state for each panel."
        ),
    )


def _ordered_requirements(panel: ComicPanel, assets: Dict[str, ReferencePrompt]) -> List[str]:
    desired = [
        *[f"char_{cid}_full_body" for cid in panel.character_ids],
        *[f"char_{cid}_face" for cid in panel.character_ids],
    ]
    if panel.environment_id:
        desired.append(f"env_{panel.environment_id}")
    desired.extend(f"prop_{pid}" for pid in panel.prop_ids)
    result: List[str] = []
    for asset_id in desired:
        if asset_id in assets and asset_id not in result:
            result.append(asset_id)
    return result


def build_reference_bundle(
    script: ComicScriptOutput,
    *,
    provider: str = "generic",
) -> ReferenceBundle:
    """Derive every reusable reference prompt and the panel manifest."""
    character_references = [
        build_character_reference_set(script, character, provider=provider)
        for character in script.characters
    ]
    environment_references = [
        build_environment_reference(script, environment, provider=provider)
        for environment in script.environments
    ]
    prop_references = [
        build_prop_reference(script, prop, provider=provider)
        for prop in script.props
    ]

    assets: List[ReferencePrompt] = []
    for reference_set in character_references:
        assets.extend([reference_set.full_body, reference_set.face_expression])
    assets.extend(environment_references)
    assets.extend(prop_references)

    asset_map = {asset.asset_id: asset for asset in assets}
    panel_requirements = {
        panel.panel_number: _ordered_requirements(panel, asset_map)
        for panel in script.panels
    }
    manifest = ReferenceManifest(
        assets=assets,
        panel_requirements=panel_requirements,
        notes=(
            "Create the character, environment, and prop references before "
            "generating panel artwork. Supply the listed references with each "
            "panel prompt."
        ),
    )
    return ReferenceBundle(
        character_references=character_references,
        environment_references=environment_references,
        prop_references=prop_references,
        manifest=manifest,
    )


def apply_reference_bundle(
    script: ComicScriptOutput,
    bundle: ReferenceBundle,
) -> ComicScriptOutput:
    """Attach reference prompts and the manifest to a script in place."""
    script.character_references = bundle.character_references
    script.environment_references = bundle.environment_references
    script.prop_references = bundle.prop_references
    script.reference_manifest = bundle.manifest
    return script


def panel_reference_assets(
    script: ComicScriptOutput,
    panel: ComicPanel,
) -> List[ReferencePrompt]:
    if script.reference_manifest is None:
        return []
    return script.reference_manifest.for_panel(panel.panel_number)


def render_panel_reference_section(
    script: ComicScriptOutput,
    panel: ComicPanel,
) -> str:
    """Render the human-facing REFERENCE IMAGES TO PROVIDE prompt section."""
    assets = panel_reference_assets(script, panel)
    if not assets:
        return ""
    lines = ["REFERENCE IMAGES TO PROVIDE"]
    for asset in assets:
        suffix = f" [{asset.state}]" if asset.state else ""
        lines.append(f"- {asset.label}{suffix}: {asset.file_name}")
    lines.append(_IDENTITY_PRESERVATION)
    return "\n".join(lines)


def filter_manifest(
    manifest: ReferenceManifest,
    asset_types: Iterable[str],
) -> ReferenceManifest:
    """Return a manifest containing only the requested asset types."""
    allowed = set(asset_types)
    assets = [asset for asset in manifest.assets if asset.asset_type in allowed]
    ids = {asset.asset_id for asset in assets}
    requirements = {
        panel: [asset_id for asset_id in asset_ids if asset_id in ids]
        for panel, asset_ids in manifest.panel_requirements.items()
    }
    return ReferenceManifest(
        assets=assets,
        panel_requirements=requirements,
        notes=manifest.notes,
    )
