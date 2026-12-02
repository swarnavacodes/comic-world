"""Deterministic production-package export.

The legacy flat ``.json``/``.md`` artifacts remain unchanged. This module adds
the human-editable package layout: story, art bible, references, panel scripts
and prompts, plus QA reports.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional

from .references import (
    apply_reference_bundle,
    build_reference_bundle,
    filter_manifest,
)
from .schemas import (
    ArtBible,
    CharacterSheet,
    ComicPanel,
    ComicScriptOutput,
    QAFinding,
    QAReport,
    ReferenceManifest,
    ReferencePrompt,
)

_CONTINUITY_CATEGORIES = {
    "ambiguous_anatomy",
    "contradictory_lighting",
    "environment_mismatch",
    "lighting_source_conflict",
    "missing_character_reference",
    "missing_continuity",
    "missing_environment",
    "missing_panel_reference_instructions",
    "missing_transition",
    "offpanel_character_mention",
    "palette_drift",
    "prompt_missing_character",
    "prompt_palette",
    "prompt_spatial_continuity",
    "unexplained_character_state_change",
    "unexplained_location_change",
    "unexplained_prop_state_change",
    "unstated_prop_state",
    "unused_character",
}

_VISUAL_CATEGORIES = {
    "competing_visual_elements",
    "duplicate_panel_prompt",
    "missing_composition",
    "missing_dominant_idea",
    "missing_focal_point",
}


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _bullets(values: Iterable[str], empty: str = "—") -> List[str]:
    items = [value for value in values if value]
    return [f"- {value}" for value in items] if items else [f"- {empty}"]


def _escape(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", "<br>")


def _package_root(output_prefix: str | Path) -> Path:
    prefix = Path(output_prefix)
    if prefix.suffix.lower() in {".json", ".md"}:
        prefix = prefix.with_suffix("")
    return prefix


def _story_markdown(script: ComicScriptOutput) -> str:
    story = script.story
    lines = [f"# Story: {script.title}", ""]
    if story is not None:
        lines.extend(
            [
                "## Premise",
                "",
                story.premise or "—",
                "",
                "## Narrative Direction",
                "",
                story.narrative_direction or "—",
                "",
                "## Structure",
                "",
                story.structure or "—",
                "",
            ]
        )
        if story.beats:
            lines.extend(["## Beats", ""])
            for beat in story.beats:
                panel = f"Panel {beat.panel_number}" if beat.panel_number else beat.label
                lines.append(f"- **{panel}:** {beat.description}")
            lines.append("")
        if story.character_relationships:
            lines.extend(["## Character Relationships", ""])
            lines.extend(_bullets(story.character_relationships))
            lines.append("")
        if story.notes:
            lines.extend(["## Notes", "", story.notes, ""])
    else:
        lines.extend(
            [
                "## Premise",
                "",
                "—",
                "",
                "## Narrative Direction",
                "",
                script.art_style_guide,
                "",
            ]
        )

    lines.extend(
        [
            "## Panel Progression",
            "",
            "| Panel | Dominant Idea | Visual Message | Transition |",
            "| :---: | :--- | :--- | :--- |",
        ]
    )
    for panel in script.panels:
        composition = panel.composition
        continuity = panel.continuity
        lines.append(
            "| "
            + " | ".join(
                [
                    str(panel.panel_number),
                    _escape(composition.dominant_visual_idea if composition else "—"),
                    _escape(composition.visual_message if composition else "—"),
                    _escape(
                        continuity.transition_from_previous
                        if continuity and continuity.transition_from_previous
                        else "—"
                    ),
                ]
            )
            + " |"
        )
    lines.extend(["", "## Characters", ""])
    lines.extend(
        _bullets(
            [
                f"{character.name} (`{character.id}`): {character.visual_tokens}"
                for character in script.characters
            ]
        )
    )
    lines.extend(["", "## Locations and Props", ""])
    lines.extend(
        _bullets(
            [f"Location — {env.name} (`{env.id}`)" for env in script.environments]
            + [f"Prop — {prop.name} (`{prop.id}`)" for prop in script.props]
        )
    )
    return "\n".join(lines)


def _art_bible_markdown(art_bible: Optional[ArtBible], fallback: str) -> str:
    if art_bible is None:
        return "\n".join(["# Art Bible", "", fallback])
    lines = [
        "# Art Bible",
        "",
        f"**Style ID:** `{art_bible.style_id or 'ART_BIBLE'}`",
        "",
        "## Overall Direction",
        "",
        art_bible.global_style or fallback,
        "",
    ]
    if art_bible.visual_references:
        lines.extend(["## Visual References", ""])
        lines.extend(_bullets(art_bible.visual_references))
        lines.append("")
    if art_bible.linework:
        lines.extend(["## Linework & Rendering", "", art_bible.linework, ""])
    if art_bible.palette:
        lines.extend(
            [
                "## Color Palette",
                "",
                ", ".join(f"`{color}`" for color in art_bible.palette),
                "",
            ]
        )
    if art_bible.lighting_rules:
        lines.extend(["## Lighting Rules", ""])
        lines.extend(_bullets(art_bible.lighting_rules))
        lines.append("")
    if art_bible.shadow_rules:
        lines.extend(["## Shadow & Highlight Rules", ""])
        lines.extend(_bullets(art_bible.shadow_rules))
        lines.append("")
    if art_bible.atmosphere:
        lines.extend(["## Environmental Atmosphere", "", art_bible.atmosphere, ""])
    if art_bible.camera_conventions:
        lines.extend(["## Camera & Composition Conventions", ""])
        lines.extend(_bullets(art_bible.camera_conventions))
        lines.append("")
    if art_bible.composition_conventions:
        lines.extend(_bullets(art_bible.composition_conventions))
        lines.append("")
    if art_bible.typography or art_bible.lettering_rules:
        lines.extend(["## Typography & Lettering", ""])
        if art_bible.typography:
            lines.extend([art_bible.typography, ""])
        lines.extend(_bullets(art_bible.lettering_rules))
        lines.append("")
    if art_bible.negative_rules:
        lines.extend(["## Negative Visual Instructions", ""])
        lines.extend(_bullets(art_bible.negative_rules))
        lines.append("")
    return "\n".join(lines)


def _reference_markdown(asset: ReferencePrompt) -> str:
    lines = [
        f"# {asset.label}",
        "",
        f"- **Asset ID:** `{asset.asset_id}`",
        f"- **Type:** `{asset.asset_type}`",
        f"- **Source ID:** `{asset.source_id}`",
        f"- **Suggested file:** `{asset.file_name}`",
        "",
        "## Prompt",
        "",
        asset.prompt,
        "",
        "## Negative Prompt",
        "",
        asset.negative_prompt or "—",
        "",
    ]
    if asset.notes:
        lines.extend(["## Notes", "", asset.notes, ""])
    return "\n".join(lines)


def _character_profile_markdown(
    character: CharacterSheet,
    full_body: ReferencePrompt,
    face: ReferencePrompt,
) -> str:
    lines = [
        f"# {character.name} (`{character.id}`)",
        "",
        "## Canonical Identity",
        "",
        character.visual_tokens,
        "",
    ]
    if character.anatomy:
        lines.extend([f"**Anatomy:** {character.anatomy}", ""])
    if character.palette:
        lines.extend([f"**Palette:** {', '.join(character.palette)}", ""])
    if character.distinctive_features:
        lines.extend(
            [
                "**Distinctive features:** "
                + ", ".join(character.distinctive_features),
                "",
            ]
        )
    if character.allowed_variations:
        lines.extend(
            [
                "**Allowed variations:** " + ", ".join(character.allowed_variations),
                "",
            ]
        )
    lines.extend(
        [
            "## Reference Images",
            "",
            f"- Full body: `{full_body.file_name}`",
            f"- Face/expression: `{face.file_name}`",
            "",
            "## Scene-Specific Attributes",
            "",
            (
                "Expression, pose, gesture, position, emotional state, and temporary "
                "appearance changes are stored per panel, never in the canonical "
                "identity above."
            ),
            "",
        ]
    )
    if character.default_visual_style:
        lines.extend(["## Rendering Note", "", character.default_visual_style, ""])
    return "\n".join(lines)


def _character_manifest_markdown(
    script: ComicScriptOutput,
    manifest: ReferenceManifest,
) -> str:
    by_id = manifest.by_id()
    panels_by_character: dict[str, List[int]] = {
        character.id: [] for character in script.characters
    }
    for panel in script.panels:
        for character_id in panel.character_ids:
            panels_by_character.setdefault(character_id, []).append(panel.panel_number)

    lines = [
        "# Character Reference Manifest",
        "",
        (
            "Create these character references before panel production. Supply the "
            "listed files with every panel that uses the character."
        ),
        "",
        "| Character | ID | Full-body prompt | Face/expression prompt | Panels |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for character in script.characters:
        full = by_id.get(f"char_{character.id}_full_body")
        face = by_id.get(f"char_{character.id}_face")
        panels = ", ".join(str(n) for n in panels_by_character.get(character.id, []))
        lines.append(
            "| "
            + " | ".join(
                [
                    _escape(character.name),
                    _escape(character.id),
                    _escape(full.file_name if full else "—"),
                    _escape(face.file_name if face else "—"),
                    _escape(panels or "—"),
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _reference_manifest_markdown(manifest: ReferenceManifest) -> str:
    panels_by_asset: dict[str, List[int]] = {asset.asset_id: [] for asset in manifest.assets}
    for panel_number, asset_ids in manifest.panel_requirements.items():
        for asset_id in asset_ids:
            panels_by_asset.setdefault(asset_id, []).append(panel_number)

    lines = [
        "# Reference Image Manifest",
        "",
        manifest.notes or (
            "Create every reference below before generating panel artwork."
        ),
        "",
        "| Asset ID | Type | Label | File | Panels |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for asset in manifest.assets:
        panels = ", ".join(
            str(number) for number in panels_by_asset.get(asset.asset_id, [])
        )
        lines.append(
            "| "
            + " | ".join(
                [
                    _escape(asset.asset_id),
                    _escape(asset.asset_type),
                    _escape(asset.label),
                    _escape(asset.file_name),
                    _escape(panels or "—"),
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _panel_script_markdown(script: ComicScriptOutput, panel: ComicPanel) -> str:
    lines = [
        f"# Panel {panel.panel_number} Script",
        "",
    ]
    if panel.page_number:
        position = f", panel {panel.panel_on_page}" if panel.panel_on_page else ""
        lines.extend([f"**Page:** {panel.page_number}{position}", ""])
    lines.extend(
        [
            f"**Layout:** {panel.panel_layout}",
            "",
            f"**Camera:** {panel.camera_shot_and_angle}",
        ]
    )
    lines.extend(
        [
            "",
            f"**Lighting & Mood:** {panel.lighting_and_mood}",
            "",
            "## Visual Action",
            "",
            panel.visual_action,
            "",
        ]
    )
    if panel.composition is not None:
        composition = panel.composition
        lines.extend(
            [
                "## Composition",
                "",
                f"- **Dominant idea:** {composition.dominant_visual_idea or '—'}",
                f"- **Focal point:** {composition.focal_point or '—'}",
                f"- **Emotion:** {composition.emotion or '—'}",
                f"- **Visual message:** {composition.visual_message or '—'}",
                "",
            ]
        )
        if composition.secondary_details:
            lines.extend(["**Secondary details:**", ""])
            lines.extend(_bullets(composition.secondary_details))
            lines.append("")
    if panel.character_states:
        lines.extend(
            [
                "## Scene-Specific Character States",
                "",
                "| Character | Expression | Pose | Gesture | Position | Emotion | Temporary appearance |",
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for state in panel.character_states:
            lines.append(
                "| "
                + " | ".join(
                    _escape(value or "—")
                    for value in [
                        state.character_id,
                        state.expression,
                        state.pose,
                        state.gesture,
                        state.position,
                        state.emotional_state,
                        state.temporary_appearance,
                    ]
                )
                + " |"
            )
        lines.append("")
    if panel.continuity is not None:
        continuity = panel.continuity
        lines.extend(
            [
                "## Continuity",
                "",
                f"- **Environment:** `{continuity.environment_id or panel.environment_id}`",
                f"- **Lighting state:** {continuity.lighting_state or '—'}",
                f"- **Weather:** {continuity.weather or '—'}",
                f"- **Transition:** {continuity.transition_from_previous or '—'}",
                "",
            ]
        )
        if continuity.character_positions:
            lines.extend(["**Character positions:**", ""])
            lines.extend(
                _bullets(
                    [
                        f"{key}: {value}"
                        for key, value in continuity.character_positions.items()
                    ]
                )
            )
            lines.append("")
        if continuity.prop_states:
            lines.extend(["**Prop states:**", ""])
            lines.extend(
                _bullets(
                    [f"{key}: {value}" for key, value in continuity.prop_states.items()]
                )
            )
            lines.append("")
    lines.extend(["## Lettering", ""])
    lettering = panel.lettering
    if lettering is None or not lettering.combined():
        lines.extend(["—", ""])
    else:
        if lettering.dialogue:
            lines.extend(["**Dialogue:**", ""])
            lines.extend(_bullets(lettering.dialogue))
            lines.append("")
        if lettering.captions:
            lines.extend(["**Captions:**", ""])
            lines.extend(_bullets(lettering.captions))
            lines.append("")
        if lettering.sound_effects:
            lines.extend(["**SFX:**", ""])
            lines.extend(_bullets(lettering.sound_effects))
            lines.append("")
    lines.extend(
        [
            "## References Required",
            "",
            *_bullets(panel.reference_images),
            "",
        ]
    )
    return "\n".join(lines)


def _panel_prompt_markdown(panel: ComicPanel) -> str:
    return "\n".join(
        [
            f"# Panel {panel.panel_number} Image Prompt",
            "",
            f"**Provider:** `{panel.provider}`",
            "",
            "## Positive Prompt",
            "",
            panel.image_generation_prompt,
            "",
            "## Negative Prompt",
            "",
            panel.negative_prompt or "—",
            "",
            "## Aspect Ratio / Layout",
            "",
            panel.panel_layout,
            "",
        ]
    )


def _filter_findings(
    report: Optional[QAReport],
    categories: set[str],
) -> List[QAFinding]:
    if report is None:
        return []
    return [finding for finding in report.findings if finding.category in categories]


def _qa_table(findings: List[QAFinding]) -> List[str]:
    lines = [
        "| ID | Severity | Panel | Category | Description | Correction | Human approval |",
        "| :---: | :--- | :---: | :--- | :--- | :--- | :---: |",
    ]
    for finding in findings:
        lines.append(
            "| "
            + " | ".join(
                [
                    _escape(finding.issue_id),
                    _escape(finding.severity),
                    _escape(finding.panel_number if finding.panel_number else "—"),
                    _escape(finding.category),
                    _escape(finding.description),
                    _escape(finding.recommended_correction or "—"),
                    "yes" if finding.human_approval_required else "no",
                ]
            )
            + " |"
        )
    if len(lines) == 2:
        lines.append("| — | — | — | — | No findings in this category. | — | — |")
    return lines


def _quality_markdown(
    title: str,
    findings: List[QAFinding],
    *,
    summary: str,
    passed: bool,
) -> str:
    lines = [
        f"# {title}",
        "",
        f"**Result:** {'PASS' if passed else 'FAIL'}",
        "",
        f"**Summary:** {summary}",
        "",
        *_qa_table(findings),
        "",
    ]
    return "\n".join(lines)


def export_production_package(
    script: ComicScriptOutput,
    output_prefix: str | Path,
    *,
    workflow: str = "full",
) -> Path:
    """Write the package layout and return its root directory.

    ``workflow`` values: ``full``, ``characters``, ``references``, ``panels``,
    or ``qa``.
    """
    valid_workflows = {"full", "characters", "references", "panels", "qa"}
    if workflow not in valid_workflows:
        raise ValueError(
            f"Unknown workflow '{workflow}'; expected one of "
            f"{', '.join(sorted(valid_workflows))}."
        )

    root = _package_root(output_prefix)
    if script.reference_manifest is None:
        apply_reference_bundle(script, build_reference_bundle(script))

    manifest = script.reference_manifest
    assert manifest is not None

    if workflow in valid_workflows:
        if workflow in {"full", "panels"}:
            _write(root / "story.md", _story_markdown(script))
            _write(
                root / "art_bible.md",
                _art_bible_markdown(script.art_bible, script.art_style_guide),
            )

        if workflow in {"full", "characters"}:
            character_assets = filter_manifest(
                manifest, {"character_full_body", "character_face"}
            )
            _write(
                root / "characters" / "character_manifest.md",
                _character_manifest_markdown(script, character_assets),
            )
            for reference_set in script.character_references:
                character = next(
                    (
                        item
                        for item in script.characters
                        if item.id == reference_set.character_id
                    ),
                    None,
                )
                if character is None:
                    continue
                _write(
                    root / "characters" / f"{character.id}_profile.md",
                    _character_profile_markdown(
                        character,
                        reference_set.full_body,
                        reference_set.face_expression,
                    ),
                )
                for asset in (reference_set.full_body, reference_set.face_expression):
                    _write(root / asset.file_name, _reference_markdown(asset))

        if workflow in {"full", "references"}:
            env_assets = [
                asset for asset in manifest.assets if asset.asset_type == "environment"
            ]
            prop_assets = [
                asset for asset in manifest.assets if asset.asset_type == "prop"
            ]
            for asset in env_assets + prop_assets:
                _write(root / asset.file_name, _reference_markdown(asset))
            if workflow == "references":
                filtered = filter_manifest(manifest, {"environment", "prop"})
                _write(
                    root / "reference_manifest.md",
                    _reference_manifest_markdown(filtered),
                )

        if workflow in {"full", "panels"}:
            for panel in script.panels:
                number = f"{panel.panel_number:02d}"
                _write(
                    root / "panels" / f"panel_{number}_script.md",
                    _panel_script_markdown(script, panel),
                )
                _write(
                    root / "panels" / f"panel_{number}_prompt.md",
                    _panel_prompt_markdown(panel),
                )

        if workflow == "full":
            _write(
                root / "reference_manifest.md",
                _reference_manifest_markdown(manifest),
            )

        if workflow in {"full", "qa"}:
            report = script.qa_report
            summary = report.page_level_summary if report else "No QA report."
            passed = report.passed if report else False
            continuity = _filter_findings(report, _CONTINUITY_CATEGORIES)
            visual = _filter_findings(report, _VISUAL_CATEGORIES)
            prompt_findings = report.findings if report else []
            _write(
                root / "quality" / "continuity_report.md",
                _quality_markdown(
                    "Continuity Report",
                    continuity,
                    summary=summary,
                    passed=passed,
                ),
            )
            _write(
                root / "quality" / "visual_storytelling_report.md",
                _quality_markdown(
                    "Visual Storytelling Report",
                    visual,
                    summary=summary,
                    passed=passed,
                ),
            )
            _write(
                root / "quality" / "prompt_qa_report.md",
                _quality_markdown(
                    "Prompt QA Report",
                    prompt_findings,
                    summary=summary,
                    passed=passed,
                ),
            )

    return root
