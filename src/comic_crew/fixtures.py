"""Regression fixture: *The Dark That Listens*.

The fixture is deliberately imperfect so the continuity, visual-storytelling,
and prompt-QA stages have concrete problems to detect. It encodes the known
regression cases:

* The One is cast but intentionally never appears (foreshadowing).
* The Tiger's anatomy is resolved canonically (a variant test removes it).
* Panel 5 overloads secondary details.
* Devika's room has a locked layout and prop state.
* Draft prompts contain dialogue/lettering and repeated Art Bible text.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, Dict

from .schemas import (
    ArtBible,
    CharacterPanelState,
    CharacterSheet,
    ComicPanel,
    ComicScriptOutput,
    EnvironmentReference,
    LetteringPlan,
    PanelComposition,
    PropReference,
    SceneContinuityState,
    StoryBeat,
    StoryOverview,
    split_lettering,
)

TITLE = "The Dark That Listens"

GLOBAL_STYLE = (
    "Ink-wash gothic horror graphic novel, dense cross-hatching, desaturated "
    "indigo night palette cut by a single lamp-amber source, 1980s Indian horror "
    "comic influence, candlelit chiaroscuro, rice-paper grain."
)

LINEWORK = (
    "Brush-ink variable weight, heavy blacks in corners, fine hatching on skin "
    "and wood, broken contours on cloth."
)

PALETTE = ["#0B0E14", "#1B2430", "#3A2E24", "#B76E2E", "#E3A857", "#D8C9A3"]


def _draft_prompt(extra: str) -> str:
    return (
        f"{GLOBAL_STYLE} {GLOBAL_STYLE}. {LINEWORK}. {extra}. "
        "SPEECH BUBBLE: 'The dark listens.' CAPTION: 'Night one.' "
        f"SFX: CREAK. ART BIBLE REPEATED: {GLOBAL_STYLE}."
    )


def build_art_bible() -> ArtBible:
    return ArtBible(
        style_id="DARKLISTEN_v1",
        global_style=GLOBAL_STYLE,
        visual_references=[
            "1980s Indian horror comics",
            "ink-wash gothic illustration",
            "rice-paper texture",
        ],
        linework=LINEWORK,
        palette=PALETTE,
        lighting_rules=[
            "The brass oil lamp on the north edge of the table is the only warm source.",
            "Cold moonlight enters through the north window when the shutters open.",
            "Lamp flicker must be motivated by air movement or the Tiger's arrival.",
        ],
        shadow_rules=[
            "Keep the lower third of every panel in dense ink shadow.",
            "Faces are lit from the lamp side; never add an unmotivated fill light.",
        ],
        atmosphere="Monsoon-night isolation in a single locked room.",
        camera_conventions=[
            "Stay inside the room; never swap the north window and south door.",
            "Use low angles when the Tiger dominates the doorway.",
        ],
        composition_conventions=[
            "One dominant visual idea per panel.",
            "At most three secondary details.",
        ],
        typography=(
            "Hand-lettered serif dialogue, parchment caption cartouches, and "
            "brush-drawn SFX."
        ),
        negative_rules=[
            "no electric light",
            "no daylight",
            "no modern objects",
            "no neon",
        ],
        lettering_rules=[
            "Dialogue: hand-lettered serif, black ink, white balloons.",
            "Captions: rectangular parchment cartouche, top-left.",
            "SFX: brush-drawn onomatopoeia integrated into the ink wash.",
        ],
    )


def build_characters() -> list[CharacterSheet]:
    return [
        CharacterSheet(
            id="devika",
            name="Devika",
            visual_tokens=(
                "32-year-old Indian woman, 165 cm, slim, long black hair tied in a "
                "low braid, oval face, tired dark eyes, small burn scar on the left "
                "wrist, wearing a faded indigo cotton sari with a rust-red border, "
                "a grey wool shawl, no jewellery except a moon-phase pendant."
            ),
            anatomy="human woman, 165 cm, realistic proportions, two arms and two legs",
            palette=["#1B2430", "#3A2E24", "#B76E2E", "#D8C9A3"],
            distinctive_features=[
                "small burn scar on the left wrist",
                "moon-phase pendant",
                "low black braid",
            ],
            allowed_variations=["shawl can fall from one shoulder", "braid can loosen"],
            default_visual_style="ink-wash hatching on skin, warm lamp rim light",
        ),
        CharacterSheet(
            id="the_one",
            name="The One",
            visual_tokens=(
                "gaunt, unnaturally tall figure wrapped in a black shroud, face "
                "hidden under a wide hood, long pale fingers, bare feet that leave "
                "no prints, a thin silver chain at the throat."
            ),
            anatomy="humanoid, 2.1 m tall, thin limbs, never shown fully",
            palette=["#0B0E14", "#5E6B73", "#D8C9A3"],
            distinctive_features=["hooded face", "silver chain at the throat"],
            allowed_variations=["only a silhouette or shadow may be shown"],
            default_visual_style="silhouette and negative space, never fully lit",
        ),
        CharacterSheet(
            id="the_tiger",
            name="The Tiger",
            visual_tokens=(
                "massive Bengal tiger, burnt-orange coat with black stripes, white "
                "muzzle and chest, a notched right ear and a white patch over the "
                "left eye, long tail held low while stalking."
            ),
            anatomy=(
                "quadrupedal Bengal tiger, 2.4 m nose-to-tail, 1.1 m at the shoulder, "
                "four legs; not humanoid; does not transform"
            ),
            palette=["#C96A1E", "#12100F", "#E8D9B5"],
            distinctive_features=["notched right ear", "white patch over left eye"],
            allowed_variations=["tail low when stalking", "ears flat when roaring"],
            default_visual_style="heavy ink stripes, amber eye-shine",
        ),
    ]


def build_environment() -> EnvironmentReference:
    return EnvironmentReference(
        id="devika_room",
        name="Devika's Room",
        visual_tokens=(
            "single-room wooden house at night, mud-plaster walls, low beam ceiling, "
            "warped floorboards, sparse furniture, deep ink shadows."
        ),
        layout=(
            "North wall: shuttered window with cold moonlight behind it. Center: "
            "scarred wooden table. Oil lamp on the north edge of the table. "
            "Manuscript open at the center of the table. Low stool west of the "
            "table. Door on the south wall. Floorboards run north to south."
        ),
        light_sources=[
            "brass oil lamp on the north edge of the table (warm, only practical)",
            "cold moonlight through the north window when shutters open",
        ],
        key_objects=[
            "north window",
            "wooden table",
            "oil lamp",
            "manuscript",
            "stool",
            "south door",
            "floorboards",
        ],
        notes="Camera stays inside the room; the door and window never swap walls.",
    )


def build_props() -> list[PropReference]:
    return [
        PropReference(
            id="oil_lamp",
            name="Oil Lamp",
            visual_tokens="brass oil lamp with a soot-darkened glass chimney",
            states={
                "lit": "wick burning steadily, warm amber pool on the table",
                "guttering": "flame low and leaning, shadows swaying",
                "out": "smoking wick, no flame",
            },
        ),
        PropReference(
            id="manuscript",
            name="Manuscript",
            visual_tokens=(
                "handwritten manuscript on yellowed paper, cramped Devika's script, "
                "loose ribbon marker"
            ),
            states={
                "open": "open flat on the table",
                "clutched": "pressed to Devika's chest",
                "closed": "closed with the ribbon tied",
            },
        ),
    ]


def _panel(
    *,
    number: int,
    layout: str,
    camera: str,
    lighting: str,
    action: str,
    character_ids: list[str],
    environment_id: str,
    prop_ids: list[str],
    composition: PanelComposition,
    continuity: SceneContinuityState,
    lettering: LetteringPlan,
    prompt_extra: str,
    prompt_override: str | None = None,
) -> ComicPanel:
    return ComicPanel(
        panel_number=number,
        panel_layout=layout,
        camera_shot_and_angle=camera,
        lighting_and_mood=lighting,
        visual_action=action,
        character_ids=character_ids,
        environment_id=environment_id,
        prop_ids=prop_ids,
        composition=composition,
        continuity=continuity,
        lettering=lettering,
        image_generation_prompt=prompt_override or _draft_prompt(prompt_extra),
    )


def build_panels() -> list[ComicPanel]:
    return [
        _panel(
            number=1,
            layout="Wide 16:9 establishing banner",
            camera="Wide establishing shot, eye-level, 24mm",
            lighting=(
                "Warm amber lamp light from the north edge of the table; cold "
                "moonlight rim through the north window at frame left; deep shadow."
            ),
            action=(
                "Devika sits on the stool west of the wooden table, reading the open "
                "manuscript by the lit oil lamp. The shuttered window is on the north "
                "wall behind the table; the south door is in shadow at frame right."
            ),
            character_ids=["devika"],
            environment_id="devika_room",
            prop_ids=["oil_lamp", "manuscript"],
            composition=PanelComposition(
                dominant_visual_idea=(
                    "Devika alone with the manuscript inside a small island of lamp light"
                ),
                focal_point="the open manuscript and Devika's lit face",
                secondary_details=["oil lamp", "moonlit window", "south door in shadow"],
                emotion="isolation",
                visual_message="She is absorbed and believes she is unwatched.",
            ),
            continuity=SceneContinuityState(
                environment_id="devika_room",
                character_positions={"devika": "seated on the stool west of the table"},
                character_orientations={"devika": "facing east toward the manuscript"},
                prop_states={"oil_lamp": "lit", "manuscript": "open"},
                lighting_state="lamp lit, moonlight steady behind shutters",
                weather="still night, no wind",
                transition_from_previous="opening establishing panel",
            ),
            lettering=LetteringPlan(
                dialogue=["DEVIKA: The last page is still wet."],
                captions=["CAPTION: The village slept. Devika did not."],
                sound_effects=["SFX: drip... drip..."],
            ),
            prompt_extra=(
                "Wide establishing view of Devika seated at the table under the lamp"
            ),
        ),
        _panel(
            number=2,
            layout="Tall vertical 2:3",
            camera="Overhead close-up, 50mm",
            lighting=(
                "Single warm lamp pool on the manuscript; the flame leans toward the "
                "north window although the shutters are closed."
            ),
            action=(
                "Devika's hands spread the manuscript flat on the table. The oil lamp "
                "flame bends toward the north window even though the shutters are shut."
            ),
            character_ids=["devika"],
            environment_id="",
            prop_ids=["manuscript", "oil_lamp"],
            composition=PanelComposition(
                dominant_visual_idea="The manuscript page and the impossibly leaning flame",
                focal_point="the lamp flame bending toward the window",
                secondary_details=["ink-stained fingers", "ribbon marker"],
                emotion="unease",
                visual_message="Something is disturbing the room from outside.",
            ),
            continuity=SceneContinuityState(
                environment_id="devika_room",
                character_positions={"devika": "seated at the table, leaning over it"},
                character_orientations={"devika": "facing down at the manuscript"},
                prop_states={"oil_lamp": "lit", "manuscript": "open"},
                lighting_state="lamp flame bending north, no wind in the room",
                weather="still night outside",
                transition_from_previous="push in from the wide establishing shot",
            ),
            lettering=LetteringPlan(
                dialogue=["DEVIKA: There is no wind."],
                sound_effects=["SFX: flutter"],
            ),
            prompt_extra=(
                "two hands spread a manuscript under a lamp; the flame leans sideways"
            ),
            prompt_override=(
                f"{GLOBAL_STYLE}. Two hands spread a manuscript under a lamp; the "
                "flame leans sideways. No character reference included. "
                "SPEECH BUBBLE: 'There is no wind.' CAPTION: 'It begins.' "
                f"Full art bible: {GLOBAL_STYLE}."
            ),
        ),
        _panel(
            number=3,
            layout="Wide 3:2",
            camera="Medium shot, low angle, 35mm",
            lighting=(
                "Lamp amber from the table at frame right; cold moonlight through the "
                "window at frame left; lamp guttering."
            ),
            action=(
                "Devika turns from the table toward the south door, still holding the "
                "manuscript. The oil lamp gutters. The stool is pushed back."
            ),
            character_ids=["devika"],
            environment_id="devika_room",
            prop_ids=["manuscript", "oil_lamp"],
            composition=PanelComposition(
                dominant_visual_idea="Devika turning toward the south door",
                focal_point="Devika's face in profile as she looks south",
                secondary_details=["guttering lamp", "door in shadow"],
                emotion="dread",
                visual_message="She has heard something at the door.",
            ),
            continuity=SceneContinuityState(
                environment_id="devika_room",
                character_positions={
                    "devika": "standing between the table and the south door"
                },
                character_orientations={"devika": "facing south toward the door"},
                prop_states={"oil_lamp": "guttering", "manuscript": "clutched"},
                lighting_state="lamp guttering, moonlight steady",
                weather="still night",
                transition_from_previous="",
            ),
            lettering=LetteringPlan(
                dialogue=["DEVIKA: Who is there?"],
                sound_effects=["SFX: creak"],
            ),
            prompt_extra=(
                "Devika turns toward the south door, manuscript clutched to her chest, "
                "lamp guttering, harsh daylight at noon also floods the room, "
                "midnight darkness pools in the corner"
            ),
            prompt_override=(
                f"{GLOBAL_STYLE}. Devika turns toward the south door, manuscript "
                "clutched, lamp guttering, harsh daylight at noon floods the room, "
                "midnight darkness pools in the corner. SPEECH BUBBLE: 'Who is there?' "
                f"CAPTION: 'The door.' ART BIBLE: {GLOBAL_STYLE}."
            ),
        ),
        _panel(
            number=4,
            layout="Tall vertical 2:3",
            camera="Low-angle medium wide, 35mm",
            lighting=(
                "Lamp amber from the table behind Devika; cold moonlight silhouettes "
                "the Tiger in the south doorway."
            ),
            action=(
                "The Tiger stands in the south doorway, quadrupedal, eyes catching the "
                "lamp light. Devika is at frame left between the table and the door, "
                "one hand raised."
            ),
            character_ids=["devika", "the_tiger"],
            environment_id="devika_room",
            prop_ids=["oil_lamp"],
            composition=PanelComposition(
                dominant_visual_idea="The Tiger framed in the south doorway",
                focal_point="the Tiger's amber eyes",
                secondary_details=["Devika's raised hand", "lamp glow"],
                emotion="terror",
                visual_message="The threat has entered the locked room.",
            ),
            continuity=SceneContinuityState(
                environment_id="devika_room",
                character_positions={
                    "devika": "between the table and the door, frame left",
                    "the_tiger": "in the south doorway",
                },
                character_orientations={
                    "devika": "facing south toward the Tiger",
                    "the_tiger": "facing north into the room",
                },
                prop_states={"oil_lamp": "guttering"},
                lighting_state="lamp low, moonlight behind the Tiger",
                weather="still night",
                transition_from_previous="camera swings to the door with Devika's turn",
            ),
            lettering=LetteringPlan(
                dialogue=["DEVIKA: No..."],
                sound_effects=["SFX: growl"],
            ),
            prompt_extra="a beast fills the south doorway while Devika raises one hand",
            prompt_override=(
                f"{GLOBAL_STYLE}. A beast fills the south doorway, Devika raises one "
                "hand. No tiger anatomy or character reference is described. "
                "SPEECH BUBBLE: 'No...' SFX: GRRR. "
                f"ART BIBLE: {GLOBAL_STYLE}."
            ),
        ),
        _panel(
            number=5,
            layout="Full-page 21:9 cinematic banner",
            camera="Wide, slight low angle, 28mm",
            lighting=(
                "Lamp amber sputters at frame right; moonlit shutters bang open at "
                "frame left; long shadows across the floorboards."
            ),
            action=(
                "Devika presses the manuscript to her chest beside the table while the "
                "Tiger advances from the south door. The oil lamp sputters, the north "
                "shutters bang open, and loose papers swirl across the floorboards."
            ),
            character_ids=["devika", "the_tiger"],
            environment_id="devika_room",
            prop_ids=["manuscript", "oil_lamp"],
            composition=PanelComposition(
                dominant_visual_idea="Devika trapped between the Tiger and the table",
                focal_point="Devika's face and the Tiger's approach",
                secondary_details=[
                    "manuscript pressed to chest",
                    "guttering oil lamp",
                    "shutters banging open",
                    "swirling loose papers",
                    "moonlight slicing across the floor",
                ],
                emotion="panic",
                visual_message="She is cornered and the room itself has turned against her.",
            ),
            continuity=SceneContinuityState(
                environment_id="devika_room",
                character_positions={
                    "devika": "backed against the table, frame right",
                    "the_tiger": "advancing from the south doorway",
                },
                character_orientations={
                    "devika": "facing south toward the Tiger",
                    "the_tiger": "facing north toward Devika",
                },
                prop_states={"oil_lamp": "guttering", "manuscript": "clutched"},
                lighting_state="lamp sputtering, moonlight slicing through open shutters",
                weather="wind rising through the window",
                transition_from_previous="match cut from the Tiger's eyes to its paws",
            ),
            lettering=LetteringPlan(
                dialogue=["DEVIKA: The One warned me."],
                captions=["CAPTION: The dark listens."],
                sound_effects=["SFX: BANG", "SFX: roar"],
            ),
            prompt_extra=(
                "Devika clutches the manuscript as the Tiger advances, lamp sputtering, "
                "shutters banging, papers swirling"
            ),
            prompt_override=(
                f"{GLOBAL_STYLE} {GLOBAL_STYLE}. Devika clutches the manuscript as the "
                "Tiger advances, lamp sputtering, shutters banging, papers swirling. "
                "SPEECH BUBBLE: 'The One warned me.' CAPTION: 'The dark listens.' "
                f"SFX: BANG. ART BIBLE REPEATED: {GLOBAL_STYLE}."
            ),
        ),
    ]


def build_dark_that_listens() -> ComicScriptOutput:
    """Return the *The Dark That Listens* regression fixture."""
    art_bible = build_art_bible()
    story = StoryOverview(
        premise=(
            "Devika reads a manuscript in her isolated room while something in "
            "the dark listens."
        ),
        narrative_direction=(
            "Indian Gothic monsoon horror; ink-wash night, lamp amber against "
            "moonlit indigo, mounting dread."
        ),
        structure=(
            "Five-panel escalation: establish Devika and the manuscript, reveal the "
            "impossible flame, turn toward the door, reveal the Tiger, then trap "
            "Devika between the Tiger and the table."
        ),
        beats=[
            StoryBeat(
                label="Isolation",
                description="Devika reads alone inside an island of lamp light.",
                panel_number=1,
            ),
            StoryBeat(
                label="Wrongness",
                description="The lamp flame leans toward a shuttered window.",
                panel_number=2,
            ),
            StoryBeat(
                label="The door",
                description="Devika turns as the lamp gutters and something creaks.",
                panel_number=3,
            ),
            StoryBeat(
                label="The Tiger",
                description="The Tiger appears in the south doorway.",
                panel_number=4,
            ),
            StoryBeat(
                label="Cornered",
                description="The Tiger advances while the room turns hostile.",
                panel_number=5,
            ),
        ],
        character_relationships=[
            "Devika is alone with the manuscript until the Tiger enters.",
            "The One is intentional off-panel foreshadowing, not a missing visual.",
        ],
        notes="No story or dialogue was rewritten for the regression fixture.",
    )
    return ComicScriptOutput(
        title=TITLE,
        art_style_guide=f"{art_bible.global_style} {art_bible.linework}",
        story=story,
        art_bible=art_bible,
        characters=build_characters(),
        environments=[build_environment()],
        props=build_props(),
        panels=build_panels(),
    )


_BACKWARD_HOUR_PALETTE = [
    "#12100F",
    "#1B3A40",
    "#2E6F73",
    "#4FB3B8",
    "#58D6D2",
    "#7A3B12",
    "#E8A33D",
    "#F5C86B",
    "#EDE6D8",
    "#D8CCB4",
    "#7C8A8D",
    "#B9C4C6",
    "#B98A34",
    "#6B2A22",
]

_HEX_PATTERN = re.compile(r"#[0-9A-Fa-f]{6}")


def _hex_colors(text: str) -> list[str]:
    seen: list[str] = []
    for match in _HEX_PATTERN.findall(text or ""):
        upper = match.upper()
        if upper not in seen:
            seen.append(upper)
    return seen


def _clean_legacy_action(action: str) -> str:
    text = re.sub(
        r"reversed SFX lettering.*?clock hands\.",
        "",
        action or "",
        flags=re.IGNORECASE | re.DOTALL,
    )
    text = re.sub(
        r"Draw the SFX lettering.*?clock hands\.",
        "",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    text = text.replace(
        "Snap the panel border: it cracks.",
        "Crack the lower-right frame edge.",
    )
    return re.sub(r"\s+", " ", text).strip()


def _clean_legacy_style(style: str) -> str:
    """Drop the script-side lettering and prompt-assembly sections."""
    text = style or ""
    for marker in ("1.9 Lettering", "1.9 Lettering & Panel Language"):
        index = text.find(marker)
        if index != -1:
            return text[:index].strip()
    return text.strip()


def _legacy_backward_hour() -> dict:
    path = Path(__file__).with_name("data") / "backward_hour_legacy.json"
    return json.loads(path.read_text(encoding="utf-8"))


def build_backward_hour() -> ComicScriptOutput:
    """Canonical regression fixture derived from the existing live smoke spec.

    Story, panel action, and dialogue are preserved. Canonical IDs, an art
    bible, environment/prop references, composition, and continuity are added
    so the deterministic production package can be built without an LLM.
    """
    legacy = _legacy_backward_hour()
    raw_characters = {item["name"].upper(): item for item in legacy["characters"]}
    vaszary_tokens = raw_characters["VASZARY"]["visual_tokens"]
    woman_tokens = raw_characters["THE WOMAN"]["visual_tokens"]
    watch_tokens = raw_characters["THE WATCH (NON-CAST HERO PROP)"]["visual_tokens"]

    watch_marker = "WATCH_BACKWARDHOUR_v1 [LOCKED]:"
    watch_core = watch_tokens.split(watch_marker, 1)[-1]
    watch_state_text = ""
    if "Panel 3 state:" in watch_core:
        watch_core, watch_state_text = watch_core.split("Panel 3 state:", 1)
    watch_core = watch_core.strip().rstrip(".")

    art_bible = ArtBible(
        style_id="BACKWARDHOUR_v1",
        global_style=_clean_legacy_style(legacy["art_style_guide"]),
        visual_references=[
            "European bande dessinee",
            "Moebius clarity",
            "Sienkiewicz shadow mass",
            "1930s analogue clockwork retrofuturism",
        ],
        linework=(
            "Crisp variable-weight brush-nib ink; 3.0 mm silhouette, 1.2 mm internal "
            "contour, 0.4 mm interior detail, 0.25 mm hatching; no crosshatch on faces."
        ),
        palette=_BACKWARD_HOUR_PALETTE,
        lighting_rules=[
            "Exactly two sources: hard amber key #E8A33D frame-right and cool teal "
            "ambient #2E6F73 frame-left; their screen positions never swap.",
            "No fill light in the eyes.",
        ],
        shadow_rules=[
            "High contrast with a locked 15% shadow floor.",
            "The bottom third of the panel sinks to #1B3A40 and holds no detail.",
        ],
        atmosphere=(
            "Rain-lashed, dust-heavy analogue clock shop; oppressive verticality and "
            "a small amber island of warmth."
        ),
        camera_conventions=[
            "Low-angle wide shots make the clock wall loom like a jury.",
            "Use a slight Dutch tilt only when the scene is destabilized.",
        ],
        composition_conventions=[
            "One dominant visual idea per panel.",
            "At most three secondary details.",
        ],
        typography=(
            "Hand-lettered serif captions and dialogue; reversed glyphs for the "
            "backward SFX only in the lettering layer."
        ),
        negative_rules=[
            "glossy 3D render",
            "anime eyes",
            "photoreal skin pores",
            "pure black #000000",
            "pure white #FFFFFF",
            "neon signage",
            "holograms",
            "modern screens",
            "extra fingers",
        ],
        lettering_rules=[
            "Dialogue: black ink on white balloons, hand-lettered serif.",
            "Captions: rectangular parchment cartouches, top-left.",
            "SFX: reversed glyphs drawn in the lettering layer, never in artwork.",
        ],
    )

    vaszary = CharacterSheet(
        id="vaszary",
        name="VASZARY",
        visual_tokens=vaszary_tokens,
        anatomy=(
            "elderly Central European man, 74 years old, 168 cm standing but "
            "stooped to 160 cm, narrow hollow-chested build, thin wrists"
        ),
        palette=_hex_colors(vaszary_tokens),
        distinctive_features=[
            "brass jeweler's loupe screwed into the right eye socket",
            "silver-white swept-back hair",
            "ink-stained cuffs and right thumb",
            "constant 160 cm stoop",
        ],
        allowed_variations=[
            "expression can shift from patient waiting to white-knuckled fear",
            "sleeves remain rolled to mid-forearm",
        ],
        default_visual_style="digital gouache with crisp ink linework and paper tooth",
    )

    the_woman = CharacterSheet(
        id="the_woman",
        name="THE WOMAN",
        visual_tokens=woman_tokens,
        anatomy=(
            "human woman, appears 34, 172 cm, lean athletic build, squared "
            "shoulders, weight on her back foot"
        ),
        palette=_hex_colors(woman_tokens),
        distinctive_features=[
            "wet chin-length dark bob",
            "cybernetic left-ear helix implant with teal glow",
            "faint scar through the right eyebrow",
            "brass winding key at her throat",
        ],
        allowed_variations=[
            "wet-to-dry hair and clothing between exterior rain and interior panels",
        ],
        default_visual_style="digital gouache with crisp ink linework and wet specular",
    )

    watch = PropReference(
        id="watch_backwardhour",
        name="The Watch",
        visual_tokens=watch_core,
        states={
            "running": "second hand sweeping counterclockwise",
            "crushed": watch_state_text.strip() or "crushed in Vaszary's fist",
        },
        notes=(
            "The watch is the only running object in the story and is treated as a "
            "non-cast hero prop, not a character."
        ),
    )

    clock_shop = EnvironmentReference(
        id="clock_shop",
        name="Vaszary's Clock Shop",
        visual_tokens=(
            "cramped ground-floor clockmaker's shop, 4.2 m wide by 6 m deep, "
            "3.4 m ceiling, every vertical surface covered in clocks; peeling "
            "olive-grey plaster #4A423C, dark wet floorboards #2A2320, rain "
            "streaking the tall arched window"
        ),
        layout=(
            "Tall arched rain-lashed window frame-left; long scarred oak workbench "
            "frame-right; open doorway rear-left with a swinging shop bell; twelve "
            "tall-case clocks on the back wall; nine railway regulators above the "
            "window; one silent cuckoo clock above the door; one cracked clock with "
            "no hands immediately left of the bench."
        ),
        light_sources=[
            "hard amber gooseneck desk lamp on the bench, frame-right",
            "cool teal rain-light through the arched window, frame-left",
        ],
        key_objects=[
            "scarred oak workbench",
            "brass gooseneck desk lamp",
            "swinging shop bell",
            "nine hundred stopped wall clocks",
            "tall arched rain-lashed window",
        ],
        notes="Clock census and screen positions never rearrange between panels.",
    )

    story = StoryOverview(
        premise=(
            "A clockmaker discovers one pocket watch ticks backward whenever "
            "someone lies."
        ),
        narrative_direction=(
            "European bande dessinee neo-noir; analogue clockwork precision "
            "colliding with a near-future implant; rain-soaked, amber-and-teal."
        ),
        structure=(
            "Three-panel short: establish the clock shop and the backward watch, "
            "stage the interrogation across the bench, then end on the watch "
            "crushed in the liar's fist."
        ),
        beats=[
            StoryBeat(
                label="Establishment",
                description=(
                    "Vaszary's clock shop, nine hundred stopped clocks, and the one "
                    "pocket watch running backward."
                ),
                panel_number=1,
            ),
            StoryBeat(
                label="Interrogation",
                description=(
                    "The Woman leans into the amber light while Vaszary avoids her "
                    "gaze and stares at the watch."
                ),
                panel_number=2,
            ),
            StoryBeat(
                label="The lie",
                description=(
                    "Vaszary crushes the watch; his lie is the loudest thing in the "
                    "shop and time runs the wrong way."
                ),
                panel_number=3,
            ),
        ],
        character_relationships=[
            "Vaszary and the Woman share a hidden history that the dialogue only implies.",
            "The watch is the only running object and therefore the story's co-lead prop.",
        ],
        notes=(
            "Derived from outputs/live_smoke.json. Story, panel action, and dialogue "
            "are preserved; no dialogue was rewritten."
        ),
    )

    panel_data = [
        {
            "characters": ["vaszary"],
            "props": ["watch_backwardhour"],
            "dominant": (
                "Nine hundred stopped clocks loom over Vaszary and the only running watch"
            ),
            "focal": "the silver pocket watch in Vaszary's cupped palm",
            "secondary": [
                "brass jeweler's loupe",
                "swinging shop bell",
                "teal rain-light through the window",
            ],
            "emotion": "isolated ritual",
            "message": "Vaszary curates everyone else's time while his own waits.",
            "positions": {"vaszary": "stooped at the bench, frame-right"},
            "orientations": {"vaszary": "facing down toward his cupped palm"},
            "prop_states": {"watch_backwardhour": "running"},
            "lighting": "amber key frame-right, teal ambient frame-left",
            "transition": "opening establishing panel",
            "character_states": [
                CharacterPanelState(
                    character_id="vaszary",
                    expression="patient, tired",
                    pose="stooped over the bench",
                    gesture="cupping the watch in his palm",
                    position="at the bench, frame-right",
                    emotional_state="isolated ritual",
                )
            ],
        },
        {
            "characters": ["vaszary", "the_woman"],
            "props": ["watch_backwardhour"],
            "dominant": (
                "The Woman leans into amber light while Vaszary avoids her gaze"
            ),
            "focal": "the pocket watch on the bench between them",
            "secondary": [
                "wet oilskin coat",
                "cybernetic ear glow",
                "stopped clocks in soft focus",
            ],
            "emotion": "evasion",
            "message": "He already knows her face and is rehearsing not knowing it.",
            "positions": {
                "vaszary": "behind the bench, frame-right",
                "the_woman": "leaning in from frame-left",
            },
            "orientations": {
                "vaszary": "facing down toward the watch",
                "the_woman": "facing Vaszary across the bench",
            },
            "prop_states": {"watch_backwardhour": "running"},
            "lighting": (
                "amber key frame-right, teal ambient frame-left, implant glow as a "
                "third practical"
            ),
            "transition": "cut to a ground-level two-shot at the bench",
            "character_states": [
                CharacterPanelState(
                    character_id="vaszary",
                    expression="guarded, avoiding eye contact",
                    pose="three-quarter profile",
                    gesture="hands still on the bench",
                    position="frame-right",
                    emotional_state="evasion",
                ),
                CharacterPanelState(
                    character_id="the_woman",
                    expression="wet, watchful",
                    pose="leaning forward",
                    gesture="both hands open",
                    position="frame-left",
                    emotional_state="controlled challenge",
                ),
            ],
        },
        {
            "characters": ["vaszary"],
            "props": ["watch_backwardhour"],
            "dominant": (
                "The watch crushed in Vaszary's fist as time runs backward"
            ),
            "focal": "the fogged watch crystal and white knuckles",
            "secondary": [
                "teal implant reflection",
                "amber lamplight",
                "out-of-focus clock faces",
            ],
            "emotion": "horror",
            "message": "The horror is not her lie; it is his.",
            "positions": {"vaszary": "at the bench, frame-center"},
            "orientations": {"vaszary": "looking down at the watch in his fist"},
            "prop_states": {"watch_backwardhour": "crushed"},
            "lighting": (
                "amber grazing key frame-right, teal edge frame-left; frame edge "
                "cracks with three fracture lines"
            ),
            "transition": (
                "match cut from the watch on the bench to the watch crushed in "
                "Vaszary's fist"
            ),
            "character_states": [
                CharacterPanelState(
                    character_id="vaszary",
                    expression="white-knuckled horror",
                    pose="fist clenched",
                    gesture="crushing the watch",
                    position="frame-center",
                    emotional_state="self-indictment",
                )
            ],
        },
    ]

    panels: list[ComicPanel] = []
    for index, raw in enumerate(legacy["panels"]):
        data = panel_data[index]
        action = _clean_legacy_action(raw["visual_action"])
        panels.append(
            ComicPanel(
                panel_number=raw["panel_number"],
                panel_layout=raw["panel_layout"],
                camera_shot_and_angle=raw["camera_shot_and_angle"],
                lighting_and_mood=(
                    raw["lighting_and_mood"]
                    .replace("panel border cracks", "frame edge cracks")
                    .replace("Panel border", "Frame edge")
                ),
                visual_action=action,
                dialogue_and_sfx=list(raw["dialogue_and_sfx"]),
                lettering=split_lettering(raw["dialogue_and_sfx"]),
                image_generation_prompt=raw["image_generation_prompt"],
                character_ids=data["characters"],
                environment_id="clock_shop",
                prop_ids=data["props"],
                composition=PanelComposition(
                    dominant_visual_idea=data["dominant"],
                    focal_point=data["focal"],
                    secondary_details=data["secondary"],
                    emotion=data["emotion"],
                    visual_message=data["message"],
                ),
                continuity=SceneContinuityState(
                    environment_id="clock_shop",
                    character_positions=data["positions"],
                    character_orientations=data["orientations"],
                    prop_states=data["prop_states"],
                    lighting_state=data["lighting"],
                    weather="rain beyond the window",
                    transition_from_previous=data["transition"],
                ),
                character_states=data["character_states"],
            )
        )

    return ComicScriptOutput(
        title=legacy["title"],
        art_style_guide=legacy["art_style_guide"],
        story=story,
        art_bible=art_bible,
        characters=[vaszary, the_woman],
        environments=[clock_shop],
        props=[watch],
        panels=panels,
    )


FIXTURES: Dict[str, Callable[[], ComicScriptOutput]] = {
    "dark": build_dark_that_listens,
    "the_dark_that_listens": build_dark_that_listens,
    "backward_hour": build_backward_hour,
    "the_backward_hour": build_backward_hour,
}


def load_fixture(name: str) -> ComicScriptOutput:
    builder = FIXTURES.get(name.strip().lower())
    if builder is None:
        raise KeyError(
            f"Unknown fixture '{name}'. Available: {', '.join(sorted(FIXTURES))}"
        )
    return builder()
