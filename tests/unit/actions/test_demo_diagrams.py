"""Unit tests for the diagrams demo action (PDF section 12)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.diagrams import DiagramsDemoAction


def test_action_registration() -> None:
    action = DiagramsDemoAction()
    assert action.command_id == "diagrams"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["diagrams"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, DiagramsDemoAction) for action in DEMO_ACTIONS)
