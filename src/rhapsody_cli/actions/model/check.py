"""`model check [--wait]` — run checkModel and parse the output window (Task 7).

Snapshot mechanics: ``clear_output_window(title)`` (irp_application.py:822)
→ ``check_model()`` (:466) → ``get_output_window_text()`` (:2169). The line
parse is conservative (``Error:``/``Warning:`` prefixes); unmatched lines go
to ``raw``. Parse reliability of real check output is live-gated (Task 13).
"""

import argparse
from typing import Any, Dict, List

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.exceptions import CliExecutionError


class ModelCheckAction(SessionAwareAction):
    """Action for `rhapsody-cli model check` — a scriptable model-check gate."""

    _WINDOW_TITLE = "0"

    def __init__(self) -> None:
        super().__init__(command_id="check")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'check' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Run the Rhapsody model check and report errors/warnings")
        parser.add_argument("--wait", action="store_true", help="Reserved: wait for completion (checkModel is synchronous today)")

    def execute(self, args: argparse.Namespace) -> None:
        """Clear the output window, run checkModel, parse and report."""
        super().execute(args)  # session gate
        self.output_format = args.format
        app = self._connect_app()
        # Snapshot semantics: clear first so the text we read belongs to this run.
        app.clear_output_window(ModelCheckAction._WINDOW_TITLE)
        app.check_model()
        text: str = app.get_output_window_text() or ""

        errors: List[str] = []
        warnings: List[str] = []
        raw: List[str] = []
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("Error:"):
                errors.append(stripped)
            elif stripped.startswith("Warning:"):
                warnings.append(stripped)
            else:
                raw.append(stripped)

        payload: Dict[str, Any] = {"errors": errors, "warnings": warnings, "raw": "\n".join(raw)}
        self.output_format = args.format
        self._print_formatted_output(payload, ["Severity", "Message"], [["Error", e] for e in errors] + [["Warning", w] for w in warnings])

        if errors:
            raise CliExecutionError(
                f"Model check found {len(errors)} error(s)",
                exit_code=1,
                category="validation",
                hint="Fix the reported errors, then re-run 'rhapsody-cli model check'.",
            )
