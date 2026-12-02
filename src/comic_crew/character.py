"""Standalone character-bible generation from a high-level description.

This module deliberately does not build a comic script. It uses one Character
Director agent to turn a short brief into a reusable character concept, then
exports readable Markdown and structured JSON for external image/video tools.
"""

import json
import re
from pathlib import Path
from typing import Any, Optional, Tuple, Union

from crewai import Agent, Crew, Process, Task
from crewai.tasks.task_output import TaskOutput

from . import config
from .schemas import CharacterConcept, CharacterNature, slugify

OutputPrefix = Union[str, Path]


def _character_director_agent(*, use_fallback: bool = False) -> Agent:
    model_id = config.FALLBACK_MODEL if use_fallback else config.CHARACTER_DIRECTOR_MODEL
    return Agent(
        role="Character Director & Concept Writer",
        goal=(
            "Turn a high-level character idea into a clear, production-ready "
            "character bible covering nature, voice, relationships, and visual "
            "identity without inventing a full plot."
        ),
        backstory=(
            "You are a character director who develops cast members for comics, "
            "animation, and games. You separate who a character is from how they "
            "look, write compact psychological profiles, and produce visual tokens "
            "that external image and video tools can reproduce consistently."
        ),
        llm=config.create_llm(model_id, config.CHARACTER_DIRECTOR_TEMPERATURE),
        allow_delegation=False,
        verbose=False,
        max_iter=6,
    )


def make_character_guardrail():
    """Validate that the Character Director returned a usable concept."""

    def guardrail(output: TaskOutput) -> Tuple[bool, Any]:
        concept = output.pydantic
        if concept is None:
            return False, "No structured CharacterConcept was produced."
        if isinstance(concept, dict):
            try:
                concept = CharacterConcept.model_validate(concept)
            except Exception as exc:  # noqa: BLE001 - surface validation reason
                return False, f"CharacterConcept validation failed: {exc}"
        if not isinstance(concept, CharacterConcept):
            return False, "Character output was not a CharacterConcept instance."
        if not concept.name.strip():
            return False, "CharacterConcept requires a name."
        if not concept.summary.strip() and not concept.nature.core_trait.strip():
            return False, "CharacterConcept requires a summary or core trait."
        if not concept.visual_tokens.strip():
            return False, "CharacterConcept requires visual_tokens."
        return True, output

    return guardrail


def _character_task(agent: Agent) -> Task:
    return Task(
        description=(
            "Create a standalone character bible from the high-level description "
            "below. Do not write a comic script or story panels.\n\n"
            "High-level description: {character_brief}\n"
            "Name hint: {name_hint}\n"
            "Visual style for external image/video tools: {art_style}\n\n"
            "Return a CharacterConcept containing:\n"
            "- name and a short one-paragraph summary.\n"
            "- nature: role, archetype, core_trait, motivation, want, need, wound, "
            "fear, secret, arc, voice, mannerisms, relationships, and story hooks.\n"
            "- visual_tokens: one dense prompt-ready paragraph describing age, build, "
            "face, hair, wardrobe, colors, and signature props.\n"
            "- anatomy, palette (hex values), distinctive_features, "
            "allowed_variations, default_visual_style, signature_props, and notes.\n\n"
            "Preserve the supplied brief in the brief field. Keep the character "
            "consistent with the supplied visual style. If the name hint is not "
            "empty, use it exactly. Do not invent unrelated plot events."
        ),
        expected_output=(
            "A valid CharacterConcept with narrative nature, voice, relationships, "
            "prompt-ready visual tokens, anatomy, palette, and continuity notes."
        ),
        agent=agent,
        output_pydantic=CharacterConcept,
        guardrail=make_character_guardrail(),
        max_retries=3,
    )


def _kickoff(*, inputs: dict[str, Any], use_fallback: bool) -> Any:
    agent = _character_director_agent(use_fallback=use_fallback)
    task = _character_task(agent)
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        max_rpm=config.MAX_RPM,
        memory=False,
        verbose=False,
    )
    return crew.kickoff(inputs=inputs)


def _as_concept(value: Any) -> Optional[CharacterConcept]:
    if isinstance(value, CharacterConcept):
        return value
    if isinstance(value, dict):
        try:
            return CharacterConcept.model_validate(value)
        except Exception:  # noqa: BLE001 - malformed candidate is skipped
            return None
    return None


def _coerce_concept(result: Any) -> CharacterConcept:
    candidates = [
        getattr(output, "pydantic", None)
        for output in (getattr(result, "tasks_output", None) or [])
    ]
    candidates.extend(
        [
            getattr(result, "pydantic", None),
            getattr(result, "json_dict", None),
        ]
    )
    for candidate in reversed(candidates):
        concept = _as_concept(candidate)
        if concept is not None:
            return concept
    raise RuntimeError(
        "The Character Director finished but did not return a structured "
        "CharacterConcept. Check the task output logs above."
    )


def _is_retryable(exc: BaseException) -> bool:
    return isinstance(exc, config.UpstreamModelError) or config.is_rate_limit_or_unavailable(
        exc
    )


def generate_character_concept(
    brief: str,
    *,
    name: str = "",
    art_style: str = "",
) -> CharacterConcept:
    """Generate a character bible from a short description using one agent."""
    brief = brief.strip()
    if not brief:
        raise ValueError("character description must not be empty")
    name_hint = name.strip()
    style = art_style.strip() or config.DEFAULT_ART_STYLE
    inputs = {
        "character_brief": brief,
        "name_hint": name_hint,
        "art_style": style,
    }

    try:
        result = _kickoff(inputs=inputs, use_fallback=False)
    except Exception as exc:  # noqa: BLE001 - classify before deciding to retry
        if not _is_retryable(exc):
            raise
        try:
            result = _kickoff(inputs=inputs, use_fallback=True)
        except Exception as fallback_exc:  # noqa: BLE001 - wrap for the CLI
            raise config.UpstreamModelError(
                "OpenRouter free models are rate-limited or unavailable right now. "
                "Wait a minute and retry, or switch to a different :free model."
            ) from fallback_exc

    concept = _coerce_concept(result)
    concept.brief = brief
    if name_hint:
        concept.name = name_hint
        concept.id = slugify(name_hint)
    if not concept.default_visual_style:
        concept.default_visual_style = style
    return concept


def _guess_name(brief: str) -> str:
    named = re.search(
        r"\b(?:named|called)\s+([A-Z][\w'-]+(?:\s+[A-Z][\w'-]+)?)",
        brief,
    )
    if named:
        return named.group(1).strip()
    leading = re.match(r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", brief.strip())
    if leading and leading.group(1).lower() not in {"a", "an", "the"}:
        return leading.group(1).strip()
    return "Unnamed Character"


def build_character_scaffold(
    brief: str,
    *,
    name: str = "",
    art_style: str = "",
) -> CharacterConcept:
    """Build a deterministic no-model scaffold for testing and offline edits."""
    brief = brief.strip()
    if not brief:
        raise ValueError("character description must not be empty")
    character_name = name.strip() or _guess_name(brief)
    style = art_style.strip() or config.DEFAULT_ART_STYLE
    return CharacterConcept(
        name=character_name,
        brief=brief,
        summary=brief.rstrip(".") + ".",
        nature=CharacterNature(
            role="To be defined",
            core_trait="To be defined from the brief",
            motivation="To be defined",
            want="To be defined",
            need="To be defined",
            arc="To be defined",
            hooks=[brief],
        ),
        visual_tokens=brief,
        anatomy="To be defined for the final visual pass.",
        default_visual_style=style,
        notes=(
            "Deterministic scaffold generated without a model. Expand with the "
            "Character Director or edit these fields manually."
        ),
    )


def render_character_markdown(concept: CharacterConcept) -> str:
    """Render a human-readable character bible."""
    nature = concept.nature
    lines = [
        f"# {concept.name} (`{concept.id}`)",
        "",
        "## High-Level Brief",
        "",
        concept.brief or "—",
        "",
        "## Summary",
        "",
        concept.summary or "—",
        "",
        "## Nature",
        "",
    ]
    for label, value in (
        ("Role", nature.role),
        ("Archetype", nature.archetype),
        ("Core trait", nature.core_trait),
        ("Motivation", nature.motivation),
        ("Want", nature.want),
        ("Need", nature.need),
        ("Wound", nature.wound),
        ("Fear", nature.fear),
        ("Secret", nature.secret),
        ("Arc", nature.arc),
        ("Voice", nature.voice),
    ):
        if value:
            lines.append(f"- **{label}:** {value}")
    lines.append("")

    if nature.mannerisms:
        lines.extend(["## Mannerisms", ""])
        lines.extend(f"- {item}" for item in nature.mannerisms)
        lines.append("")
    if nature.relationships:
        lines.extend(["## Relationships", ""])
        lines.extend(f"- {item}" for item in nature.relationships)
        lines.append("")
    if nature.hooks:
        lines.extend(["## Story Hooks", ""])
        lines.extend(f"- {item}" for item in nature.hooks)
        lines.append("")

    lines.extend(
        [
            "## Prompt-Ready Visual Description",
            "",
            concept.visual_tokens or "—",
            "",
        ]
    )
    if concept.anatomy:
        lines.extend(["**Anatomy:** " + concept.anatomy, ""])
    if concept.palette:
        lines.extend(["**Palette:** " + ", ".join(concept.palette), ""])
    if concept.distinctive_features:
        lines.extend(["**Distinctive features:**", ""])
        lines.extend(f"- {item}" for item in concept.distinctive_features)
        lines.append("")
    if concept.allowed_variations:
        lines.extend(["**Allowed variations:**", ""])
        lines.extend(f"- {item}" for item in concept.allowed_variations)
        lines.append("")
    if concept.signature_props:
        lines.extend(["## Signature Props", ""])
        lines.extend(f"- {item}" for item in concept.signature_props)
        lines.append("")
    if concept.default_visual_style:
        lines.extend(["## Rendering Note", "", concept.default_visual_style, ""])
    if concept.notes:
        lines.extend(["## Notes", "", concept.notes, ""])
    return "\n".join(lines)


def _output_base(output_prefix: OutputPrefix) -> Path:
    prefix = Path(output_prefix)
    if prefix.suffix.lower() in {".json", ".md"}:
        prefix = prefix.with_suffix("")
    return prefix


def export_character_outputs(
    concept: CharacterConcept,
    output_prefix: OutputPrefix,
) -> tuple[Path, Path]:
    """Write ``<prefix>.json`` and ``<prefix>.md`` character artifacts."""
    prefix = _output_base(output_prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    json_path = Path(f"{prefix}.json")
    md_path = Path(f"{prefix}.md")
    json_path.write_text(
        json.dumps(concept.model_dump(mode="json"), indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    md_path.write_text(
        render_character_markdown(concept).rstrip() + "\n",
        encoding="utf-8",
    )
    return json_path, md_path
