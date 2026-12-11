"""Unit tests for the diagrams demo action (PDF section 12)."""

import argparse
import json
from pathlib import Path
from typing import Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.diagrams import DiagramsDemo, DiagramsDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication


def test_action_registration() -> None:
    action = DiagramsDemoAction()
    assert action.command_id == "diagrams"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["diagrams"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, DiagramsDemoAction) for action in DEMO_ACTIONS)


def test_run_populates_both_scenarios_and_records_element_counts(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The full run drives all four steps and records both scenarios' element counts."""
    project = MagicMock()
    vehicles = MagicMock()
    classes: Dict[str, MagicMock] = {}
    for name in ("Car", "Jeep", "Convertible", "CoolJeep"):
        classes[name] = MagicMock()
        classes[name].display_name = name
    vehicles.add_class.side_effect = lambda name: classes[name]
    vehicles.find_class.side_effect = lambda name: classes[name]
    project.add_package.return_value = vehicles

    diagram_a = MagicMock()
    diagram_a.get_elements_in_diagram.return_value.count = 5
    diagram_b = MagicMock()
    diagram_b.get_elements_in_diagram.return_value.count = 7
    diagram_b.graphical_elements.count = 12
    vehicles.add_object_model_diagram.side_effect = [diagram_a, diagram_b]

    app = MagicMock()
    app.create_new_project.return_value = project
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    summary = DiagramsDemo(cast(RhapsodyApplication, app)).run()

    assert len(summary["steps"]) == 4
    assert summary["results"]["scenario_a_diagram_elements"] == "5"
    assert summary["results"]["scenario_b_diagram_elements"] == "7"
    assert summary["results"]["scenario_b_graphical_elements"] == "12"
    app.create_new_collection.return_value.set_string.assert_called_with(1, "Inheritance")
    for diagram in (diagram_a, diagram_b):
        diagram.populate_diagram.assert_called_once_with(vehicles.classes, app.create_new_collection.return_value, "fromto")


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "diagrams", "steps": ["OK   [1/4] step"], "results": {"scenario_a_diagram_elements": "5"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(DiagramsDemo, "run", lambda self: summary)
    monkeypatch.setattr(DiagramsDemoAction, "validate_session", lambda self: None)

    action = DiagramsDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"scenario_a_diagram_elements": "5"}
