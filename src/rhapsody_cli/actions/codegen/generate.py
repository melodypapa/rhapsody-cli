"""`codegen generate` — run code generation (agent-UX Task 8)."""

import argparse
from typing import Any, Dict

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction


class CodegenGenerateAction(SessionAwareAction, ElementManagementAction):
    """Action for `rhapsody-cli codegen generate` — run code generation."""

    _PLANNED_ALL = "generate_entire_project()"
    _PLANNED_ELEMENTS = "generate_elements(<collection>)"

    def __init__(self) -> None:
        super().__init__(command_id="generate")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'generate' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Generate code for the project or an element")
        parser.add_argument("--scope", default=None, help="'element' path to generate one element (default: whole project)")
        parser.add_argument("--dry-run", action="store_true", help="Print the planned COM call without generating")

    def execute(self, args: argparse.Namespace) -> None:
        """Run code generation, or print the plan under --dry-run."""
        super().execute(args)  # session gate
        self.output_format = args.format
        app = self._connect_app()
        planned = CodegenGenerateAction._PLANNED_ELEMENTS if args.scope else CodegenGenerateAction._PLANNED_ALL
        if args.dry_run:
            self._report({"planned": planned})
            return
        if args.scope:
            element = self._resolve_container_or_element(self._get_active_root(), args.scope, resolve_element=True, operation="resolve codegen scope")
            collection = app.create_new_collection()
            collection.add_item(element)
            app.generate_elements(collection)
        else:
            app.generate_entire_project()

    def _report(self, payload: Dict[str, Any]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
