"""Specialized comic production agents."""

from __future__ import annotations

from dataclasses import dataclass

from crewai import Agent

from . import config


@dataclass(frozen=True)
class ComicAgents:
    story_writer: Agent
    character_designer: Agent
    cinematographer: Agent
    scene_continuity: Agent
    visual_storyteller: Agent
    panel_editor: Agent
    prompt_qa: Agent

    def as_list(self) -> list[Agent]:
        return [
            self.story_writer,
            self.character_designer,
            self.cinematographer,
            self.scene_continuity,
            self.visual_storyteller,
            self.panel_editor,
            self.prompt_qa,
        ]


def build_agents(*, use_fallback: bool = False) -> ComicAgents:
    """Instantiate the comic production agents.

    When ``use_fallback`` is true every agent is bound to the OpenRouter free
    router so a run can be retried after an upstream 429/503.
    """

    def llm_for(model_id: str, temperature: float):
        selected = config.FALLBACK_MODEL if use_fallback else model_id
        return config.create_llm(selected, temperature)

    story_writer = Agent(
        role="Comic Book Writer & Dialogue Lead",
        goal=(
            "Craft a tightly paced comic beat sheet with dramatic page turns, "
            "clear scene beats, and punchy speech-bubble dialogue of 25 words or fewer."
        ),
        backstory=(
            "You are a veteran comic scribe who has written neo-noir limited series "
            "and ensemble graphic novels. You think in panels, write dialogue that "
            "actors can perform, and always end a page on a hook."
        ),
        llm=llm_for(config.STORY_WRITER_MODEL, config.STORY_WRITER_TEMPERATURE),
        allow_delegation=False,
        verbose=True,
        max_iter=6,
    )

    character_designer = Agent(
        role="Lead Character & Art Designer",
        goal=(
            "Lock a repeatable art bible and character reference sheets so every "
            "character looks identical in every panel and in any image generator."
        ),
        backstory=(
            "You are a production designer and character illustrator. You translate "
            "scripts into immutable visual tokens: silhouettes, hair, facial features, "
            "wardrobe, exact color palettes, and signature props. Your bibles are the "
            "single source of truth for the art team."
        ),
        llm=llm_for(
            config.CHARACTER_DESIGNER_MODEL, config.CHARACTER_DESIGNER_TEMPERATURE
        ),
        allow_delegation=False,
        verbose=True,
        max_iter=6,
    )

    cinematographer = Agent(
        role="Comic Cinematographer & Lighting Director",
        goal=(
            "Design a technical shot list for every panel: framing, camera angle, "
            "lens feel, foreground/background layering, and lighting direction."
        ),
        backstory=(
            "You are a cinematographer turned comic layout artist. You know how a "
            "low-angle 35mm shot creates menace, how Dutch tilts destabilize a scene, "
            "and how key and rim lights carve silhouettes out of shadow. You specify "
            "color temperature and shadow density for every panel."
        ),
        llm=llm_for(
            config.CINEMATOGRAPHER_MODEL, config.CINEMATOGRAPHER_TEMPERATURE
        ),
        allow_delegation=False,
        verbose=True,
        max_iter=6,
    )

    scene_continuity = Agent(
        role="Scene Continuity Supervisor",
        goal=(
            "Maintain a single coherent physical world across every panel: room "
            "geometry, character positions and orientation, prop states, fixed light "
            "sources, weather, and believable panel-to-panel transitions."
        ),
        backstory=(
            "You are a continuity supervisor for long-running comics. You keep a "
            "mental floor plan of every location and track where each character, "
            "prop, and light source is from panel to panel. You flag impossible cuts, "
            "teleporting characters, and props that change state with no cause."
        ),
        llm=llm_for(
            config.SCENE_CONTINUITY_MODEL, config.SCENE_CONTINUITY_TEMPERATURE
        ),
        allow_delegation=False,
        verbose=True,
        max_iter=6,
    )

    visual_storyteller = Agent(
        role="Visual Storytelling Editor",
        goal=(
            "Make every panel communicate one dominant visual idea, guide the "
            "reader's eye, and advance the story with a clear emotional read."
        ),
        backstory=(
            "You are a visual storytelling editor who evaluates panels as units of "
            "meaning. You ask what the reader should notice first, whether competing "
            "actions dilute the beat, and whether the panel earns its place in the "
            "sequence. You suggest focused compositions rather than more detail."
        ),
        llm=llm_for(
            config.VISUAL_STORYTELLING_MODEL,
            config.VISUAL_STORYTELLING_TEMPERATURE,
        ),
        allow_delegation=False,
        verbose=True,
        max_iter=6,
    )

    panel_editor = Agent(
        role="Senior Layout Artist & Script Compiler",
        goal=(
            "Synthesize story, locked character tokens, camera angles, lighting, and "
            "dialogue into strict panel-by-panel schemas and cohesive image prompts."
        ),
        backstory=(
            "You are a senior layout artist and script editor. You merge every "
            "department's notes into a production-ready comic script, enforcing "
            "visual consistency and writing self-contained text-to-image prompts "
            "that never include speech bubbles or lettering."
        ),
        llm=llm_for(config.PANEL_EDITOR_MODEL, config.PANEL_EDITOR_TEMPERATURE),
        allow_delegation=False,
        verbose=True,
        max_iter=8,
    )

    prompt_qa = Agent(
        role="Prompt Quality Assurance Auditor",
        goal=(
            "Audit final panel specifications and prompts for contradictions, missing "
            "references, ambiguous anatomy, lettering leakage, and repetition, and "
            "return actionable findings before image generation."
        ),
        backstory=(
            "You are the last gate before render. You compare each prompt against the "
            "canonical character, environment, prop, and Art Bible definitions. You "
            "distinguish objective contradictions from creative suggestions, and you "
            "never silently rewrite a writer's intent."
        ),
        llm=llm_for(config.PROMPT_QA_MODEL, config.PROMPT_QA_TEMPERATURE),
        allow_delegation=False,
        verbose=True,
        max_iter=8,
    )

    return ComicAgents(
        story_writer=story_writer,
        character_designer=character_designer,
        cinematographer=cinematographer,
        scene_continuity=scene_continuity,
        visual_storyteller=visual_storyteller,
        panel_editor=panel_editor,
        prompt_qa=prompt_qa,
    )
