"""`history undo` — undo the last model change through Rhapsody's own stack."""

import argparse

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.exceptions import CliExecutionError


class HistoryUndoAction(SessionAwareAction):
    """Action for `rhapsody-cli history undo`."""

    def __init__(self) -> None:
        super().__init__(command_id="undo")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'undo' subcommand."""
        sub_parser.add_parser(self.command_id, help="Undo the last model change in Rhapsody")

    def execute(self, args: argparse.Namespace) -> None:
        """Call can_undo() first, then undo()."""
        super().execute(args)  # session gate
        self.output_format = args.format
        app = self._connect_app()
        if not app.can_undo():
            raise CliExecutionError(
                "Nothing to undo",
                exit_code=1,
                category="execution",
                hint="Rhapsody's undo stack is empty for this session; make a model change first.",
            )
        app.undo()
        self._print_formatted_output({"undone": True}, ["Field", "Value"], [["undone", "True"]])
