"""`codegen clean` — clean generated artifacts (agent-UX Task 8)."""

import argparse
from typing import Any, Dict

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.exceptions import CliExecutionError


class CodegenCleanAction(SessionAwareAction, ElementManagementAction):
    """Action for `rhapsody-cli codegen clean` — clean generated artifacts."""

    def __init__(self) -> None:
        super().__init__(command_id="clean")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'clean' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Clean generated artifacts for the whole project")
        parser.add_argument("--scope", default=None, help="Not supported for clean (whole project only)")
        parser.add_argument("--dry-run", action="store_true", help="Print the planned COM call without cleaning")

    def execute(self, args: argparse.Namespace) -> None:
        """Clean the project, or print the plan under --dry-run."""
        super().execute(args)  # session gate
        self.output_format = args.format
        if args.scope:
            raise CliExecutionError(
                "codegen clean supports --scope project only",
                exit_code=2,
                category="validation",
                hint="Omit --scope.",
            )
        app = self._connect_app()
        if args.dry_run:
            self._report({"planned": "clean()"})
            return
        app.clean()

    def _report(self, payload: Dict[str, Any]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
