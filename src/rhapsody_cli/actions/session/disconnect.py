"""DisconnectAction — split from session_action.py."""

import argparse
import logging
from typing import Optional

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyConnectionError
from rhapsody_cli.session import SessionManager

logger = logging.getLogger(__name__)


class DisconnectAction(RootCommandAction):
    """Action for `rhapsody-cli disconnect` — disconnect from Rhapsody."""

    def __init__(self) -> None:
        super().__init__(command_id="disconnect")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'disconnect' subcommand and its arguments."""
        sub_parser.add_parser(self.command_id, help="Disconnect from Rhapsody")

    def execute(self, args: argparse.Namespace) -> None:
        """Disconnect from Rhapsody and clear session."""
        self.output_format = getattr(args, "format", "table")
        session_manager = SessionManager()
        session = session_manager.load()
        instance_type: Optional[str] = session.get("instance_type") if session else None
        closed_rhapsody = False

        if not session:
            if self.output_format == "table":
                logger.info("Not connected")
        else:
            # If instance was launched, quit Rhapsody
            if instance_type == "launched":
                try:
                    app = RhapsodyApplication.connect(attach_only=True)
                    app.quit()
                    closed_rhapsody = True
                    if self.output_format == "table":
                        logger.info("Closed Rhapsody instance")
                except RhapsodyConnectionError:
                    if self.output_format == "table":
                        logger.warning("Could not quit Rhapsody (may already be closed)")

            # Clear session file
            session_manager.clear()
            if self.output_format == "table":
                logger.info("Disconnected from Rhapsody")

        if self.output_format != "table":
            payload = {
                "connected": False,
                "was_connected": session is not None,
                "instance_type": instance_type,
                "closed_rhapsody": closed_rhapsody,
            }
            print(self._render_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()]))
