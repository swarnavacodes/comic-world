"""Crew orchestration, run retries, canonical finalisation, and export."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional, Union

from crewai import Crew, Process

from . import config
from .agents import build_agents
from .pipeline import finalize_script
from .schemas import ComicScriptOutput, QAReport
from .tasks import build_tasks

OutputPrefix = Union[str, Path]


def build_crew(
    *,
    panel_count: int,
    use_fallback: bool = False,
) -> Crew:
    """Assemble the sequential comic production crew."""
    agents = build_agents(use_fallback=use_fallback)
    tasks = build_tasks(agents, panel_count=panel_count)
    return Crew(
        agents=agents.as_list(),
        tasks=tasks,
        process=Process.sequential,
        max_rpm=config.MAX_RPM,
        memory=False,
        verbose=True,
    )


def _kickoff(
    *,
    inputs: dict[str, Any],
    panel_count: int,
    use_fallback: bool,
):
    crew = build_crew(panel_count=panel_count, use_fallback=use_fallback)
    return crew.kickoff(inputs=inputs)


def _is_retryable(exc: BaseException) -> bool:
    return isinstance(exc, config.UpstreamModelError) or config.is_rate_limit_or_unavailable(
        exc
    )


def _as_script(value: Any) -> Optional[ComicScriptOutput]:
    if isinstance(value, ComicScriptOutput):
        return value
    if isinstance(value, dict) and "panels" in value and "characters" in value:
        try:
            return ComicScriptOutput.model_validate(value)
        except Exception:  # noqa: BLE001 - a QA dict is simply skipped
            return None
    return None


def _coerce_script(result: Any) -> ComicScriptOutput:
    for task_output in getattr(result, "tasks_output", None) or []:
        script = _as_script(getattr(task_output, "pydantic", None))
        if script is not None:
            return script
        script = _as_script(getattr(task_output, "json_dict", None))
        if script is not None:
            return script

    script = _as_script(getattr(result, "pydantic", None))
    if script is not None:
        return script
    script = _as_script(getattr(result, "json_dict", None))
    if script is not None:
        return script

    raise RuntimeError(
        "The crew finished but did not return a structured ComicScriptOutput. "
        "Check the task output logs above."
    )


def _coerce_qa(result: Any) -> Optional[QAReport]:
    candidates = [
        getattr(output, "pydantic", None)
        for output in (getattr(result, "tasks_output", None) or [])
    ]
    candidates.append(getattr(result, "pydantic", None))

    for candidate in candidates:
        if isinstance(candidate, QAReport):
            return candidate
        if isinstance(candidate, dict) and "findings" in candidate:
            try:
                return QAReport.model_validate(candidate)
            except Exception:  # noqa: BLE001 - ignore malformed QA output
                continue
    return None


def run(
    premise: str,
    *,
    panel_count: int = config.DEFAULT_PANEL_COUNT,
    art_style: str = config.DEFAULT_ART_STYLE,
    provider: Optional[str] = None,
    include_lettering: Optional[bool] = None,
) -> ComicScriptOutput:
    """Run the full pipeline, retrying once with the free router on 429/503."""
    if panel_count < 1:
        raise ValueError("panel_count must be at least 1")
    if not premise.strip():
        raise ValueError("premise must not be empty")

    inputs = {
        "premise": premise.strip(),
        "panel_count": panel_count,
        "art_style": art_style.strip() or config.DEFAULT_ART_STYLE,
    }

    try:
        result = _kickoff(inputs=inputs, panel_count=panel_count, use_fallback=False)
    except Exception as exc:  # noqa: BLE001 - classify before deciding to retry
        if not _is_retryable(exc):
            raise
        try:
            result = _kickoff(
                inputs=inputs, panel_count=panel_count, use_fallback=True
            )
        except Exception as fallback_exc:  # noqa: BLE001 - wrap for the CLI
            raise config.UpstreamModelError(
                "OpenRouter free models are rate-limited or unavailable right now. "
                "Wait a minute and retry, or switch to a different :free model in "
                "src/comic_crew/config.py."
            ) from fallback_exc

    script = _coerce_script(result)
    qa_report = _coerce_qa(result)
    extra_findings = qa_report.findings if qa_report else None
    return finalize_script(
        script,
        provider=provider,
        include_lettering=include_lettering,
        expected_panels=panel_count,
        extra_findings=extra_findings,
    )


def _escape_cell(value: Any) -> str:
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("|", "\\|")
        .replace("\r\n", "\n")
        .replace("\n", "<br>")
    )


def _bullets(values: list[str]) -> list[str]:
    return [f"- {value}" for value in values] if values else ["- —"]


def render_markdown(script: ComicScriptOutput) -> str:
    """Render a human-readable production script."""
    art_bible = script.art_bible
    lines: list[str] = [
        f"# {script.title}",
        "",
        "## Art Bible",
        "",
        (art_bible.global_style if art_bible and art_bible.global_style else script.art_style_guide.strip()),
        "",
    ]

    if art_bible is not None:
        if art_bible.linework:
            lines.extend([f"**Linework:** {art_bible.linework}", ""])
        if art_bible.palette:
            lines.extend([f"**Palette:** {', '.join(art_bible.palette)}", ""])
        if art_bible.lighting_rules:
            lines.append("**Lighting rules:**")
            lines.extend(_bullets(art_bible.lighting_rules))
            lines.append("")
        if art_bible.negative_rules:
            lines.append("**Negative rules:**")
            lines.extend(_bullets(art_bible.negative_rules))
            lines.append("")

    lines.extend(["## Character Reference Cards", ""])
    for character in script.characters:
        lines.extend(
            [
                f"### {character.name} (`{character.id}`)",
                "",
                f"**Visual tokens:** {character.visual_tokens.strip()}",
                "",
            ]
        )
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
                    "**Allowed variations:** "
                    + ", ".join(character.allowed_variations),
                    "",
                ]
            )

    if script.environments:
        lines.extend(["## Environments", ""])
        for environment in script.environments:
            lines.extend(
                [
                    f"### {environment.name} (`{environment.id}`)",
                    "",
                ]
            )
            if environment.layout:
                lines.extend([f"**Layout:** {environment.layout}", ""])
            if environment.light_sources:
                lines.extend([f"**Light sources:** {'; '.join(environment.light_sources)}", ""])
            if environment.key_objects:
                lines.extend([f"**Key objects:** {', '.join(environment.key_objects)}", ""])

    if script.props:
        lines.extend(["## Props", ""])
        for prop in script.props:
            lines.extend([f"### {prop.name} (`{prop.id}`)", ""])
            if prop.visual_tokens:
                lines.extend([f"**Visual tokens:** {prop.visual_tokens}", ""])
            if prop.states:
                states = ", ".join(f"{key}: {value}" for key, value in prop.states.items())
                lines.extend([f"**States:** {states}", ""])

    lines.extend(
        [
            "## Scene Continuity",
            "",
            "| Panel | Environment | Characters | Props | Transition |",
            "| :---: | :--- | :--- | :--- | :--- |",
        ]
    )
    for panel in script.panels:
        continuity = panel.continuity
        environment = panel.environment_id or (
            continuity.environment_id if continuity else ""
        )
        positions = ""
        if continuity and continuity.character_positions:
            positions = "; ".join(
                f"{key}: {value}" for key, value in continuity.character_positions.items()
            )
        prop_states = ""
        if continuity and continuity.prop_states:
            prop_states = "; ".join(
                f"{key}: {value}" for key, value in continuity.prop_states.items()
            )
        transition = continuity.transition_from_previous if continuity else ""
        lines.append(
            "| "
            + " | ".join(
                [
                    str(panel.panel_number),
                    _escape_cell(environment or "—"),
                    _escape_cell(positions or ", ".join(panel.character_ids) or "—"),
                    _escape_cell(prop_states or ", ".join(panel.prop_ids) or "—"),
                    _escape_cell(transition or "—"),
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Panel-by-Panel Production Script",
            "",
            "| Panel | Layout | Characters | Dominant Idea | Camera & Angle | Lighting & Mood | Visual Action | Dialogue / SFX | Image Prompt |",
            "| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )

    for panel in script.panels:
        dialogue = (
            "<br>".join(_escape_cell(line) for line in panel.dialogue_and_sfx)
            or "—"
        )
        dominant = panel.composition.dominant_visual_idea if panel.composition else ""
        lines.append(
            "| "
            + " | ".join(
                [
                    str(panel.panel_number),
                    _escape_cell(panel.panel_layout),
                    _escape_cell(", ".join(panel.character_ids) or "—"),
                    _escape_cell(dominant or "—"),
                    _escape_cell(panel.camera_shot_and_angle),
                    _escape_cell(panel.lighting_and_mood),
                    _escape_cell(panel.visual_action),
                    dialogue,
                    _escape_cell(panel.image_generation_prompt),
                ]
            )
            + " |"
        )

    if script.page_assembly is not None:
        page = script.page_assembly
        lines.extend(
            [
                "",
                "## Lettering & Page Assembly",
                "",
                f"- Pages: {page.page_count}",
                f"- Panel order: {', '.join(str(n) for n in page.panel_order)}",
                f"- Borders: {page.panel_borders}",
                f"- Gutters: {page.gutters}",
                f"- Provider lettering supported: {'yes' if page.provider_lettering_supported else 'no'}",
                "",
                "**Lettering instructions:**",
                *_bullets(page.lettering_instructions),
            ]
        )

    if script.qa_report is not None:
        report = script.qa_report
        lines.extend(
            [
                "",
                "## Quality Assurance",
                "",
                f"**Result:** {'PASS' if report.passed else 'FAIL'}",
                "",
                f"**Summary:** {report.page_level_summary}",
                "",
                "| ID | Severity | Panel | Category | Description | Why it matters | Correction | Human approval | Auto-fixed |",
                "| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :---: |",
            ]
        )
        for finding in report.findings:
            lines.append(
                "| "
                + " | ".join(
                    [
                        _escape_cell(finding.issue_id),
                        _escape_cell(finding.severity),
                        _escape_cell(
                            finding.panel_number if finding.panel_number else "—"
                        ),
                        _escape_cell(finding.category),
                        _escape_cell(finding.description),
                        _escape_cell(finding.why_it_matters or "—"),
                        _escape_cell(finding.recommended_correction or "—"),
                        "yes" if finding.human_approval_required else "no",
                        "yes" if finding.auto_fixed else "no",
                    ]
                )
                + " |"
            )

    lines.append("")
    return "\n".join(lines)


def export_outputs(
    script: ComicScriptOutput,
    output_prefix: OutputPrefix,
) -> tuple[Path, Path]:
    """Write the ``.json`` and ``.md`` artifacts and return their paths."""
    prefix = Path(output_prefix)
    if prefix.suffix.lower() in {".json", ".md"}:
        prefix = prefix.with_suffix("")

    prefix.parent.mkdir(parents=True, exist_ok=True)
    json_path = Path(f"{prefix}.json")
    md_path = Path(f"{prefix}.md")

    json_path.write_text(
        json.dumps(script.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    md_path.write_text(render_markdown(script), encoding="utf-8")
    return json_path, md_path
