"""Unit tests for the collection-tricks demo action (PDF CollectionHandler)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.collection_tricks import CollectionTricksDemoAction


def test_action_registration() -> None:
    action = CollectionTricksDemoAction()
    assert action.command_id == "collection-tricks"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["collection-tricks"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CollectionTricksDemoAction) for action in DEMO_ACTIONS)
