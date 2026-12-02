"""Tests for the canonical continuity, prompt, QA, and lettering pipeline."""

from __future__ import annotations

import json

from comic_crew import crew as crew_module
from comic_crew.fixtures import build_dark_that_listens
from comic_crew.main import main
from comic_crew.page import build_page_assembly
from comic_crew.pipeline import finalize_script
from comic_crew.prompts import (
    assemble_all_prompts,
    assemble_panel_prompt,
    contains_lettering_terms,
    get_provider,
    strip_lettering_terms,
)
from comic_crew.qa import audit_and_fix, audit_script, merge_qa_reports
from comic_crew.schemas import (
    CharacterSheet,
    ComicPanel,
    ComicScriptOutput,
    QAFinding,
    QAReport,
)


def _categories(report: QAReport) -> set[str]:
    return {finding.category for finding in report.findings}


def _findings(report: QAReport, category: str, panel: int | None = None):
    return [
        finding
        for finding in report.findings
        if finding.category == category
        and (panel is None or finding.panel_number == panel)
    ]


def test_character_ids_are_stable_and_derived():
    derived = CharacterSheet(name="Mara Quill", visual_tokens="silver hair")
    explicit = CharacterSheet(id="custom_id", name="Mara Quill", visual_tokens="x")
    assert derived.id == "mara_quill"
    assert explicit.id == "custom_id"


def test_fixture_references_resolve():
    script = build_dark_that_listens()
    characters = script.character_map()
    environments = script.environment_map()
    props = script.prop_map()

    assert {"devika", "the_one", "the_tiger"} <= set(characters)
    assert "devika_room" in environments
    assert {"oil_lamp", "manuscript"} <= set(props)

    for panel in script.panels:
        assert set(panel.character_ids) <= set(characters)
        assert set(panel.prop_ids) <= set(props)
        if panel.environment_id:
            assert panel.environment_id in environments


def test_raw_fixture_reports_known_regressions():
    report = audit_script(build_dark_that_listens())
    categories = _categories(report)

    assert "prompt_lettering" in categories
    assert "prompt_duplication" in categories
    assert "prompt_missing_character" in categories
    assert "competing_visual_elements" in categories
    assert "missing_transition" in categories
    assert "unused_character" in categories
    assert "offpanel_character_mention" in categories
    assert "contradictory_lighting" in categories
    assert "unexplained_prop_state_change" in categories

    the_one = _findings(report, "unused_character")
    assert len(the_one) == 1
    assert the_one[0].severity == "info"
    assert "The One" in the_one[0].description

    overloaded = _findings(report, "competing_visual_elements", panel=5)
    assert len(overloaded) == 1
    assert overloaded[0].human_approval_required is True


def test_ambiguous_tiger_anatomy_is_detected_and_resolved_variant_is_clean():
    script = build_dark_that_listens()
    tiger = next(c for c in script.characters if c.id == "the_tiger")
    assert "quadrupedal" in tiger.anatomy
    clean = audit_script(script)
    assert not _findings(clean, "ambiguous_anatomy")

    tiger.anatomy = ""
    ambiguous = audit_script(script)
    findings = _findings(ambiguous, "ambiguous_anatomy")
    assert len(findings) == 1
    assert findings[0].severity == "critical"


def test_missing_character_reference_detected_and_auto_fixed():
    script = build_dark_that_listens()
    script.panels[0].character_ids = []

    raw = audit_script(script)
    assert _findings(raw, "missing_character_reference", panel=1)

    fixed_script, fixed_report = audit_and_fix(script, auto_fix=True)
    assert "devika" in fixed_script.panels[0].character_ids
    finding = _findings(fixed_report, "missing_character_reference", panel=1)[0]
    assert finding.auto_fixed is True


def test_environment_autofill_and_missing_transition():
    script = build_dark_that_listens()
    assert script.panels[1].environment_id == ""

    raw = audit_script(script)
    assert _findings(raw, "missing_environment", panel=2)
    assert _findings(raw, "missing_transition", panel=3)

    fixed_script, fixed_report = audit_and_fix(script, auto_fix=True)
    assert fixed_script.panels[1].environment_id == "devika_room"
    assert _findings(fixed_report, "missing_environment", panel=2)[0].auto_fixed is True
    assert _findings(fixed_report, "missing_transition", panel=3)


def test_prompt_assembly_removes_lettering_and_duplication():
    final = finalize_script(build_dark_that_listens())
    style = final.art_bible.global_style

    for panel in final.panels:
        prompt = panel.image_generation_prompt
        assert not contains_lettering_terms(prompt)
        assert prompt.count(style) <= 1
        assert "SPEECH BUBBLE:" not in prompt.upper()
        assert "CAPTION:" not in prompt.upper()
        assert "#0B0E14" in prompt
        assert "Devika's Room" in prompt or "devika_room" in prompt

    assert len({p.image_generation_prompt for p in final.panels}) == len(final.panels)


def test_prompt_includes_locked_character_and_tiger_anatomy():
    final = finalize_script(build_dark_that_listens())
    panel1 = final.panels[0].image_generation_prompt
    panel4 = final.panels[3].image_generation_prompt

    assert "32-year-old Indian woman" in panel1
    assert "quadrupedal Bengal tiger" in panel4
    assert "notched right ear" in panel4
    assert "facing facing" not in panel1
    assert "at seated" not in panel1


def test_provider_specific_prompt_generation_and_lettering_opt_in():
    script = build_dark_that_listens()
    generic = assemble_all_prompts(script, provider="generic")
    flow = assemble_all_prompts(script, provider="google_flow")

    assert generic.panels[0].provider == "generic"
    assert flow.panels[0].provider == "google_flow"
    assert get_provider("google_flow").supports_reference_images is True
    assert get_provider("sdxl").name == "sdxl"
    assert generic.panels[0].image_generation_prompt == flow.panels[
        0
    ].image_generation_prompt

    lettered = assemble_all_prompts(
        script, provider="generic", include_lettering=True
    )
    assert contains_lettering_terms(lettered.panels[0].image_generation_prompt)
    assert "lettering overlay" in lettered.panels[0].image_generation_prompt.lower()


def test_lettering_opt_in_keeps_lettering_and_skips_critical_finding():
    final = finalize_script(
        build_dark_that_listens(), include_lettering=True
    )
    assert contains_lettering_terms(final.panels[0].image_generation_prompt)
    assert not _findings(final.qa_report, "prompt_lettering")


def test_environment_mismatch_between_panel_and_continuity():
    script = build_dark_that_listens()
    script.panels[0].continuity.environment_id = "another_room"
    report = audit_script(script)
    finding = _findings(report, "environment_mismatch", panel=1)
    assert len(finding) == 1
    assert finding[0].severity == "major"


def test_strip_lettering_preserves_negative_constraints():
    text = (
        "wide shot of Devika; SPEECH BUBBLE: hello; CAPTION: night; "
        "no captions, no lettering, no watermarks"
    )
    stripped = strip_lettering_terms(text)
    assert "SPEECH BUBBLE:" not in stripped.upper()
    assert "CAPTION:" not in stripped.upper()
    assert "no captions" in stripped.lower()


def test_page_assembly_separates_lettering():
    final = finalize_script(build_dark_that_listens())
    page = build_page_assembly(final)

    assert page.panel_order == [1, 2, 3, 4, 5]
    assert page.provider_lettering_supported is False
    assert len(page.lettering_instructions) >= 5
    for number in range(1, 6):
        assert any(
            instruction.startswith(f"Panel {number}") or f"Panel {number}" in instruction
            for instruction in page.lettering_instructions
        )


def test_page_assembly_groups_numbered_pages():
    final = finalize_script(build_dark_that_listens())
    for index, panel in enumerate(final.panels):
        panel.page_number = (index // 3) + 1
        panel.panel_on_page = (index % 3) + 1

    page = build_page_assembly(final)
    assert page.page_count == 2
    assert page.pages == {1: [1, 2, 3], 2: [4, 5]}
    assert any("Page 1, panel 1" in item for item in page.lettering_instructions)
    assert any("Page 2, panel 2" in item for item in page.lettering_instructions)


def test_finalize_attaches_qa_and_marks_mechanical_fixes():
    final = finalize_script(build_dark_that_listens())
    report = final.qa_report
    assert report is not None
    assert report.passed is True
    assert report.page_level_summary

    for finding in report.findings:
        assert finding.issue_id.startswith("QA-")
        assert finding.severity in {
            "critical",
            "major",
            "minor",
            "info",
            "suggestion",
        }
        assert finding.description

    lettering = _findings(report, "prompt_lettering")
    assert lettering and all(finding.auto_fixed for finding in lettering)
    assert _findings(report, "contradictory_lighting")[0].auto_fixed is True
    assert _findings(report, "unused_character")[0].severity == "info"


def test_merge_qa_prefers_auto_fixed_finding():
    original = QAFinding(
        issue_id="QA-001",
        category="missing_environment",
        severity="minor",
        panel_number=2,
        description="Panel 2 does not reference the only defined environment.",
    )
    repaired = original.model_copy(update={"issue_id": "QA-002", "auto_fixed": True})
    merged = merge_qa_reports(
        QAReport(findings=[original]), QAReport(findings=[repaired])
    )
    assert len(merged.findings) == 1
    assert merged.findings[0].auto_fixed is True


def test_backward_compatible_minimal_script():
    script = ComicScriptOutput(
        title="Minimal",
        art_style_guide="Ink noir, high contrast",
        characters=[CharacterSheet(name="Hero", visual_tokens="tall, red coat")],
        panels=[
            ComicPanel(
                panel_number=1,
                panel_layout="Wide 16:9",
                camera_shot_and_angle="Medium shot, eye level, 35mm",
                lighting_and_mood="Hard side light",
                visual_action="Hero stands in the rain.",
                dialogue_and_sfx=["CAPTION: Night.", "SFX: rain", "HERO: Go."],
                image_generation_prompt="draft prompt",
                character_ids=["hero"],
            )
        ],
    )
    panel = script.panels[0]
    assert panel.lettering.captions == ["CAPTION: Night."]
    assert panel.lettering.sound_effects == ["SFX: rain"]
    assert panel.lettering.dialogue == ["HERO: Go."]

    final = finalize_script(script)
    assert final.panels[0].image_generation_prompt
    assert not contains_lettering_terms(final.panels[0].image_generation_prompt)
    assert final.qa_report is not None


def test_markdown_includes_new_production_sections():
    final = finalize_script(build_dark_that_listens())
    markdown = crew_module.render_markdown(final)

    assert final.title in markdown
    assert "## Art Bible" in markdown
    assert "## Character Reference Cards" in markdown
    assert "## Environments" in markdown
    assert "## Props" in markdown
    assert "## Scene Continuity" in markdown
    assert "## Panel-by-Panel Production Script" in markdown
    assert "## Lettering & Page Assembly" in markdown
    assert "## Quality Assurance" in markdown


def test_cli_fixture_mode(tmp_path):
    output = tmp_path / "dark"
    assert main(["--fixture", "dark", "--output", str(output)]) == 0
    assert (tmp_path / "dark.json").exists()
    assert (tmp_path / "dark.md").exists()

    payload = json.loads((tmp_path / "dark.json").read_text(encoding="utf-8"))
    assert payload["title"] == "The Dark That Listens"
    assert payload["qa_report"]["findings"]
    assert payload["page_assembly"]["panel_order"] == [1, 2, 3, 4, 5]
    assert payload["art_bible"]["style_id"] == "DARKLISTEN_v1"


def test_assemble_single_panel_prompt_is_pure():
    script = build_dark_that_listens()
    before = script.panels[0].image_generation_prompt
    positive, negative = assemble_panel_prompt(script, script.panels[0])
    assert positive and negative
    assert script.panels[0].image_generation_prompt == before
