"""Unit tests for the model-elements demo action (PDF sections 3-6)."""

import argparse
from typing import cast

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.model_elements import ModelElementsDemo, ModelElementsDemoAction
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
