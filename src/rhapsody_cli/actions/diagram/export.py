"""`diagram export` — EMF export through IRPDiagram (agent-UX Task 11a).

Only EMF output exists in the Java API; raster export is not available.
``--split`` selects ``get_picture_as_divided_metafiles`` (large diagrams are
split by the documented ``firstFileNameZ_X_Y`` convention); the default
``get_pictures_with_image_map`` also fills an image-map collection.
"""

import argparse
from typing import Dict, List

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram


class DiagramExportAction(SessionAwareAction, ElementManagementAction):
    """Action for `rhapsody-cli diagram export`."""

    def __init__(self) -> None:
        super().__init__(command_id="export")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'export' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Export a diagram as EMF")
        parser.add_argument("--file", required=True, help="Base file name for the EMF output")
        parser.add_argument("--path", default=None, help="Path to the diagram element (e.g. Pkg/Diagram)")
        parser.add_argument("--split", action="store_true", help="Split large diagrams into multiple metafiles")
        parser.add_argument("--dry-run", action="store_true", help="Print the planned call without exporting")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")

    def execute(self, args: argparse.Namespace) -> None:
        """Export the diagram, or print the plan under --dry-run."""
        super().execute(args)  # session gate
        self.output_format = args.format
        if not args.path:
            raise CliExecutionError(
                "A diagram path is required",
                exit_code=2,
                category="validation",
                hint="Select one with --path, e.g. --path Pkg/Diagram",
            )
        planned: Dict[str, object] = {"planned": "export_diagram", "file": args.file, "path": args.path, "split": bool(args.split)}
        if args.dry_run:
            self._report(planned)
            return
        ActionSupport.confirm_or_dry_run(args, f"export diagram {args.path} to {args.file}")
        root = self._get_active_root()
        element = self._resolve_container_or_element(root, args.path, resolve_element=True, operation="resolve diagram")
        diagram = IRPDiagram(element._com)
        image_map_entries = 0
        if args.split:
            created = diagram.get_picture_as_divided_metafiles(args.file)
        else:
            image_map = self._connect_app().create_new_collection()
            created = diagram.get_pictures_with_image_map(args.file, image_map)
            image_map_entries = len(image_map)
        files: List[str] = [str(name) for name in created]
        payload: Dict[str, object] = {
            "file": args.file,
            "path": args.path,
            "split": bool(args.split),
            "files": files,
            "image_map_entries": image_map_entries,
        }
        self._report(payload)

    def _report(self, payload: Dict[str, object]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
