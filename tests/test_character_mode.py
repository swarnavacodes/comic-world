"""Tests for standalone character-bible generation."""

from __future__ import annotations

import json

import pytest

from comic_crew import character as character_module
from comic_crew.main import main
from comic_crew.schemas import CharacterConcept, CharacterNature


def test_character_dry_run_writes_both_artifacts(tmp_path):
    output = tmp_path / "vaszary"
    assert (
        main(
            [
                "--character-only",
                "A 70-year-old clockmaker who lies to protect his daughter.",
                "--name",
                "Vaszary",
                "--dry-run",
                "--output",
                str(output),
            ]
        )
        == 0
    )

    assert output.with_suffix(".json").exists()
    assert output.with_suffix(".md").exists()
    assert not output.exists()

    payload = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
    assert payload["name"] == "Vaszary"
    assert payload["id"] == "vaszary"
    assert payload["brief"].startswith("A 70-year-old")
    assert payload["nature"]["hooks"]
    assert payload["visual_tokens"]
    assert payload["default_visual_style"]

    markdown = output.with_suffix(".md").read_text(encoding="utf-8")
    assert "# Vaszary (`vaszary`)" in markdown
    assert "## Nature" in markdown
    assert "## Prompt-Ready Visual Description" in markdown


def test_character_mode_uses_injected_director_without_full_crew(tmp_path, monkeypatch):
    calls = []

    def fake_generate(brief, *, name="", art_style=""):
        calls.append((brief, name, art_style))
        return CharacterConcept(
            name=name or "Mara",
            brief=brief,
            summary="A reporter who trades certainty for the truth.",
            nature=CharacterNature(
                role="investigative reporter",
                core_trait="relentless",
                voice="clipped and dry",
            ),
            visual_tokens="29-year-old reporter, black bob, oxblood trench coat",
            palette=["#12100F", "#6B2A22"],
            default_visual_style=art_style,
        )

    monkeypatch.setattr(
        character_module, "generate_character_concept", fake_generate
    )
    output = tmp_path / "mara"
    assert (
        main(
            [
                "--character",
                "A reporter chasing a clockmaker's lie.",
                "--character-name",
                "Mara Quill",
                "--output",
                str(output),
            ]
        )
        == 0
    )

    assert calls == [
        (
            "A reporter chasing a clockmaker's lie.",
            "Mara Quill",
            "Neo-noir graphic novel, inked linework with moody atmospheric cel-shading",
        )
    ]
    payload = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
    assert payload["name"] == "Mara Quill"
    assert payload["id"] == "mara_quill"
    assert payload["nature"]["role"] == "investigative reporter"
    assert not output.exists()


def test_character_mode_rejects_conflicting_sources(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--character", "A thief.", "--premise", "A heist."])
    assert excinfo.value.code == 2
    assert "--character cannot be combined with --premise" in capsys.readouterr().err


def test_character_concept_converts_to_character_sheet():
    concept = CharacterConcept(
        name="Vaszary",
        brief="An old clockmaker.",
        visual_tokens="elderly man with a brass loupe",
        anatomy="human, 168 cm, stooped",
        palette=["#E8A33D"],
        distinctive_features=["brass loupe"],
    )
    sheet = concept.to_character_sheet()
    assert sheet.id == "vaszary"
    assert sheet.name == "Vaszary"
    assert sheet.visual_tokens == concept.visual_tokens
    assert sheet.anatomy == concept.anatomy
