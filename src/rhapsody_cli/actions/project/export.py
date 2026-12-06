"""ProjectExportAction — split from project_action.py."""

import argparse
import sys
from pathlib import Path

from rhapsody_cli.actions.abstract_action import RhapsodyContextAction
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.exporter import RhapsodyExporter
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ProjectExportAction(RhapsodyContextAction):
    """Action for `project export` — exports the active project to a YAML file.

    SWR_XCH_001: Import/Export CLI Actions
    """

    def __init__(self) -> None:
        super().__init__(command_id="export")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        parser = sub_parser.add_parser(self.command_id, help="Export the active project to a YAML/JSON file")
        parser.add_argument("--file", required=True, help="Output YAML/JSON file path (use '-' for stdout; format inferred from the extension)")
        parser.add_argument("--file-format", choices=["yaml", "json"], help="Exchange file format (default: inferred from --file extension)")
        parser.add_argument("--force", action="store_true", help="Overwrite an existing file")

    def execute(self, args: argparse.Namespace) -> None:
        to_stdout = args.file == "-"
        if not to_stdout and Path(args.file).exists() and not getattr(args, "force", False):
            raise CliExecutionError(
                f"Output file already exists: {args.file}",
                exit_code=2,
                category="validation",
                hint="Re-run with --force to overwrite.",
            )
        try:
            project = self._get_active_project()
            app = self._connect_app()
            exporter = RhapsodyExporter(app=app)
            data = exporter.export(project)
            document_format = getattr(args, "file_format", None)
            if document_format not in ("yaml", "json"):
                document_format = None
            yaml_io = RhapsodyYaml()
            if args.file == "-":
                sys.stdout.write(yaml_io.dumps(data) if document_format is None else yaml_io.dumps(data, document_format))
                self.logger.info("Exported project to stdout")
                return
            if document_format is None:
                yaml_io.write(args.file, data)
            else:
                yaml_io.write(args.file, data, document_format)
            self.emit_result(f"Exported project to {args.file}", {"file": args.file})
        except RhapsodyConnectionError as e:
            self._handle_connection_error(e, "export project")
        except CliExecutionError:
            raise
        except Exception as e:
            self._handle_execution_error(e, "export project")
