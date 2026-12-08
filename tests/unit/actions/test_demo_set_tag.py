"""Unit tests for the set-tag demo action."""

import argparse
from typing import cast

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.set_tag import SetTagDemo, SetTagDemoAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_fake_element


class _FakeApp:
    """Fake app with a class that owns one local tag definition."""

    def __init__(self) -> None:
        self.tag = make_fake_element("Tag", properties={"name": "Supplier", "value": ""})
        self.tagged = make_fake_element("Class", properties={"name": "Tagged"}, addNewAggr=self.tag)
        self.tagged.getTag.return_value = self.tag
        self.tagged.setTagValue.side_effect = self._set_tag_value
        self.tagged.setPropertyValue.side_effect = RhapsodyRuntimeException("OLE_E_ENUM_NOMORE (0x80040002)")
        package = make_fake_element("Package", properties={"name": "TagPkg"}, addClass=self.tagged)
        self.project = make_fake_element("Project", addPackage=package)

    def _set_tag_value(self, tag: object, value: str) -> object:
        """Persist the write so the demo can read it back."""
        self.tag.value = value
        return self.tag

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        return IRPProject(self.project)


def test_action_registration() -> None:
    action = SetTagDemoAction()

    assert action.command_id == "set-tag"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["set-tag"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, SetTagDemoAction) for action in DEMO_ACTIONS)


def test_summary_reports_tag_roundtrip() -> None:
    app = _FakeApp()
    summary = SetTagDemo(cast(RhapsodyApplication, app), keep=False).run()

    assert summary["skipped"] == []
    assert summary["results"]["tag_name"] == "Supplier"
    assert summary["results"]["value_before"] == ""
    assert summary["results"]["value_after"] == "NXP"
    assert summary["results"]["property_write_rejected"] == "True"
    assert summary["steps"][-1] == "OK   [7/7] Show bare set_property_value is rejected"
    app.tagged.setTagValue.assert_called_once()
    assert app.tagged.setPropertyValue.call_args.args[0] == "Supplier"
