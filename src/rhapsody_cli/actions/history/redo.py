"""`history redo` — redo the last undone model change through Rhapsody's stack."""

import argparse

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.exceptions import CliExecutionError


class HistoryRedoAction(SessionAwareAction):
    """Action for `rhapsody-cli history redo`."""

    def __init__(self) -> None:
        super().__init__(command_id="redo")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'redo' subcommand."""
        sub_parser.add_parser(self.command_id, help="Redo the last undone model change in Rhapsody")

    def execute(self, args: argparse.Namespace) -> None:
        """Call can_redo() first, then redo()."""
        super().execute(args)  # session gate
        self.output_format = args.format
        app = self._connect_app()
        if not app.can_redo():
            raise CliExecutionError(
                "Nothing to redo",
                exit_code=1,
                category="execution",
                hint="Rhapsody's redo stack is empty for this session; undo a change first.",
            )
        app.redo()
        self._print_formatted_output({"redone": True}, ["Field", "Value"], [["redone", "True"]])
