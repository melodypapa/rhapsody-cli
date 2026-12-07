"""`codegen build` — build the project (agent-UX Task 8)."""

import argparse
from typing import Any, Dict

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.exceptions import CliExecutionError


class CodegenBuildAction(SessionAwareAction, ElementManagementAction):
    """Action for `rhapsody-cli codegen build` — build the whole project."""

    def __init__(self) -> None:
        super().__init__(command_id="build")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'build' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Build the whole project")
        parser.add_argument("--scope", default=None, help="Not supported for build (whole project only)")
        parser.add_argument("--dry-run", action="store_true", help="Print the planned COM call without building")

    def execute(self, args: argparse.Namespace) -> None:
        """Build the project, or print the plan under --dry-run."""
        super().execute(args)  # session gate
        self.output_format = args.format
        if args.scope:
            raise CliExecutionError(
                "codegen build supports --scope project only",
                exit_code=2,
                category="validation",
                hint="Omit --scope, or use 'codegen generate --scope <path>' for one element.",
            )
        app = self._connect_app()
        if args.dry_run:
            self._report({"planned": "build_entire_project()"})
            return
        app.build_entire_project()

    def _report(self, payload: Dict[str, Any]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
