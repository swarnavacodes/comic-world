"""Sequential task definitions with explicit context chaining."""

from typing import Any, Tuple

from crewai import Task
from crewai.tasks.task_output import TaskOutput

from .agents import ComicAgents
from .schemas import ComicScriptOutput, QAReport


def make_script_guardrail(expected_panels: int):
    """Build a guardrail that enforces the structural contract of the final script."""

    def guardrail(output: TaskOutput) -> Tuple[bool, Any]:
        script = output.pydantic
        if script is None:
            return (
                False,
                "No structured ComicScriptOutput was produced. Return valid JSON "
                "matching the requested schema.",
            )

        if isinstance(script, dict):
            try:
                script = ComicScriptOutput.model_validate(script)
            except Exception as exc:  # noqa: BLE001 - surface the validation reason
                return False, f"ComicScriptOutput validation failed: {exc}"

        if not isinstance(script, ComicScriptOutput):
            return False, "Final output was not a ComicScriptOutput instance."

        if not script.characters:
            return False, "At least one locked CharacterSheet is required."

        if not script.panels:
            return False, "At least one ComicPanel is required."

        if expected_panels and len(script.panels) != expected_panels:
            return (
                False,
                f"Expected exactly {expected_panels} panels but received "
                f"{len(script.panels)}.",
            )

        numbers = [panel.panel_number for panel in script.panels]
        if numbers != list(range(1, len(numbers) + 1)):
            return (
                False,
                "panel_number values must be sequential starting at 1 "
                f"(received {numbers}).",
            )

        for panel in script.panels:
            if not panel.image_generation_prompt.strip():
                return (
                    False,
                    f"Panel {panel.panel_number} is missing an image_generation_prompt.",
                )

        return True, output

    return guardrail


def make_qa_guardrail():
    """Validate that the Prompt QA agent returned a structured QAReport."""

    def guardrail(output: TaskOutput) -> Tuple[bool, Any]:
        report = output.pydantic
        if report is None:
            return False, "No structured QAReport was produced."
        if isinstance(report, dict):
            try:
                report = QAReport.model_validate(report)
            except Exception as exc:  # noqa: BLE001
                return False, f"QAReport validation failed: {exc}"
        if not isinstance(report, QAReport):
            return False, "QA output was not a QAReport instance."
        return True, output

    return guardrail


def build_tasks(
    agents: ComicAgents,
    *,
    panel_count: int,
) -> list[Task]:
    """Create the sequential tasks with explicit context dependencies."""

    story_task = Task(
        description=(
            "Write a {panel_count}-panel comic beat sheet for the following premise.\n\n"
            "Premise: {premise}\n"
            "Art style: {art_style}\n\n"
            "Number the panels 1 through {panel_count}. For each panel provide:\n"
            "- The narrative action and staging.\n"
            "- The emotional subtext.\n"
            "- Any narrative captions.\n"
            "- One to three speech bubbles, each 25 words or fewer.\n"
            "- The page-turn hook or transition where relevant.\n\n"
            "Only stage actions that can be drawn in a single still image. Keep the "
            "pacing tight and end on a strong dramatic beat."
        ),
        expected_output=(
            "A panel-by-panel beat sheet numbered 1 to {panel_count}, each panel "
            "listing action, emotional subtext, captions, speech bubbles of 25 words "
            "or fewer, and the transition from the previous panel."
        ),
        agent=agents.story_writer,
    )

    art_design_task = Task(
        description=(
            "Using the beat sheet from the previous task, build the canonical visual "
            "bible.\n\n"
            "1. Write a Global Art Style Guide covering rendering style, linework, "
            "coloring medium, palette, visual references, era aesthetic, shadow "
            "rules, atmosphere, camera conventions, composition conventions, and "
            "typography matching: {art_style}.\n"
            "2. For every named character, write a Character Reference Card with a "
            "stable ID, immutable visual_tokens (age, build, hair, face, exact "
            "outfit, colors, signature props), canonical anatomy, palette, "
            "distinctive features, and allowed variations. Never leave a creature's "
            "anatomy ambiguous.\n"
            "3. For every recurring location, write an Environment Reference with an "
            "ID, locked layout, fixed light sources, and key objects.\n"
            "4. For every recurring prop, write a Prop Reference with an ID, visual "
            "tokens, and named states.\n\n"
            "Repeatable IDs and tokens are the single source of truth for later "
            "prompt assembly. Do not duplicate full descriptions into every panel."
        ),
        expected_output=(
            "A canonical art bible with IDs: character sheets including anatomy and "
            "palette, environment references with locked layouts, and prop references "
            "with named states."
        ),
        agent=agents.character_designer,
        context=[story_task],
    )

    camera_lighting_task = Task(
        description=(
            "Create a technical shot list for all {panel_count} panels from the beat "
            "sheet, using the canonical art bible and location layout from the "
            "previous task.\n\n"
            "For each panel specify:\n"
            "- Panel shape and aspect ratio.\n"
            "- Shot size, camera angle, and lens feel.\n"
            "- Foreground and background layering.\n"
            "- Key and rim light direction relative to the locked light sources, "
            "color temperature, shadow density, and atmosphere.\n\n"
            "Match the lighting to the emotional subtext and keep light-source "
            "positions consistent with the environment reference."
        ),
        expected_output=(
            "A panel-numbered technical shot list for {panel_count} panels covering "
            "aspect ratio, framing, camera angle, lens, layering, and lighting "
            "anchored to fixed light sources."
        ),
        agent=agents.cinematographer,
        context=[story_task, art_design_task],
    )

    scene_continuity_task = Task(
        description=(
            "Build a panel-by-panel scene continuity log for all {panel_count} "
            "panels using the beat sheet, canonical environment layout, and shot "
            "list.\n\n"
            "For each panel record:\n"
            "- Environment ID and the locked room geometry.\n"
            "- Every visible character ID with position and orientation.\n"
            "- Every visible prop ID with its active state.\n"
            "- Light-source positions and whether they changed.\n"
            "- Weather and environmental changes.\n"
            "- The transition from the previous panel (camera move, character move, "
            "time jump, or cut).\n\n"
            "Identify impossible or unexplained transitions before prompts are "
            "written. Flag teleporting characters, props that change state with no "
            "cause, moved doors/windows, and swapped light directions. Propose a fix "
            "for each contradiction."
        ),
        expected_output=(
            "A panel-numbered continuity log with environment IDs, character "
            "positions/orientations, prop states, fixed lighting, weather, and "
            "explicit transitions, plus a list of contradictions and fixes."
        ),
        agent=agents.scene_continuity,
        context=[story_task, art_design_task, camera_lighting_task],
    )

    visual_storytelling_task = Task(
        description=(
            "Evaluate every panel as a visual storytelling unit, using the shot list "
            "and continuity log.\n\n"
            "For each panel state:\n"
            "- The single dominant visual idea the reader should notice first.\n"
            "- The focal point and where the eye should travel.\n"
            "- At most three secondary details that support the dominant idea.\n"
            "- The intended emotional read and what the panel communicates.\n"
            "- How the composition transitions from the previous panel.\n\n"
            "Flag panels where too many visual actions compete. Recommend a more "
            "focused composition without changing the story's meaning. Do not add "
            "new plot beats."
        ),
        expected_output=(
            "A panel-numbered visual storytelling review with one dominant idea, "
            "focal point, at most three supporting details, emotional read, and a "
            "focus recommendation for overloaded panels."
        ),
        agent=agents.visual_storyteller,
        context=[story_task, art_design_task, camera_lighting_task, scene_continuity_task],
    )

    compile_script_task = Task(
        description=(
            "Merge the beat sheet, canonical art bible, technical shot list, "
            "continuity log, and visual storytelling review into the final "
            "production script.\n\n"
            "Produce a ComicScriptOutput containing:\n"
            "- title and art_style_guide.\n"
            "- story with premise, narrative direction, structure, beats, character "
            "relationships, and notes synthesized from the beat sheet.\n"
            "- art_bible with global style, visual references, linework, palette, "
            "lighting rules, shadow rules, atmosphere, camera conventions, "
            "composition conventions, typography, negative rules, and lettering "
            "rules.\n"
            "- characters with stable IDs, visual_tokens, anatomy, palette, "
            "distinctive features, and allowed variations.\n"
            "- environments with IDs, layout, light sources, and key objects.\n"
            "- props with IDs, visual tokens, and named states.\n"
            "- exactly {panel_count} ComicPanel entries, numbered 1 to {panel_count}. "
            "Each panel must include panel_layout, camera_shot_and_angle, "
            "lighting_and_mood, visual_action, dialogue_and_sfx, character_ids, "
            "environment_id, prop_ids, composition, continuity, and character_states. "
            "Put scene-specific expression, pose, gesture, position, emotional state, "
            "and temporary appearance changes in character_states, never in the "
            "immutable character sheets. Use the ID references; never paste full "
            "character or art-bible descriptions into every panel.\n"
            "- lettering (dialogue, captions, sound_effects) kept separate from image "
            "instructions.\n"
            "- a draft image_generation_prompt per panel. It may be rough; the "
            "provider-specific assembler rebuilds the final prompt from canonical "
            "references.\n\n"
            "Never put speech bubbles, captions, SFX, or lettering into the "
            "image_generation_prompt."
        ),
        expected_output=(
            "A single valid ComicScriptOutput with canonical IDs, art bible, "
            "environment and prop references, exactly {panel_count} panels with "
            "composition and continuity state, separated lettering, and draft image "
            "prompts."
        ),
        agent=agents.panel_editor,
        context=[
            story_task,
            art_design_task,
            camera_lighting_task,
            scene_continuity_task,
            visual_storytelling_task,
        ],
        output_pydantic=ComicScriptOutput,
        guardrail=make_script_guardrail(panel_count),
        max_retries=3,
    )

    prompt_qa_task = Task(
        description=(
            "Audit the compiled production script before image generation.\n\n"
            "Check every panel for:\n"
            "- Contradictory instructions, including conflicting lighting or weather.\n"
            "- Missing or unknown character, environment, or prop references.\n"
            "- Ambiguous anatomy or appearance (especially non-human characters).\n"
            "- Dialogue, captions, SFX, lettering, or watermarks leaking into image "
            "prompts.\n"
            "- Repeated Art Bible or character descriptions.\n"
            "- Unclear camera directions.\n"
            "- Missing spatial continuity information.\n"
            "- Characters mentioned in the action but missing from the visual "
            "composition.\n"
            "- Cross-panel issues: unexplained location changes, impossible "
            "transitions, duplicate prompts, unexplained character or prop state "
            "changes, palette drift, and light-source conflicts.\n\n"
            "Return a QAReport. Each finding must include issue_id, category, "
            "severity (critical, major, minor, info, or suggestion), panel_number "
            "when applicable, "
            "description, why_it_matters, recommended_correction, and "
            "human_approval_required. Distinguish objective contradictions from "
            "creative suggestions. Do not silently rewrite creative decisions."
        ),
        expected_output=(
            "A valid QAReport with actionable, panel-numbered findings and severities "
            "for all objective contradictions and missing references."
        ),
        agent=agents.prompt_qa,
        context=[compile_script_task, scene_continuity_task, visual_storytelling_task],
        output_pydantic=QAReport,
        guardrail=make_qa_guardrail(),
        max_retries=2,
    )

    return [
        story_task,
        art_design_task,
        camera_lighting_task,
        scene_continuity_task,
        visual_storytelling_task,
        compile_script_task,
        prompt_qa_task,
    ]
