"""Unit tests for the collections demo action (PDF section 7)."""

import argparse
from typing import cast

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.collections import CollectionsDemo, CollectionsDemoAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class _FakeApp:
    """Fake app serving a one-element nested collection."""

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        nested_package = make_fake_element("Package", properties={"name": "GreeterPackage", "metaClass": "Package", "interfaceName": "IRPPackage"})
        project = make_fake_element("Project", addPackage=nested_package, getNestedElementsRecursive=make_fake_collection([nested_package]))
        return IRPProject(project)


def test_action_registration() -> None:
    action = CollectionsDemoAction()
    assert action.command_id == "collections"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["collections"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CollectionsDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = CollectionsDemo(cast(RhapsodyApplication, _FakeApp()), keep=False).run()

    assert summary["name"] == "collections"
    assert summary["results"]["meta_class_count"] == "1"
    assert summary["results"]["has_package_meta_class"] == "True"
    assert summary["skipped"] == []
