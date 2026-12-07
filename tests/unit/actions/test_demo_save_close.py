"""Unit tests for the save-close demo action (PDF section 15)."""

import argparse
from typing import cast

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.save_close import SaveCloseDemo, SaveCloseDemoAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_fake_element


def test_action_registration() -> None:
    action = SaveCloseDemoAction()
    assert action.command_id == "save-close"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["save-close"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, SaveCloseDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = SaveCloseDemo(cast(RhapsodyApplication, _FakeApp()), keep=True).run()

    assert summary["name"] == "save-close"
    assert summary["results"]["saved"] == "True"
    assert summary["results"]["closed"] == "True"
    assert summary["results"]["project_file"].endswith("Demo_SaveClose.rpy")


class _FakeApp:
    """Fake app serving a package/class and tracking the project lifecycle."""

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        car = make_fake_element("Class", properties={"name": "Car"})
        vehicles = make_fake_element("Package", properties={"name": "Vehicles"}, addClass=car)
        project = make_fake_element("Project", addPackage=vehicles)
        return IRPProject(project)
