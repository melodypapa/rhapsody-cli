"""Unit tests for the reports demo action (PDF sections 17-21)."""

import argparse
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.reports import ReportsDemo, ReportsDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner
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
