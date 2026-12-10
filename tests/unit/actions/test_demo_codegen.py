"""Unit tests for the codegen demo action (PDF sections 17-18)."""

import argparse
import json
from pathlib import Path
from typing import Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.codegen import CodegenDemo, CodegenDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication


def test_action_registration() -> None:
    action = CodegenDemoAction()
    assert action.command_id == "codegen"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["codegen"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CodegenDemoAction) for action in DEMO_ACTIONS)


def test_run_generates_selected_elements_and_configuration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The full run drives all seven steps and records the generated-file count."""
    project = MagicMock()
    vehicles = MagicMock()
    classes: Dict[str, MagicMock] = {}
    for name in ("Car", "Jeep", "Convertible"):
        classes[name] = MagicMock()
        classes[name].display_name = name
    vehicles.add_class.side_effect = lambda name: classes[name]
    vehicles.find_class.side_effect = lambda name: classes[name]
    project.add_package.return_value = vehicles

    generated = MagicMock()
    generated.count = 6
    project.get_code_generated_files.return_value = generated

    app = MagicMock()
    app.create_new_project.return_value = project
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    summary = CodegenDemo(cast(RhapsodyApplication, app)).run()

    assert len(summary["steps"]) == 7
    assert summary["results"]["generated_file_count"] == "6"
    selection = app.create_new_collection.return_value
    assert selection.add_item.call_args_list == [
        ((classes["Car"],), {}),
        ((classes["Convertible"],), {}),
    ]
    app.generate_elements.assert_called_once_with(selection)
    app.generate.assert_called_once_with()


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "codegen", "steps": ["OK   [1/7] step"], "results": {"generated_file_count": "6"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(CodegenDemo, "run", lambda self: summary)
    monkeypatch.setattr(CodegenDemoAction, "validate_session", lambda self: None)

    action = CodegenDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"generated_file_count": "6"}
