"""Unit tests for the class-demo action (PDF sections 22-39)."""

import argparse
import json
from pathlib import Path
from typing import Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.class_demo import ClassDemo, ClassDemoDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication


def test_action_registration() -> None:
    action = ClassDemoDemoAction()
    assert action.command_id == "class-demo"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["class-demo"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, ClassDemoDemoAction) for action in DEMO_ACTIONS)


def _make_cameras_mock(project: MagicMock) -> MagicMock:
    """Build the Cameras package mock: distinct class mocks keyed by name, numeric counts, string display names."""
    cameras = MagicMock()
    classes: Dict[str, MagicMock] = {}
    for name in ("Camera", "StillsCamera", "VideoCamera", "ComboCamera"):
        classes[name] = MagicMock()
        classes[name].display_name = name
    cameras.add_class.side_effect = lambda name: classes[name]
    cameras.find_class.side_effect = lambda name: classes[name]

    camera = classes["Camera"]
    stills = classes["StillsCamera"]
    video = classes["VideoCamera"]

    stills.generalizations.count = 1
    video.generalizations.count = 2
    video.generalizations.get_item.return_value.base_class.display_name = "Camera"
    camera.derived_classifiers.count = 2
    camera.find_derived_classifier.return_value.display_name = "StillsCamera"
    stills.find_base_classifier.return_value.display_name = "Camera"
    stills.find_generalization.return_value.base_class.display_name = "Camera"
    base_classes = MagicMock()
    base_classes.count = 1
    base_classes.get_item.return_value.display_name = "Camera"
    stills.base_classifiers = base_classes

    camera.add_attribute.return_value.visibility = "public"
    camera.attributes.count = 3
    attributes: Dict[str, MagicMock] = {name: MagicMock() for name in ("maxResolution", "weight", "internalMemory", "color")}
    camera.find_attribute.side_effect = lambda name: attributes[name]
    stills.attributes.count = 1
    stills.get_attributes_including_bases.return_value.count = 2

    camera.add_operation.return_value.returns.display_name = "void"
    camera.add_operation.return_value.visibility = "Public"
    camera.operations.count = 3
    operations: Dict[int, MagicMock] = {}
    operations[1] = MagicMock()
    operations[1].display_name = "takePicture"
    operations[1].is_trigger = 1
    operations[1].is_dtor = 0
    operations[1].is_ctor = 0
    operations[2] = MagicMock()
    operations[2].display_name = "windFilm"
    operations[2].is_trigger = 0
    operations[2].is_dtor = 1
    operations[2].is_ctor = 0
    operations[3] = MagicMock()
    operations[3].display_name = "setResolution"
    operations[3].is_trigger = 0
    operations[3].is_dtor = 0
    operations[3].is_ctor = 1
    operations[3].is_final = 1
    camera.operations.get_item.side_effect = lambda index: operations[index]
    return cameras


def test_class_demo_run_records_pdf_checkpoints(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The full run drives all seven steps and records the PDF checkpoint values."""
    app = MagicMock()
    project = MagicMock()
    cameras = _make_cameras_mock(project)
    project.add_package.return_value = cameras
    app.create_new_project.return_value = project
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    summary = ClassDemo(cast(RhapsodyApplication, app)).run()

    assert len(summary["steps"]) == 7
    assert summary["results"]["stills_base_count_initial"] == "1"
    assert summary["results"]["stills_base_count_after_delete"] == "1"
    assert summary["results"]["stills_base_classes_restored"] == "Camera"
    assert summary["results"]["video_base_name"] == "Camera"
    assert summary["results"]["video_base_count_after_delete_superclass"] == "2"
    assert summary["results"]["derived_count"] == "2"
    assert summary["results"]["find_derived"] == "StillsCamera"
    assert summary["results"]["find_base"] == "Camera"
    assert summary["results"]["find_generalization_base"] == "Camera"
    assert summary["results"]["attribute_count"] == "3"
    assert summary["results"]["resolution_visibility_after"] == "private"
    assert summary["results"]["internal_is_constant"] == "True"
    assert summary["results"]["internal_is_static"] == "True"
    assert summary["results"]["color_is_reference"] == "True"
    assert summary["results"]["stills_own_attributes"] == "1"
    assert summary["results"]["stills_attributes_including_bases"] == "2"
    assert summary["results"]["operation_count"] == "3"
    assert summary["results"]["operation_kinds"] == "setResolution:constructor,takePicture:triggered,windFilm:destructor"
    assert summary["results"]["final_operations"] == "setResolution"
    assert summary["results"]["operation_count_after_deletes"] == "3"
    assert summary["results"]["take_picture_body"] == "openShutter();\ncloseShutter();"
    assert summary["results"]["take_picture_return_type"] == "void"
    assert summary["results"]["set_resolution_visibility_default"] == "Public"
    assert summary["results"]["set_resolution_visibility_after"] == "Private"
    assert summary["results"]["project_file"].startswith(str(DemoRunner.DEMO_ROOT))


def test_class_demo_run_sets_visibility_on_resolution(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The run mutates the resolution attribute and setResolution operation mocks."""
    app = MagicMock()
    project = MagicMock()
    cameras = _make_cameras_mock(project)
    project.add_package.return_value = cameras
    app.create_new_project.return_value = project
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    ClassDemo(cast(RhapsodyApplication, app)).run()

    cameras.find_class("Camera").find_attribute("maxResolution").visibility = "private"
    assert cameras.find_class("Camera").add_operation("setResolution").body
    cameras.add_object_model_diagram.assert_called_once_with("Classes in Cameras package")
    cameras.add_object_model_diagram.return_value.populate_diagram.assert_called_once()
    app.create_new_collection.return_value.set_string.assert_called_once_with(1, "Inheritance")


def test_class_demo_run_requires_found_classes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An unknown find_class name propagates and no summary is returned."""
    app = MagicMock()
    project = MagicMock()
    cameras = MagicMock()
    project.add_package.return_value = cameras
    cameras.add_class.return_value = MagicMock()
    cameras.find_class.side_effect = RuntimeError("no such class")
    app.create_new_project.return_value = project
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    with pytest.raises(RuntimeError):
        ClassDemo(cast(RhapsodyApplication, app)).run()


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "class-demo", "steps": ["OK   [1/7] step"], "results": {"checkpoint": "value"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(ClassDemo, "run", lambda self: summary)
    monkeypatch.setattr(ClassDemoDemoAction, "validate_session", lambda self: None)

    action = ClassDemoDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["name"] == "class-demo"
    assert payload["results"] == {"checkpoint": "value"}
