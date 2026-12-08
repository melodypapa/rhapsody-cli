"""Root ``help`` and ``schema`` commands — self-describing CLI (agent-UX Task 4).

``help`` prints the command catalog (JSON via the global ``--format json``);
``schema <Interface>.<member>`` performs offline authority-catalog lookups.
"""

import argparse
from typing import Any, Dict

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.cli.schema import AuthorityCatalog, CommandCatalog
from rhapsody_cli.exceptions import CliExecutionError


class HelpAction(RootCommandAction):
    """Action for `rhapsody-cli help` — the command catalog."""

    #: Injected by build_registry() to avoid a circular import back to cli.cli.
    command_registry: Dict[str, Any] = {}

    def __init__(self) -> None:
        super().__init__(command_id="help")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'help' subcommand and its arguments."""
        sub_parser.add_parser(self.command_id, help="Show the command catalog (JSON with the global --format json)")

    def execute(self, args: argparse.Namespace) -> None:
        """Print the command catalog from the real root parser."""
        self.output_format = args.format

        catalog = CommandCatalog.build(type(self).command_registry)
        self._print_formatted_output(catalog, ["Command", "Help", "Arguments"], [[entry["name"], entry["help"], ", ".join(entry["arguments"])] for entry in catalog])


class SchemaAction(RootCommandAction):
    """Action for `rhapsody-cli schema <Interface>.<member>` — offline member lookup."""

    def __init__(self) -> None:
        super().__init__(command_id="schema")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'schema' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Look up a COM member: <Interface>.<member> (offline, from the authority catalog)")
        parser.add_argument("target", help="Interface.member, e.g. IRPApplication.checkModel")

    def execute(self, args: argparse.Namespace) -> None:
        """Look up the requested member and print the result."""
        self.output_format = args.format
        parts = str(args.target).split(".")
        if len(parts) != 2 or not parts[0] or not parts[1]:
            raise CliExecutionError(
                f"schema target must be <Interface>.<member>, got '{args.target}'",
                exit_code=2,
                category="validation",
                hint="e.g. rhapsody-cli schema IRPApplication.checkModel",
            )
        result: Dict[str, Any] = AuthorityCatalog.lookup_member(parts[0], parts[1])
        self._print_formatted_output(result, ["Field", "Value"], [[key, str(value)] for key, value in result.items()])
