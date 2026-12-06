"""Unit tests for the class-demo action (PDF sections 22-39)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.class_demo import ClassDemoDemoAction


def test_action_registration() -> None:
    action = ClassDemoDemoAction()
    assert action.command_id == "class-demo"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["class-demo"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, ClassDemoDemoAction) for action in DEMO_ACTIONS)
