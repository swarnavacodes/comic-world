"""Command line entrypoint for the comic production crew."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence

from . import character as character_module
from . import config, crew as crew_module
from .fixtures import FIXTURES, load_fixture
from .package import export_production_package
from .pipeline import finalize_script
from .prompts import PROVIDERS
from .schemas import CharacterSheet, ComicPanel, ComicScriptOutput


def _positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not an integer") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("panel count must be at least 1")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="comic-crew",
        description=(
            "Turn a story premise into a production-ready comic script using a "
            "CrewAI crew on OpenRouter free models."
        ),
    )
    parser.add_argument(
        "--premise",
        help=(
            "Story premise for the comic (required unless --dry-run, --fixture, "
            "--spec, or --character is used)."
        ),
    )
    parser.add_argument(
        "--panels",
        type=_positive_int,
        default=config.DEFAULT_PANEL_COUNT,
        help=f"Number of comic panels to produce (default: {config.DEFAULT_PANEL_COUNT}).",
    )
    parser.add_argument(
        "--style",
        default=config.DEFAULT_ART_STYLE,
        help="Global art style for the issue.",
    )
    parser.add_argument(
        "--output",
        default="outputs/comic_script",
        help=(
            "Output path prefix; writes <prefix>.json and <prefix>.md "
            "(default: outputs/comic_script)."
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help=(
            "Validate the CLI, schemas, canonical prompt assembly, QA, and "
            "exporters with sample data without calling any model."
        ),
    )
    parser.add_argument(
        "--character",
        "--character-only",
        dest="character",
        help=(
            "Generate a standalone character bible from a high-level description. "
            "No comic script or panels are produced."
        ),
    )
    parser.add_argument(
        "--character-name",
        "--name",
        dest="character_name",
        default="",
        help="Optional name for --character mode.",
    )
    parser.add_argument(
        "--fixture",
        choices=sorted(FIXTURES),
        help=(
            "Run a built-in regression fixture through the deterministic canonical "
            "pipeline without calling any model."
        ),
    )
    parser.add_argument(
        "--provider",
        choices=sorted(PROVIDERS),
        default=config.DEFAULT_PROMPT_PROVIDER,
        help="Image-generation provider format for assembled prompts.",
    )
    parser.add_argument(
        "--lettering-in-image",
        action="store_true",
        help=(
            "Allow lettering instructions in image prompts for workflows that "
            "explicitly support baked-in lettering."
        ),
    )
    parser.add_argument(
        "--spec",
        help=(
            "Path to an existing ComicScriptOutput JSON file. When supplied, no "
            "model is called; references, prompts, QA, and the package are built "
            "deterministically from the specification."
        ),
    )
    parser.add_argument(
        "--workflow",
        choices=("full", "characters", "references", "panels", "qa"),
        default="full",
        help=(
            "Production package scope (default: full). The flat .json/.md exports "
            "are always written."
        ),
    )
    parser.add_argument(
        "--no-package",
        action="store_true",
        help="Skip the production-package directory and write only the flat .json/.md files.",
    )
    return parser


def _sample_script(panel_count: int = 5) -> ComicScriptOutput:
    characters = [
        CharacterSheet(
            name="Elias Voss",
            visual_tokens=(
                "62-year-old clockmaker, wiry build, silver swept-back hair, "
                "deep crow's feet, round brass spectacles, charcoal wool waistcoat "
                "over rolled shirtsleeves, leather apron, ink-stained fingers, "
                "signature brass loupe on a chain, palette of charcoal, brass, "
                "and warm amber."
            ),
        ),
        CharacterSheet(
            name="Mara Quill",
            visual_tokens=(
                "29-year-old investigative reporter, athletic build, sharp black "
                "bob with teal streak, freckles, oxblood trench coat over a cream "
                "blouse, press badge on a lanyard, notepad and chewed pencil, "
                "palette of oxblood, cream, and teal."
            ),
        ),
    ]

    beats = [
        (
            "Wide 16:9 establishing banner",
            "Bird's-eye wide, 24mm",
            "Cold teal dawn, low key light from the left, heavy shadow density",
            "Elias unlocks his cluttered clock shop while a wall of clocks reads "
            "different times. Mara watches from across the cobbled street.",
            ["CAPTION: Voss Horology. Open at odd hours.", "SFX: tick... tock..."],
            "Neo-noir graphic novel, inked linework with moody atmospheric "
            "cel-shading. Bird's-eye wide of a cramped clockmaker's shop at teal "
            "dawn, walls of mismatched clocks, a wiry silver-haired clockmaker in "
            "a leather apron unlocking the door, a reporter in an oxblood trench "
            "coat watching from across the street, cold rim light, heavy shadows.",
        ),
        (
            "Tall vertical 2:3",
            "Low-angle medium close-up, 35mm",
            "Warm amber key light from the pocket watch, deep black falloff",
            "Elias lifts a brass pocket watch from its velvet box. The second hand "
            "sweeps backward. His eyes widen behind round spectacles.",
            ["ELIAS: That's not possible.", "SFX: tik... tik... tik..."],
            "Neo-noir graphic novel, inked linework, moody cel-shading. Low-angle "
            "medium close-up of a 62-year-old clockmaker with silver swept-back "
            "hair, round brass spectacles, charcoal waistcoat and leather apron, "
            "holding a glowing brass pocket watch whose hands spin backward, warm "
            "amber key light from the watch, deep black shadows.",
        ),
        (
            "Wide 16:9",
            "Over-the-shoulder medium shot, 50mm",
            "Split lighting, teal window light against amber desk lamp",
            "Mara leans over the counter, flipping her notepad open. Elias shields "
            "the watch with both hands. Their reflections fracture across a dozen "
            "glass clock faces.",
            [
                "MARA: A watch that runs backward?",
                "ELIAS: Only when someone in this room lies.",
            ],
            "Neo-noir graphic novel, inked linework, moody cel-shading. "
            "Over-the-shoulder medium shot of a freckled reporter with a black bob "
            "and teal streak in an oxblood trench coat leaning over a wooden "
            "counter, facing a silver-haired clockmaker in a leather apron who "
            "shields a brass pocket watch, teal window light against an amber desk "
            "lamp, fractured reflections in glass clock faces.",
        ),
        (
            "Tall vertical 2:3",
            "Dutch tilt close-up, 28mm",
            "Hard red practical light, crushed shadows, high contrast",
            "The watch crown snaps forward in Elias's grip. Mara's pencil freezes "
            "mid-sentence. The room tilts as a lie lands between them.",
            ["SFX: CLICK.", "CAPTION: The truth has a direction."],
            "Neo-noir graphic novel, inked linework, moody cel-shading. Dutch tilt "
            "close-up of a brass pocket watch snapping forward in an ink-stained "
            "hand, a reporter's pencil frozen above a notepad in the blurred "
            "foreground, hard red practical light, crushed black shadows, high "
            "contrast, sense of vertigo.",
        ),
        (
            "Wide 21:9 cinematic banner",
            "Low-angle wide, 24mm",
            "Cold teal backlight, amber spill from the shop, long shadows",
            "Elias steps into the street holding the watch aloft. Every clock in "
            "the shop behind him stops at once. Mara watches him from the doorway, "
            "notebook closed.",
            [
                "ELIAS: Then let's find out who's been lying.",
                "CAPTION: Next: The Hour of Liars.",
            ],
            "Neo-noir graphic novel, inked linework, moody cel-shading. Low-angle "
            "wide cinematic banner of a silver-haired clockmaker in a leather apron "
            "stepping into a cobbled street holding a brass pocket watch aloft, "
            "every clock in the shop behind him frozen, a reporter in an oxblood "
            "trench coat watching from the doorway, cold teal backlight with amber "
            "spill, long dramatic shadows.",
        ),
    ]

    panels: list[ComicPanel] = []
    for index, beat in enumerate(beats[:panel_count], start=1):
        layout, camera, lighting, action, dialogue, prompt = beat
        detected_ids = [
            character.id
            for character in characters
            if character.name.lower() in action.lower()
        ]
        panels.append(
            ComicPanel(
                panel_number=index,
                panel_layout=layout,
                camera_shot_and_angle=camera,
                lighting_and_mood=lighting,
                visual_action=action,
                dialogue_and_sfx=list(dialogue),
                image_generation_prompt=prompt,
                character_ids=detected_ids,
            )
        )

    return ComicScriptOutput(
        title="The Clockmaker's Lie",
        art_style_guide=(
            "Neo-noir graphic novel with crisp inked linework and moody atmospheric "
            "cel-shading. Warm amber practical lights collide with cold teal "
            "environmental light, deep shadow density, European bande dessinée "
            "composition, subtle paper grain."
        ),
        characters=characters,
        panels=panels,
    )


def _load_spec(path: str) -> ComicScriptOutput:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return ComicScriptOutput.model_validate(payload)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.character is not None:
        if not args.character.strip():
            parser.error("--character must not be empty")
        if args.fixture or args.spec:
            parser.error("--character cannot be combined with --fixture or --spec")
        if args.premise and args.premise.strip():
            parser.error("--character cannot be combined with --premise")
    elif (
        not args.dry_run
        and not args.fixture
        and not args.spec
        and not (args.premise and args.premise.strip())
    ):
        parser.error(
            "--premise is required unless --dry-run, --fixture, --spec, or "
            "--character is set"
        )

    lettering = True if args.lettering_in_image else None

    try:
        if args.character is not None:
            if args.dry_run:
                concept = character_module.build_character_scaffold(
                    args.character,
                    name=args.character_name,
                    art_style=args.style,
                )
                print(
                    "Character dry run: using a deterministic scaffold "
                    "(no model calls)."
                )
            else:
                concept = character_module.generate_character_concept(
                    args.character,
                    name=args.character_name,
                    art_style=args.style,
                )
            json_path, md_path = character_module.export_character_outputs(
                concept, args.output
            )
            print(f"Character: {concept.name} ({concept.id})")
            print(f"JSON: {Path(json_path).resolve()}")
            print(f"Markdown: {Path(md_path).resolve()}")
            return 0

        if args.spec:
            draft = _load_spec(args.spec)
            print(
                f"Spec: {draft.title} ({args.spec}; deterministic pipeline, "
                "no model calls)."
            )
            script = finalize_script(
                draft,
                provider=args.provider,
                include_lettering=lettering,
                expected_panels=len(draft.panels),
            )
        elif args.fixture:
            draft = load_fixture(args.fixture)
            print(
                f"Fixture: {draft.title} (deterministic pipeline, no model calls)."
            )
            script = finalize_script(
                draft,
                provider=args.provider,
                include_lettering=lettering,
                expected_panels=len(draft.panels),
            )
        elif args.dry_run:
            draft = _sample_script(args.panels)
            print("Dry run: using sample script data (no model calls).")
            script = finalize_script(
                draft,
                provider=args.provider,
                include_lettering=lettering,
                expected_panels=args.panels,
            )
        else:
            script = crew_module.run(
                args.premise,
                panel_count=args.panels,
                art_style=args.style,
                provider=args.provider,
                include_lettering=lettering,
            )

        json_path, md_path = crew_module.export_outputs(script, args.output)
        package_path = None
        if not args.no_package:
            package_path = export_production_package(
                script,
                args.output,
                workflow=args.workflow,
            )
    except config.ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    except config.UpstreamModelError as exc:
        print(f"Upstream model error: {exc}", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001 - final friendly boundary
        print(f"Comic production failed: {exc}", file=sys.stderr)
        return 1

    print(f"Title: {script.title}")
    print(f"Panels: {len(script.panels)} | Characters: {len(script.characters)}")
    if script.qa_report is not None:
        print(f"QA: {script.qa_report.page_level_summary}")
    print(f"JSON: {Path(json_path).resolve()}")
    print(f"Markdown: {Path(md_path).resolve()}")
    if package_path is not None:
        print(f"Package: {Path(package_path).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
