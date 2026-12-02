"""Smoke tests for schemas, guardrail, exporters, and the CLI (no network)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from comic_crew import config, crew as crew_module
from comic_crew.main import _sample_script, main
from comic_crew.schemas import ComicScriptOutput
from comic_crew.tasks import make_script_guardrail


def test_sample_script_validates_and_roundtrips():
    script = _sample_script(5)
    assert isinstance(script, ComicScriptOutput)
    assert len(script.panels) == 5
    assert [panel.panel_number for panel in script.panels] == [1, 2, 3, 4, 5]
    assert all(panel.image_generation_prompt for panel in script.panels)

    restored = ComicScriptOutput.model_validate_json(script.model_dump_json())
    assert restored == script


def test_guardrail_accepts_valid_script():
    script = _sample_script(5)
    ok, result = make_script_guardrail(5)(SimpleNamespace(pydantic=script))
    assert ok is True
    assert result.pydantic == script


def test_guardrail_rejects_wrong_panel_count_and_numbering():
    script = _sample_script(5)
    too_few = script.model_copy(update={"panels": script.panels[:4]})
    ok, reason = make_script_guardrail(5)(SimpleNamespace(pydantic=too_few))
    assert ok is False
    assert "Expected exactly 5 panels" in reason

    bad_numbering = script.model_copy(
        update={
            "panels": [
                panel.model_copy(update={"panel_number": index})
                for index, panel in enumerate(script.panels)
            ]
        }
    )
    ok, reason = make_script_guardrail(5)(SimpleNamespace(pydantic=bad_numbering))
    assert ok is False
    assert "sequential" in reason


def test_export_outputs_writes_json_and_markdown(tmp_path):
    script = _sample_script(5)
    prefix = tmp_path / "nested" / "clockmaker_issue1"
    json_path, md_path = crew_module.export_outputs(script, prefix)

    assert json_path.exists() and md_path.exists()
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["title"] == script.title
    assert len(payload["panels"]) == 5

    markdown = md_path.read_text(encoding="utf-8")
    assert script.title in markdown
    assert "## Art Bible" in markdown
    assert "## Character Reference Cards" in markdown
    assert "## Panel-by-Panel Production Script" in markdown
    assert "| 1 |" in markdown


def test_cli_dry_run(tmp_path):
    output = tmp_path / "smoke"
    exit_code = main(["--dry-run", "--panels", "5", "--output", str(output)])
    assert exit_code == 0
    assert (tmp_path / "smoke.json").exists()
    assert (tmp_path / "smoke.md").exists()


def test_cli_requires_premise_without_dry_run(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--panels", "3"])
    assert excinfo.value.code == 2
    assert "--premise is required" in capsys.readouterr().err


def test_missing_api_key_raises_config_error(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(config.ConfigError):
        crew_module.run("A short premise.")


def test_rate_limit_detection():
    assert config.is_rate_limit_or_unavailable(RuntimeError("429 Too Many Requests"))
    assert config.is_rate_limit_or_unavailable(RuntimeError("upstream 503"))
    assert not config.is_rate_limit_or_unavailable(RuntimeError("invalid api key"))
