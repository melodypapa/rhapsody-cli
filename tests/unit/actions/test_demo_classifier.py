"""Unit tests for the classifier demo action."""

import argparse
import json
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.classifier import ClassifierDemo, ClassifierDemoAction
from rhapsody_cli.actions.demo.support import DemoSummary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_fake_element


class _FakeApp:
    """Fake app exposing an Owner Class with a typed composition Object."""

    def __init__(self) -> None:
        self.owner = make_fake_element("Class", properties={"name": "Owner"})
        self.target = make_fake_element("Class", properties={"name": "Target"})
        self.unset = make_fake_element("Class", properties={"name": "unset"})
        self.obj = make_fake_element(
            "Object",
            properties={"name": "compositionObject", "ofClass": self.owner, "otherClass": self.unset},
        )
        self.owner.addNewAggr.return_value = self.obj
        package = make_fake_element("Package", properties={"name": "ClassifierPkg"})
        package.addClass.side_effect = [self.owner, self.target]
        self.project = make_fake_element("Project", addPackage=package)

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        return IRPProject(self.project)


def test_action_registration() -> None:
    action = ClassifierDemoAction()

    assert action.command_id == "classifier"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["classifier"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, ClassifierDemoAction) for action in DEMO_ACTIONS)


def test_summary_reports_other_class_roundtrip() -> None:
    summary = ClassifierDemo(cast(RhapsodyApplication, _FakeApp()), keep=False).run()

    assert summary["name"] == "classifier"
    assert summary["results"]["of_class"] == "Owner"
    assert summary["results"]["other_class_before"] == "unset"
    assert summary["results"]["other_class_after"] == "Target"
    # open_project contributes one step, so the declared total must cover it.
    assert summary["steps"][-1] == "OK   [6/6] Set other_class to Target (Java setOtherClass)"


def test_class_name_returns_unset_without_a_classifier() -> None:
    """The None branch renders the literal ``unset`` placeholder."""
    assert ClassifierDemo._class_name(None) == "unset"


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "classifier", "steps": ["OK   [1/6] step"], "results": {"of_class": "Owner"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(ClassifierDemo, "run", lambda self: summary)
    monkeypatch.setattr(ClassifierDemoAction, "validate_session", lambda self: None)

    action = ClassifierDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"of_class": "Owner"}
