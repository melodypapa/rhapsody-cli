"""StatusAction — split from session_action.py."""

import argparse
import logging
from datetime import datetime, timedelta
from typing import Any, Dict

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyConnectionError
from rhapsody_cli.session import Session, SessionManager

logger = logging.getLogger(__name__)


class StatusAction(RootCommandAction):
    """Action for `rhapsody-cli status` — show connection status."""

    def __init__(self) -> None:
        super().__init__(command_id="status")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'status' subcommand and its arguments."""
        sub_parser.add_parser(self.command_id, help="Show connection status")

    def _rhapsody_payload(self) -> Dict[str, Any]:
        """Probe the live Rhapsody instance, never raising.

        The probe pre-existed (`connect(attach_only=True)`); failure is
        reported as ``running: false`` because `status` is diagnostic and
        must not fail on a stopped server.
        """
        payload: Dict[str, Any] = {"running": False, "version": None, "active_project": None, "hidden_ui": None}
        try:
            app = RhapsodyApplication.connect(attach_only=True)
            payload["running"] = True
            payload["version"] = app.version()
            active = app.active_project()
            payload["active_project"] = active.name if active is not None else None
            payload["hidden_ui"] = app.is_hidden_ui
        except RhapsodyConnectionError:
            pass
        return payload

    def _print_table(self, session: Session) -> None:
        """The legacy human-readable output, byte-identical."""
        print(f"Connected to Rhapsody (instance type: {session['instance_type']})")

        connected_at = datetime.fromisoformat(session["connected_at"])
        print(f"Connected at: {connected_at.strftime('%Y-%m-%d %H:%M:%S')}")

        last_activity = datetime.fromisoformat(session["last_activity"])
        print(f"Last activity: {last_activity.strftime('%Y-%m-%d %H:%M:%S')}")

        timeout_minutes = session["timeout_minutes"]
        if timeout_minutes == 0:
            print("Timeout: No timeout")
        else:
            elapsed = datetime.now() - last_activity
            remaining = timedelta(minutes=timeout_minutes) - elapsed
            if remaining.total_seconds() > 0:
                print(f"Timeout: {remaining.seconds // 60} minutes remaining")
            else:
                print("Timeout: Session expired")

        try:
            app = RhapsodyApplication.connect(attach_only=True)
            version = app.version()
            print(f"Rhapsody version: {version}")
        except RhapsodyConnectionError:
            print("Warning: Rhapsody not running")

    def execute(self, args: argparse.Namespace) -> None:
        """Show connection status (JSON payload or the legacy table text)."""
        self.output_format = args.format
        session_manager = SessionManager()
        session = session_manager.load()

        if self.output_format == "json":
            payload: Dict[str, Any] = {
                "connected": False,
                "session": None,
                "rhapsody": {"running": False, "version": None, "active_project": None, "hidden_ui": None},
            }
            if session is not None and session_manager.is_valid(session):
                payload["connected"] = True
                payload["session"] = dict(session)
                payload["rhapsody"] = self._rhapsody_payload()
            # NOTE: Result data to stdout (not logger) so it stays safe for piping/redirection.
            print(self._render_output(payload, [], []))
            return

        # Legacy table output, byte-identical.
        if not session:
            print("Not connected")
            return

        if not session_manager.is_valid(session):
            print("Session timed out. Please connect again.")
            return

        self._print_table(session)
