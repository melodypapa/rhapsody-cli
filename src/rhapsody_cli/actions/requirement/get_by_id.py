"""`requirement get-by-id` — look up requirements by identifier (Task 11a)."""

import argparse
from typing import Dict, List

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class RequirementGetByIdAction(SessionAwareAction):
    """Action for `rhapsody-cli requirement get-by-id`."""

    def __init__(self) -> None:
        super().__init__(command_id="get-by-id")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'get-by-id' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Find requirements by ID")
        parser.add_argument("requirement_id", help="Requirement identifier to look up")
        parser.add_argument("--first", action="store_true", help="Return only the first match")

    def execute(self, args: argparse.Namespace) -> None:
        """Look up the requirements and render {name, meta_class, guid} rows."""
        super().execute(args)  # session gate
        self.output_format = args.format
        project = self._get_active_project()
        results = project.get_requirements_by_id(args.requirement_id, 1 if args.first else 0)

        payload: List[Dict[str, str]] = []
        rows: List[List[str]] = []
        for element in results:
            wrapped = IRPModelElement.wrap(element)
            if wrapped is None:
                continue
            payload.append({"name": wrapped.name, "meta_class": wrapped.meta_class, "guid": wrapped.guid})
            rows.append([wrapped.name, wrapped.meta_class, wrapped.guid])
        self._print_formatted_output(payload, ["Name", "MetaClass", "GUID"], rows)
