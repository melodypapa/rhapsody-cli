"""Unit tests for the properties demo action (PDF section 9)."""

import argparse
import json
from typing import Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.properties import PropertiesDemo, PropertiesDemoAction
from rhapsody_cli.actions.demo.support import DemoSummary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_com_error, make_fake_element


class _FakeApp:
    """Fake app whose writer stores the demonstrated property value."""

    def __init__(self) -> None:
        self._values: Dict[str, str] = {"CPP_CG.Class.GenerateDestructor": "True"}
        self._writer = make_fake_element("Class", properties={"name": "TextWriter"})
        self._writer.getPropertyValue.side_effect = self._get_property
        self._writer.getPropertyValueExplicit.side_effect = self._get_property
        self._writer.setPropertyValue.side_effect = self._set_property

    def _get_property(self, key: str) -> str:
        return self._values[key]

    def _set_property(self, key: str, value: str) -> None:
        self._values[key] = value

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        package = make_fake_element("Package", properties={"name": "GreeterPackage"}, addClass=self._writer)
        project = make_fake_element("Project", addPackage=package)
        return IRPProject(project)


def test_action_registration() -> None:
    action = PropertiesDemoAction()
    assert action.command_id == "properties"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["properties"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, PropertiesDemoAction) for action in DEMO_ACTIONS)


def test_summary_reports_property_override_with_fake_app() -> None:
    summary = PropertiesDemo(cast(RhapsodyApplication, _FakeApp()), keep=False).run()

    assert summary["results"]["property_key"] == "CPP_CG.Class.GenerateDestructor"
    assert summary["results"]["initial_value"] == "True"
    assert summary["results"]["after_set"] == "False"
    assert summary["results"]["explicit_after_override"] == "False"
    assert summary["skipped"] == []


def test_usable_key_falls_back_to_second_candidate() -> None:
    """A rejected first candidate moves on to the next namespace."""
    writer = make_fake_element("Class", properties={"name": "TextWriter"})
    writer.getPropertyValue.side_effect = [make_com_error("property not available"), "False"]

    key = PropertiesDemo._usable_key(IRPClass(writer))

    assert key == "Java_CG.Class.GenerateDestructor"


def test_run_skips_when_no_property_is_available() -> None:
    """When every candidate property is rejected the run records a skip instead of failing."""
    writer = make_fake_element("Class", properties={"name": "TextWriter"})
    writer.getPropertyValue.side_effect = make_com_error("property not available")
    package = make_fake_element("Package", properties={"name": "GreeterPackage"}, addClass=writer)
    project = make_fake_element("Project", addPackage=package)
    app = cast(RhapsodyApplication, MagicMock(save_all=lambda: None, create_new_project=lambda location, name: None, open_project=lambda filename: IRPProject(project)))

    summary = PropertiesDemo(app, keep=False).run()

    assert summary["skipped"] == ["SKIP [4/5] Property exercise: no CPP_CG/Java_CG property available in this model"]
    assert set(summary["results"]) == {"project_file"}


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "properties", "steps": ["OK   [1/5] step"], "results": {"property_key": "CPP_CG.Class.GenerateDestructor"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(PropertiesDemo, "run", lambda self: summary)
    monkeypatch.setattr(PropertiesDemoAction, "validate_session", lambda self: None)

    action = PropertiesDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"property_key": "CPP_CG.Class.GenerateDestructor"}
