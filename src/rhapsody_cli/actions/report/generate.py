"""`report generate` — ReporterPLUS report generation (agent-UX Task 11a)."""

import argparse
from typing import Dict

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.support import ActionSupport


class ReportGenerateAction(SessionAwareAction):
    """Action for `rhapsody-cli report generate` — run ReporterPLUS."""

    def __init__(self) -> None:
        super().__init__(command_id="generate")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'generate' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Generate a ReporterPLUS report")
        parser.add_argument("--template", required=True, help="Path to the ReporterPLUS template")
        parser.add_argument("--file", required=True, help="Report file to create")
        parser.add_argument("--doc-type", default="html", help="Output document type (default: html)")
        parser.add_argument("--scope", default=None, help="Package name to report on (default: active project)")
        parser.add_argument("--show", action="store_true", help="Open the report after generation")
        parser.add_argument("--dry-run", action="store_true", help="Print the planned call without generating")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")

    def execute(self, args: argparse.Namespace) -> None:
        """Generate the report, or print the plan under --dry-run."""
        super().execute(args)  # session gate
        self.output_format = args.format
        planned: Dict[str, object] = {
            "planned": "generate_report",
            "scope": args.scope or "<active project>",
            "template": args.template,
            "doc_type": args.doc_type,
            "file": args.file,
            "show": bool(args.show),
        }
        if args.dry_run:
            self._report(planned)
            return
        ActionSupport.confirm_or_dry_run(args, f"generate report {args.file}")
        project = self._get_active_project()
        scope = args.scope or project.name
        show_document = 1 if args.show else 0
        # silent_mode=1 keeps ReporterPLUS from opening modal dialogs in automation.
        project.generate_report(scope, args.template, args.doc_type, args.file, show_document, 1)
        payload: Dict[str, object] = {
            "generated": True,
            "scope": scope,
            "template": args.template,
            "doc_type": args.doc_type,
            "file": args.file,
            "show_document": show_document,
            "silent_mode": 1,
        }
        self._report(payload)

    def _report(self, payload: Dict[str, object]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
