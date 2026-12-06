"""ConnectAction — split from session_action.py."""

import argparse
import logging
import os
from datetime import datetime
from typing import Dict, Optional

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.config import load_config, resolve_timeout
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.session import Session, SessionManager

logger = logging.getLogger(__name__)


class ConnectAction(RootCommandAction):
    """Action for `rhapsody-cli connect` — connect to Rhapsody.

    Creates a session file if connection succeeds. Informs user if already connected.
    """

    def __init__(self) -> None:
        super().__init__(command_id="connect")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'connect' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Connect to Rhapsody")
        parser.add_argument("--timeout", type=int, help="Session timeout in minutes (default: 0, 0=no timeout)")
        parser.add_argument("--attach-only", action="store_true", help="Only attach to existing instance (same as --as attach)")
        parser.add_argument("--as", dest="connect_as", choices=["attach", "launch"], default=None, help="Explicit connection intent; 'attach' never launches, 'launch' never attaches")
        parser.add_argument("--no-gui", action="store_true", help="Keep GUI hidden when launching new instance")

    def _report(self, message: str, payload: "Dict[str, object]") -> None:
        """Emit the legacy log line, or a formatted result for --format json/csv.

        The table form must stay byte-identical to the historical logger.info
        output; structured forms go to stdout so they can be piped.
        """
        if self.output_format == "table":
            logger.info(message)
            return
        rows = [[key, str(value)] for key, value in payload.items()]
        print(self._render_output(payload, ["Field", "Value"], rows))

    def execute(self, args: argparse.Namespace) -> None:
        """Connect to Rhapsody and create session."""
        self.output_format = getattr(args, "format", "table")
        session_manager = SessionManager()

        # Check if already connected
        existing_session = session_manager.load()
        if existing_session and session_manager.is_valid(existing_session):
            self._report(
                f"Already connected to Rhapsody (instance type: {existing_session['instance_type']})",
                {
                    "connected": True,
                    "already_connected": True,
                    "instance_type": existing_session["instance_type"],
                    "timeout_minutes": existing_session["timeout_minutes"],
                    "connection_string": existing_session.get("connection_string"),
                },
            )
            return

        # Get timeout from args, config, env, or default
        timeout = self._get_timeout(args)

        # Connect to Rhapsody. Config defaults (config.json) apply where the
        # corresponding CLI flag is unset; flags win.
        connect_config = load_config(SessionManager.SESSION_DIR)
        effective_attach_only = bool(args.attach_only or connect_config.get("attach_only", False))
        connect_as = getattr(args, "connect_as", None)
        if connect_as == "attach":
            effective_attach_only = True
        launch_only = connect_as == "launch"
        effective_no_gui = bool(args.no_gui or connect_config.get("hidden_ui", False))
        try:
            show_gui = not effective_no_gui
            app = RhapsodyApplication.connect(attach_only=effective_attach_only, show_gui=show_gui, launch_only=launch_only)

            # Record how this process actually reached Rhapsody: connect() tries
            # to attach first unless launch_only was requested.
            instance_type = "attached" if app.connected_via_attach else "launched"

            # Record the connection string for diagnostics (best-effort;
            # older builds may not expose it).
            connection_string: Optional[str] = None
            try:
                resolved = app.get_application_connection_string()
                if isinstance(resolved, str) and resolved:
                    connection_string = resolved
            except Exception:
                connection_string = None

            # Create session
            now = datetime.now()
            session: Session = {
                "connected": True,
                "instance_type": instance_type,
                "connected_at": now.isoformat(),
                "last_activity": now.isoformat(),
                "timeout_minutes": timeout,
                "connection_string": connection_string,
            }
            session_manager.save(session)

            self._report(
                f"Connected to Rhapsody (instance type: {instance_type}, timeout: {timeout} minutes)",
                {
                    "connected": True,
                    "already_connected": False,
                    "instance_type": instance_type,
                    "timeout_minutes": timeout,
                    "connection_string": connection_string,
                },
            )

        except RhapsodyConnectionError as e:
            raise CliExecutionError(f"Failed to connect to Rhapsody: {e}") from e

    def _get_timeout(self, args: argparse.Namespace) -> int:
        """Get timeout from args, config file, env var, or default.

        Priority: CLI flag > config file > env var > default (5).
        Delegates to ``rhapsody_cli.config.resolve_timeout`` — the chain
        extracted verbatim from this method (agent-UX Task 5).

        Args:
            args: Parsed command-line arguments.

        Returns:
            Timeout in minutes (0 = no timeout).
        """
        config = load_config(SessionManager.SESSION_DIR)
        env_value = os.environ.get("RHAPSODY_CLI_TIMEOUT")
        return resolve_timeout(args.timeout, config, env_value)
