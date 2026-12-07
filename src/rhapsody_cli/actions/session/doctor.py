"""DoctorAction — environment diagnostics for rhapsody-cli (agent-UX Task 3)."""

import argparse
import logging
import platform
from typing import Any, Dict, Optional, Tuple

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.session import SessionManager

logger = logging.getLogger(__name__)


class DoctorAction(RootCommandAction):
    """Action for `rhapsody-cli doctor` — environment diagnostics.

    Checks: python, session_file, session_valid, rhapsody_running, version,
    active_project, license_hint — each ``{ok: bool, detail: str}``.
    Exit code 0 when the critical checks pass, 3 otherwise (diagnostics);
    `doctor` must not fail on a stopped Rhapsody — it reports and exits 3.
    """

    def __init__(self) -> None:
        super().__init__(command_id="doctor")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'doctor' subcommand and its arguments."""
        sub_parser.add_parser(self.command_id, help="Run environment diagnostics")

    def _probe(self) -> Tuple[bool, str, Optional[RhapsodyApplication]]:
        """Probe the live Rhapsody instance. Never raises."""
        try:
            app = RhapsodyApplication.connect(attach_only=True)
            return True, "", app
        except RhapsodyConnectionError as e:
            return False, str(e), None

    def execute(self, args: argparse.Namespace) -> None:
        """Run the diagnostic checks, print the report, exit 3 on critical failure."""
        self.output_format = args.format
        checks: Dict[str, Dict[str, Any]] = {}

        checks["python"] = {"ok": True, "detail": platform.python_version()}

        session_manager = SessionManager()
        session_path = session_manager.SESSION_DIR / "session.json"
        checks["session_file"] = {"ok": session_path.exists(), "detail": str(session_path)}

        session = session_manager.load()
        session_valid = session is not None and session_manager.is_valid(session)
        checks["session_valid"] = {
            "ok": session_valid,
            "detail": "valid session" if session_valid else ("no session file" if not session_path.exists() else "session invalid or expired"),
        }

        running, failure_text, app = self._probe()
        checks["rhapsody_running"] = {"ok": running, "detail": "Rhapsody is running" if running else failure_text or "Rhapsody is not running"}

        version: Optional[str] = None
        active_project: Optional[str] = None
        if app is not None:
            version = app.version()
            active = app.active_project()
            active_project = active.name if active is not None else None
        checks["version"] = {"ok": running and bool(version), "detail": version or "n/a (Rhapsody not running)"}
        checks["active_project"] = {"ok": running and active_project is not None, "detail": active_project or "n/a (no open project)"}
        checks["license_hint"] = {
            "ok": running,
            "detail": "no connection failure observed" if running else failure_text or "Rhapsody not running",
        }

        payload = {"checks": checks}
        # NOTE: Report to stdout (safe for piping); the failure (if any) goes through the error funnel.
        print(self._render_output(payload, ["Check", "OK", "Detail"], [[name, str(value["ok"]), value["detail"]] for name, value in checks.items()]))

        critical_failed = [name for name in ("rhapsody_running",) if not checks[name]["ok"]]
        if critical_failed:
            raise CliExecutionError(
                f"Critical checks failed: {', '.join(critical_failed)}",
                exit_code=3,
                category="diagnostics",
                hint="Start Rhapsody and open a project, then re-run 'rhapsody-cli doctor'.",
            )
