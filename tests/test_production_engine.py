"""Tests for reusable references, production packages, and QA regressions."""

from __future__ import annotations

import json
from pathlib import Path

from comic_crew.fixtures import build_backward_hour, build_dark_that_listens
from comic_crew.main import main
from comic_crew.package import export_production_package
from comic_crew.pipeline import finalize_script
from comic_crew.qa import audit_script
from comic_crew.references import build_reference_bundle, filter_manifest
from comic_crew.schemas import QAReport


def _categories(report: QAReport) -> set[str]:
    return {finding.category for finding in report.findings}


def _findings(report: QAReport, category: str):
    return [finding for finding in report.findings if finding.category == category]


def test_backward_hour_fixture_preserves_story_and_cleans_lettering():
    legacy_path = (
        Path(__file__).parents[1]
        / "src"
        / "comic_crew"
        / "data"
        / "backward_hour_legacy.json"
    )
    legacy = json.loads(legacy_path.read_text(encoding="utf-8"))
    script = build_backward_hour()

    assert script.title == legacy["title"]
    assert [panel.dialogue_and_sfx for panel in script.panels] == [
        panel["dialogue_and_sfx"] for panel in legacy["panels"]
    ]
    assert [panel.panel_number for panel in script.panels] == [1, 2, 3]
    assert script.story is not None
    assert len(script.story.beats) == 3
    assert {c.id for c in script.characters} == {"vaszary", "the_woman"}
    assert [env.id for env in script.environments] == ["clock_shop"]
    assert [prop.id for prop in script.props] == ["watch_backwardhour"]
    assert script.art_bible is not None
    assert script.art_bible.visual_references
    assert script.art_bible.shadow_rules

    for panel in script.panels:
        action = panel.visual_action.lower()
        assert "sfx" not in action
        assert "lettering" not in action
        assert panel.lettering.combined()

    assert "reversed SFX" not in script.panels[1].visual_action


def test_reference_bundle_covers_characters_environments_and_props():
    script = build_backward_hour()
    bundle = build_reference_bundle(script)

    asset_ids = {asset.asset_id for asset in bundle.manifest.assets}
    assert "char_vaszary_full_body" in asset_ids
    assert "char_vaszary_face" in asset_ids
    assert "char_the_woman_full_body" in asset_ids
    assert "char_the_woman_face" in asset_ids
    assert "env_clock_shop" in asset_ids
    assert "prop_watch_backwardhour" in asset_ids
    assert len(asset_ids) == 6

    panel_two = bundle.manifest.panel_requirements[2]
    assert "char_vaszary_full_body" in panel_two
    assert "char_the_woman_face" in panel_two
    assert "env_clock_shop" in panel_two
    assert "prop_watch_backwardhour" in panel_two

    chars_only = filter_manifest(
        bundle.manifest, {"character_full_body", "character_face"}
    )
    assert {asset.asset_type for asset in chars_only.assets} == {
        "character_full_body",
        "character_face",
    }
    assert all(
        asset.asset_id.startswith("char_")
        for asset in chars_only.assets
    )


def test_finalized_panel_prompt_lists_exact_reference_files():
    final = finalize_script(build_backward_hour())
    panel = final.panels[1]

    assert "REFERENCE IMAGES TO PROVIDE" in panel.image_generation_prompt
    assert "scene state for vaszary" in panel.image_generation_prompt
    assert "scene state for the_woman" in panel.image_generation_prompt
    assert "controlled challenge" in panel.image_generation_prompt
    assert "characters/vaszary_full_body_prompt.md" in panel.image_generation_prompt
    assert (
        "characters/the_woman_face_expression_prompt.md"
        in panel.image_generation_prompt
    )
    assert "environments/clock_shop_reference_prompt.md" in panel.reference_images
    assert "props/watch_backwardhour_reference_prompt.md" in panel.reference_images
    assert final.reference_manifest is not None
    assert final.reference_manifest.for_panel(2)


def test_reference_package_qc_detects_missing_manifest_section_and_files():
    script = finalize_script(build_backward_hour())
    script.panels[0].image_generation_prompt = "A clean visual prompt."
    script.panels[0].reference_images = []

    report = audit_script(script)
    assert "missing_reference_section" in _categories(report)
    assert "missing_panel_reference_instructions" in _categories(report)


def test_palette_drift_is_a_human_approval_suggestion():
    script = build_backward_hour()
    script.characters[0].palette.append("#FF00FF")

    report = audit_script(script)
    findings = [
        finding
        for finding in _findings(report, "palette_drift")
        if "#FF00FF" in finding.description
    ]
    assert len(findings) == 1
    assert findings[0].severity == "suggestion"
    assert findings[0].human_approval_required is True


def test_lighting_source_conflict_detects_third_practical():
    report = audit_script(build_backward_hour())
    findings = _findings(report, "lighting_source_conflict")
    assert len(findings) == 1
    assert findings[0].severity == "major"
    assert findings[0].human_approval_required is True


def test_prop_state_change_without_transition_is_detected():
    script = build_backward_hour()
    script.panels[2].continuity.transition_from_previous = ""

    report = audit_script(script)
    assert "missing_transition" in _categories(report)
    assert "unexplained_prop_state_change" in _categories(report)
    assert "unexplained_character_state_change" in _categories(report)


def test_package_full_layout_has_story_references_panels_and_quality(tmp_path):
    final = finalize_script(build_backward_hour())
    root = export_production_package(final, tmp_path / "package", workflow="full")

    expected = [
        "story.md",
        "art_bible.md",
        "reference_manifest.md",
        "characters/character_manifest.md",
        "characters/vaszary_profile.md",
        "characters/vaszary_full_body_prompt.md",
        "characters/vaszary_face_expression_prompt.md",
        "characters/the_woman_profile.md",
        "environments/clock_shop_reference_prompt.md",
        "props/watch_backwardhour_reference_prompt.md",
        "panels/panel_01_script.md",
        "panels/panel_01_prompt.md",
        "panels/panel_03_script.md",
        "quality/continuity_report.md",
        "quality/visual_storytelling_report.md",
        "quality/prompt_qa_report.md",
    ]
    for relative in expected:
        assert (root / relative).exists(), relative

    assert "REFERENCE IMAGES TO PROVIDE" in (
        root / "panels" / "panel_02_prompt.md"
    ).read_text(encoding="utf-8")
    assert "THE BACKWARD HOUR" in (root / "story.md").read_text(encoding="utf-8")


def test_package_workflow_scopes_only_selected_artifacts(tmp_path):
    final = finalize_script(build_backward_hour())

    characters = export_production_package(
        final, tmp_path / "characters_pkg", workflow="characters"
    )
    assert (characters / "characters" / "vaszary_profile.md").exists()
    assert not (characters / "story.md").exists()
    assert not (characters / "panels").exists()
    assert not (characters / "quality").exists()

    references = export_production_package(
        final, tmp_path / "references_pkg", workflow="references"
    )
    assert (references / "reference_manifest.md").exists()
    assert (references / "environments" / "clock_shop_reference_prompt.md").exists()
    assert not (references / "characters").exists()
    assert not (references / "panels").exists()

    panels = export_production_package(final, tmp_path / "panels_pkg", workflow="panels")
    assert (panels / "story.md").exists()
    assert (panels / "panels" / "panel_01_script.md").exists()
    assert not (panels / "characters").exists()
    assert not (panels / "quality").exists()

    qa = export_production_package(final, tmp_path / "qa_pkg", workflow="qa")
    assert (qa / "quality" / "prompt_qa_report.md").exists()
    assert not (qa / "story.md").exists()
    assert not (qa / "panels").exists()


def test_cli_spec_mode_uses_no_model_and_writes_selected_workflow(tmp_path):
    spec_path = tmp_path / "backward_hour_spec.json"
    spec_path.write_text(
        build_backward_hour().model_dump_json(indent=2),
        encoding="utf-8",
    )
    output = tmp_path / "from_spec"

    assert (
        main(
            [
                "--spec",
                str(spec_path),
                "--workflow",
                "qa",
                "--output",
                str(output),
            ]
        )
        == 0
    )
    assert output.with_suffix(".json").exists()
    assert output.with_suffix(".md").exists()
    assert (output / "quality" / "continuity_report.md").exists()
    assert not (output / "characters").exists()

    payload = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
    assert payload["title"] == "THE BACKWARD HOUR"
    assert payload["reference_manifest"]["assets"]


def test_cli_backward_hour_fixture_writes_full_package(tmp_path):
    output = tmp_path / "backward_hour"
    assert (
        main(
            [
                "--fixture",
                "backward_hour",
                "--output",
                str(output),
            ]
        )
        == 0
    )
    assert (output / "story.md").exists()
    assert (output / "characters" / "character_manifest.md").exists()
    assert (output / "quality" / "prompt_qa_report.md").exists()


def test_dark_fixture_still_builds_legacy_flat_exports(tmp_path):
    output = tmp_path / "dark"
    assert main(["--fixture", "dark", "--no-package", "--output", str(output)]) == 0
    assert output.with_suffix(".json").exists()
    assert output.with_suffix(".md").exists()
    assert not output.exists()

    final = finalize_script(build_dark_that_listens())
    assert final.qa_report is not None
    assert "suggestion" in final.qa_report.page_level_summary
