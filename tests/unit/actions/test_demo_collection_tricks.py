"""Unit tests for the collection-tricks demo action (PDF CollectionHandler)."""

import argparse
import json
from pathlib import Path
from typing import Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.collection_tricks import CollectionTricksDemo, CollectionTricksDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication


def test_action_registration() -> None:
    action = CollectionTricksDemoAction()
    assert action.command_id == "collection-tricks"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["collection-tricks"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CollectionTricksDemoAction) for action in DEMO_ACTIONS)


def _make_collection_world() -> "dict[str, MagicMock]":
    """Build the Vehicles package mock: named classes, a 5-slot collection mock, and a diagram."""
    project = MagicMock()
    vehicles = MagicMock()
    air = MagicMock()
    classes: Dict[str, MagicMock] = {}
    for name in ("Car", "Jeep", "Convertible", "Bus", "Truck"):
        classes[name] = MagicMock()
        classes[name].display_name = name
    vehicles.add_class.side_effect = lambda name: classes[name]
    vehicles.find_class.side_effect = lambda name: classes[name]
    project.add_package.side_effect = lambda name: {"Vehicles": vehicles, "Air_Vehicles": air}[name]

    class_collection = MagicMock()
    class_collection.count = 5
    class_collection.get_item.side_effect = lambda index: [classes["Car"], classes["Jeep"], classes["Bus"], classes["Convertible"], classes["Truck"]][index - 1]
    vehicles.classes = class_collection

    diagram = MagicMock()
    diagram.get_elements_in_diagram.return_value.count = 8
    vehicles.add_object_model_diagram.return_value = diagram

    return {"project": project, "vehicles": vehicles, "air": air, "classes": classes, "class_collection": class_collection, "diagram": diagram}


def test_run_walks_the_collection_and_records_positions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The full run drives all eleven steps and records the collection positions."""
    world = _make_collection_world()
    app = MagicMock()
    app.create_new_project.return_value = world["project"]
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    summary = CollectionTricksDemo(cast(RhapsodyApplication, app)).run()

    assert len(summary["steps"]) == 11
    assert summary["results"]["initial_contents"] == "Bus,Car,Convertible,Jeep,Truck"
    assert summary["results"]["initial_count"] == "5"
    assert summary["results"]["item_1"] == "Car"
    assert summary["results"]["item_2"] == "Jeep"
    assert summary["results"]["position_names"] == "Car,Jeep,Bus,Convertible,Truck"
    assert summary["results"]["diagram_elements"] == "8"
    world["class_collection"].empty.assert_called_once_with()
    world["class_collection"].set_size.assert_called_once_with(5)
    world["diagram"].populate_diagram.assert_called_once()
    app.create_new_collection.return_value.set_string.assert_any_call(1, "Inheritance")
    app.create_new_collection.return_value.set_string.assert_any_call(2, "Dependency")
    project = world["project"]
    project.save.assert_called_once_with()


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "collection-tricks", "steps": ["OK   [1/11] step"], "results": {"initial_count": "5"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(CollectionTricksDemo, "run", lambda self: summary)
    monkeypatch.setattr(CollectionTricksDemoAction, "validate_session", lambda self: None)

    action = CollectionTricksDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"initial_count": "5"}
