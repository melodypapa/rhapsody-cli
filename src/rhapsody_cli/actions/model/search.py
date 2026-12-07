"""`model search <text>` — model-wide search via IRPSearchManager (Task 6).

SWR anchor: none yet; introduced by the agent-UX plan. Uses the search API
without ``search_and_show_results`` (which opens a GUI dialog).
"""

import argparse
from typing import Dict, List

from rhapsody_cli.actions.abstract_action import ElementManagementAction, RootCommandAction, SessionAwareAction
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class ModelSearchAction(RootCommandAction, SessionAwareAction, ElementManagementAction):
    """Action for `rhapsody-cli model search` — search the whole model (or a scope)."""

    def __init__(self) -> None:
        super().__init__(command_id="search")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'search' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Search the model for elements matching text")
        parser.add_argument("text", help="Search text")
        parser.add_argument("--scope", default=None, help="Limit the search to this element's subtree (path)")
        parser.add_argument("--type", dest="element_type", default=None, help="Filter by metaClass (e.g. Class, Package)")
        parser.add_argument("--ignore-case", action="store_true", help="Case-insensitive match")

    def execute(self, args: argparse.Namespace) -> None:
        """Run the search and render {name, meta_class, guid} rows."""
        super().execute(args)  # session gate via SessionAwareAction
        self.output_format = args.format
        if not args.text:
            raise CliExecutionError(
                "Search text is required",
                exit_code=2,
                category="validation",
                hint="e.g. rhapsody-cli model search Temp",
            )
        app = self._connect_app()
        manager = app.get_search_manager()
        query = manager.create_search_query()
        query.search_text = args.text
        if args.scope:
            root = self._get_active_root()
            scope_element = self._resolve_container_or_element(root, args.scope, resolve_element=True, operation="resolve search scope")
            query.search_scope_object = scope_element
        if args.element_type:
            query.add_filter_element_type(args.element_type)
        if args.ignore_case:
            query.match_case = 0
        results = manager.search(query)

        rows: List[List[str]] = []
        payload: List[Dict[str, str]] = []
        for element in results:
            # IRPSearchManager.search already returns wrapped model elements;
            # re-wrapping a wrapper would try to read COM properties off it.
            wrapped = element if isinstance(element, IRPModelElement) else IRPModelElement.wrap(element)
            if wrapped is None:
                continue
            payload.append({"name": wrapped.name, "meta_class": wrapped.meta_class, "guid": wrapped.guid})
            rows.append([wrapped.name, wrapped.meta_class, wrapped.guid])
        self._print_formatted_output(payload, ["Name", "MetaClass", "GUID"], rows)
