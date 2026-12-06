"""OperationDeleteAction — split from operation_action.py."""

import argparse
import logging

from rhapsody_cli.actions.operation.base import AbstractOperationAction
from rhapsody_cli.actions.support import confirm_or_dry_run
from rhapsody_cli.exceptions import CliExecutionError

logger = logging.getLogger(__name__)


class OperationDeleteAction(AbstractOperationAction):
    """Delete an operation.

    SWR_OP_00002: Operation Delete Command
    SWR_OP_00010: GUID Lookup Support
    """

    def __init__(self) -> None:
        """Initialize the 'delete' action."""
        super().__init__(command_id="delete")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'delete' subcommand and its arguments."""
        parser = sub_parser.add_parser("delete", help="Delete an operation")
        self.add_path_argument(parser, required=False, help_text="Parent classifier path")
        parser.add_argument("--guid", default=None, help="Operation GUID to delete")
        parser.add_argument("--name", default=None, help="Operation name within classifier")
        parser.add_argument("--dry-run", action="store_true", help="Preview what would be done without acting")
        parser.add_argument("--yes", action="store_true", help="Proceed without confirmation prompt")

    def execute(self, args: argparse.Namespace) -> None:
        """Execute operation deletion."""
        super().execute(args)
        has_path_name = args.path and args.name
        has_guid = args.guid is not None

        if has_path_name and has_guid:
            raise CliExecutionError("Only one of --path + --name or --guid may be specified")
        if not has_path_name and not has_guid:
            raise CliExecutionError("Either --path + --name or --guid must be specified")

        if has_guid:
            operation = self._resolve_operation_by_guid(args.guid)
            classifier = operation.owner
            label = f"GUID '{args.guid}'"
        else:
            classifier = self._resolve_classifier(args.path)
            operation = self._resolve_operation(classifier, args.name)
            label = args.name

        confirm_or_dry_run(args, f"delete operation {label}")

        try:
            classifier.delete_operation(operation)  # type: ignore[attr-defined]
            self.emit_result(f"Deleted operation: {label}", {"deleted": label})
        except Exception as e:
            self._handle_execution_error(e, f"Failed to delete operation '{label}'")
