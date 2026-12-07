"""`config init` — writes connection defaults to config.json (agent-UX Task 5)."""

import argparse

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.config import ConnectionConfig
from rhapsody_cli.session import SessionManager


class ConfigInitAction(AbstractAction):
    """Action for `rhapsody-cli config init` — persist connection defaults."""

    def __init__(self) -> None:
        super().__init__(command_id="init")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'init' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Write connection defaults to config.json")
        parser.add_argument("--attach-only", action="store_true", help="Default to attach-only connections")
        parser.add_argument("--timeout", type=int, help="Session timeout in minutes (0 = no timeout)")
        parser.add_argument("--hidden-ui", action="store_true", help="Default to launching with the GUI hidden")
        parser.add_argument("--default-format", choices=["table", "json", "csv"], help="Global --format default")
        parser.add_argument("--force", action="store_true", help="Overwrite an existing config file")

    def execute(self, args: argparse.Namespace) -> None:
        """Write the config file and report the path on stdout."""
        path = ConnectionConfig.init(
            SessionManager.SESSION_DIR,
            attach_only=True if args.attach_only else None,
            timeout_minutes=args.timeout,
            hidden_ui=True if args.hidden_ui else None,
            default_format=args.default_format,
            force=args.force,
        )
        # NOTE: Result data to stdout so it stays safe for piping/redirection.
        if self.output_format == "table":
            print(f"Config written: {path}")
        else:
            self.emit_result(f"Config written: {path}", {"config_path": str(path)})
