"""Unit tests for the model-elements demo action (PDF sections 3-6)."""

import argparse
import json
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.model_elements import ModelElementsDemo, ModelElementsDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_fake_element


def test_action_registration() -> None:
    action = ModelElementsDemoAction()
    assert action.command_id == "model-elements"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["model-elements"])
    assert args.keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, ModelElementsDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = ModelElementsDemo(cast(RhapsodyApplication, _FakeApp()), keep=False).run()

    assert summary["name"] == "model-elements"
    assert summary["results"]["package_name"] == "GreeterPackage"
    assert summary["results"]["found_meta_class"] == "Package"
    assert summary["results"]["recursive_found"] == "True"
    assert summary["results"]["writer_class"] == "TextWriter"
    assert summary["results"]["add_new_aggr_meta_class"] == "Class"
    assert summary["skipped"] == []


class _FakeApp:
    """Minimal app stand-in: project, package, and class results are model fakes."""

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        writer = make_fake_element("Class", properties={"name": "TextWriter"})
        composer = make_fake_element("Class", properties={"name": "TextComposer"})
        package = make_fake_element("Package", properties={"name": "GreeterPackage"}, addClass=writer, addNewAggr=composer)
        project = make_fake_element("Project", properties={"name": "Demo_ModelElements"}, addPackage=package)
        project.findNestedElement.return_value = package
        project.findNestedElementRecursive.return_value = package
        return IRPProject(project)


def test_run_raises_when_find_nested_element_returns_none(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A failed finder is a hard error for this demo."""
    package = make_fake_element("Package", properties={"name": "GreeterPackage"}, addClass=make_fake_element("Class", properties={"name": "TextWriter"}))
    project = make_fake_element("Project", addPackage=package)
    project.findNestedElement.return_value = None
    app = cast(RhapsodyApplication, MagicMock(save_all=lambda: None, create_new_project=lambda location, name: None, open_project=lambda filename: IRPProject(project)))
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    with pytest.raises(RuntimeError, match="find_nested_element returned None"):
        ModelElementsDemo(app, keep=False).run()


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "model-elements", "steps": ["OK   [1/6] step"], "results": {"package_name": "GreeterPackage"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(ModelElementsDemo, "run", lambda self: summary)
    monkeypatch.setattr(ModelElementsDemoAction, "validate_session", lambda self: None)

    action = ModelElementsDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"package_name": "GreeterPackage"}
