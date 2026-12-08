"""ProjectCloseAction — split from project_action.py."""

import argparse

from rhapsody_cli.actions.abstract_action import RhapsodyContextAction
from rhapsody_cli.actions.support import ActionSupport


class ProjectCloseAction(RhapsodyContextAction):
    """Close action - closes the active project."""

    def __init__(self) -> None:
        """Initialize the 'close' action."""
        super().__init__(command_id="close")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'close' subcommand and its arguments."""
        close_parser = sub_parser.add_parser("close", help="Close active project")
        close_parser.add_argument("--dry-run", action="store_true", help="Preview without closing")
        close_parser.add_argument("--yes", action="store_true", help="Proceed without confirmation prompt")

    def execute(self, args: argparse.Namespace) -> None:
        """Close active project."""
        ActionSupport.confirm_or_dry_run(args, "close the active project")
        try:
            if self._project is None:
                self.emit_result("No active project", {"closed": False})
                return
            self._project.close()
            self._project = None
            self.emit_result("Project closed", {"closed": True})
        except Exception as e:
            self._handle_execution_error(e, "Failed to close project")
