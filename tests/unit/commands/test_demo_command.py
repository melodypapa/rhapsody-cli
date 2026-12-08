"""Unit tests for the demo command group and registry wiring."""

import argparse

import rhapsody_cli.actions.demo as demo_actions
from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.cli.cli import build_registry
from rhapsody_cli.commands.demo_command import DemoCommand


def test_registry_contains_demo() -> None:
    assert "demo" in build_registry()


def test_demo_command_lists_all_thirteen_examples() -> None:
    command_ids = [action.command_id for action in DemoCommand().get_actions()]
    assert command_ids == [
        "model-elements",
        "collections",
        "properties",
        "collection-tricks",
        "diagrams",
        "codegen",
        "build-run",
        "save-close",
        "statechart",
        "reports",
        "class-demo",
        "classifier",
        "set-tag",
    ]


def test_demo_actions_module_exports_match_command() -> None:
    assert len(DEMO_ACTIONS) == 13
    assert set(demo_actions.__all__) == {
        "BuildRunDemoAction",
        "ClassDemoDemoAction",
        "ClassifierDemoAction",
        "CodegenDemoAction",
        "CollectionTricksDemoAction",
        "CollectionsDemoAction",
        "DEMO_ACTIONS",
        "DiagramsDemoAction",
        "ModelElementsDemoAction",
        "PropertiesDemoAction",
        "ReportsDemoAction",
        "SaveCloseDemoAction",
        "SetTagDemoAction",
        "StatechartDemoAction",
    }


def test_every_demo_action_registers_its_subcommand() -> None:
    for action in DEMO_ACTIONS:
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args([action.command_id])
        assert args.keep is False
