"""Unit tests for the codegen demo action (PDF sections 17-18)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.codegen import CodegenDemoAction


def test_action_registration() -> None:
    action = CodegenDemoAction()
    assert action.command_id == "codegen"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["codegen"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CodegenDemoAction) for action in DEMO_ACTIONS)
