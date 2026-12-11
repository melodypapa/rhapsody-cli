"""Unit tests for the reports demo action (PDF sections 17-21)."""

import argparse
import json
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.reports import ReportsDemo, ReportsDemoAction
from rhapsody_cli.actions.demo.support import DemoEnvironment, DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication


def test_action_registration() -> None:
    action = ReportsDemoAction()
    assert action.command_id == "reports"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["reports"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, ReportsDemoAction) for action in DEMO_ACTIONS)


def test_reports_skip_reporterplus_when_template_directory_is_empty(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The core report and export steps run while the optional ReporterPLUS step skips."""
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    template_directory = tmp_path / "templates"
    template_directory.mkdir()
    monkeypatch.setenv("RHAPSODY_REPORTERPLUS_TEMPLATES", str(template_directory))

    app = MagicMock()
    project = MagicMock()
    app.create_new_project.return_value = project
    package = MagicMock()
    project.add_package.return_value = package
    app.create_new_collection.return_value = MagicMock()

    summary = ReportsDemo(cast(RhapsodyApplication, app)).run()

    assert summary["skipped"] == ["SKIP [8/8] ReporterPLUS generateReport: no ReporterPLUS templates found (set RHAPSODY_REPORTERPLUS_TEMPLATES)"]
    assert summary["results"]["rtf_written"] == "False"
    assert summary["results"]["emf_written"] == "False"
    assert summary["results"]["jpg_written"] == "False"
    project.generate_report.assert_not_called()
    app.open_project.assert_not_called()
    project.close.assert_called_once()


def test_reports_generates_report_via_found_reporterplus_template(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A located ReporterPLUS template drives generateReport instead of a skip."""
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    template = tmp_path / "Rhapsody HTML Exporter.tpl"
    template.write_text("template", encoding="utf-8")
    monkeypatch.setattr(DemoEnvironment, "find_reporterplus_template", staticmethod(lambda name="Rhapsody HTML Exporter.tpl": template))

    app = MagicMock()
    project = MagicMock()
    app.create_new_project.return_value = project
    package = MagicMock()
    project.add_package.return_value = package
    app.create_new_collection.return_value = MagicMock()

    summary = ReportsDemo(cast(RhapsodyApplication, app)).run()

    assert summary["skipped"] == []
    assert summary["results"]["reporterplus_used"] == str(template)
    project.generate_report.assert_called_once()
    assert project.generate_report.call_args.args[2] == "html"


def test_reports_raise_when_project_directory_was_not_initialized(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A missing run directory is a hard error, not a silent skip."""
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "project_directory", property(lambda self: None))
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    app = MagicMock()

    with pytest.raises(RuntimeError, match="project directory was not initialized"):
        ReportsDemo(cast(RhapsodyApplication, app)).run()


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "reports", "steps": ["OK   [1/8] step"], "results": {"rtf_written": "False"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(ReportsDemo, "run", lambda self: summary)
    monkeypatch.setattr(ReportsDemoAction, "validate_session", lambda self: None)

    action = ReportsDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"rtf_written": "False"}
