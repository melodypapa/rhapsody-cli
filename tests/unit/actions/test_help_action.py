"""Tests for the root ``help`` and ``schema`` commands (agent-UX Task 4)."""

import argparse
import json
from typing import Any, Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.session.help import HelpAction, SchemaAction
from rhapsody_cli.exceptions import CliExecutionError


def test_help_execute_json_catalog(capsys: pytest.CaptureFixture[str]) -> None:
    """--format json prints the catalog as JSON."""
    from rhapsody_cli.cli.cli import build_registry

    action = HelpAction()
    action.output_format = "json"
    action.command_registry = build_registry()
    args = argparse.Namespace(format="json", verbose=False)

    action.execute(args)

    payload = json.loads(capsys.readouterr().out)
    names = [entry["name"] for entry in payload]
    assert "class" in names
    assert "help" in names


def test_help_execute_table_catalog(capsys: pytest.CaptureFixture[str]) -> None:
    """The table form lists command names."""
    from rhapsody_cli.cli.cli import build_registry

    action = HelpAction()
    action.output_format = "table"
    action.command_registry = build_registry()
    args = argparse.Namespace(format="table", verbose=False)

    action.execute(args)

    out = capsys.readouterr().out
    assert "class" in out


def test_schema_execute_valid_member_lookup(capsys: pytest.CaptureFixture[str]) -> None:
    """A valid Interface.member target prints the authority-catalog entry."""
    action = SchemaAction()
    action.output_format = "json"
    args = argparse.Namespace(target="IRPApplication.checkModel", format="json", verbose=False)

    action.execute(args)

    payload = json.loads(capsys.readouterr().out)
    assert payload["interface"] == "IRPApplication"
    assert payload["member"] == "checkModel"


def test_schema_execute_invalid_target_raises() -> None:
    """A target without Interface.member shape raises a validation error."""
    action = SchemaAction()
    action.output_format = "table"
    args = argparse.Namespace(target="not-a-member-target", format="table", verbose=False)

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "schema target must be <Interface>.<member>" in str(exc_info.value)
    assert "rhapsody-cli schema IRPApplication.checkModel" in str(exc_info.value.hint)


def test_schema_execute_unknown_member_raises() -> None:
    """An unknown interface or member raises the catalog error."""
    action = SchemaAction()
    action.output_format = "table"
    args = argparse.Namespace(target="IRPNonexistent.definitelyNotAMember", format="table", verbose=False)

    with pytest.raises(CliExecutionError):
        action.execute(args)


def test_help_action_registration() -> None:
    import argparse

    action = HelpAction()
    assert action.command_id == "help"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["help"])
    assert args.subcommand == "help"


def test_schema_action_registration() -> None:
    import argparse

    action = SchemaAction()
    assert action.command_id == "schema"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["schema", "IRPApplication.checkModel"])
    assert args.target == "IRPApplication.checkModel"
