"""ProjectImportAction — split from project_action.py."""

import argparse
import sys
from typing import Dict, List, cast

from rhapsody_cli.actions.abstract_action import RhapsodyContextAction
from rhapsody_cli.actions.support import confirm_or_dry_run
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.importer import RhapsodyImporter
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ProjectImportAction(RhapsodyContextAction):
    """Action for `project import` — imports a YAML file into the active project.

    SWR_XCH_001: Import/Export CLI Actions
    """

    def __init__(self) -> None:
        super().__init__(command_id="import")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        parser = sub_parser.add_parser(self.command_id, help="Import a YAML/JSON file into the active project")
        parser.add_argument("--file", required=True, help="Input YAML/JSON file path (use '-' for stdin; format inferred from the extension)")
        parser.add_argument("--file-format", choices=["yaml", "json"], help="Exchange file format (default: inferred from --file extension)")
        parser.add_argument("--dry-run", action="store_true", help="Validate the YAML and summarize without importing")
        parser.add_argument("--no-save", action="store_true", help="Import without saving the project")
        parser.add_argument("--strict", action="store_true", help="Fail when any reference cannot be resolved")
        parser.add_argument("--yes", action="store_true", help="Proceed without confirmation prompt")

    def execute(self, args: argparse.Namespace) -> None:
        try:
            project = self._get_active_project()
            app = self._connect_app()
            document_format = getattr(args, "file_format", None)
            if document_format not in ("yaml", "json"):
                document_format = None
            yaml_io = RhapsodyYaml()
            if args.file == "-":
                text = sys.stdin.read()
                data = yaml_io.loads(text) if document_format is None else yaml_io.loads(text, "<stdin>", document_format)
            else:
                data = yaml_io.read(args.file) if document_format is None else yaml_io.read(args.file, document_format)
            if getattr(args, "dry_run", False) is True:
                elements_by_type: Dict[str, int] = {}
                for spec in cast(List[Dict[str, object]], data.get("rhapsody-model", [])):
                    spec_type = str(spec.get("type", "?"))
                    elements_by_type[spec_type] = elements_by_type.get(spec_type, 0) + 1
                payload = {
                    "dry_run": True,
                    "file": args.file,
                    "target_path": "(active project)",
                    "total": sum(elements_by_type.values()),
                    "elements_by_type": elements_by_type,
                }
                self.output_format = getattr(args, "format", "table")
                self._print_formatted_output(payload, ["Type", "Count"], [[t, str(c)] for t, c in elements_by_type.items()])
                return
            confirm_or_dry_run(args, f"import '{args.file}' into the active project")
            importer = RhapsodyImporter(app=app)
            app.start_undo_transaction()
            try:
                stats = importer.import_template(data, project)
            finally:
                app.end_undo_transaction()
            saved = False
            if getattr(args, "no_save", False) is not True:
                app.save_all()
                saved = True
            payload = {
                "file": args.file,
                "target_path": "(active project)",
                "created": stats["created"],
                "found": stats["found"],
                "warnings": stats["warnings"],
                "unresolved": stats.get("unresolved", []),
                "saved": saved,
            }
            self.output_format = getattr(args, "format", "table")
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            unresolved = cast(List[Dict[str, object]], stats.get("unresolved", []))
            if getattr(args, "strict", False) is True and unresolved:
                raise CliExecutionError(
                    f"{len(unresolved)} unresolved reference(s) during import",
                    exit_code=1,
                    category="validation",
                    hint="Fix the references in the YAML (or drop --strict); see the 'unresolved' list.",
                )
            self.logger.info("Imported %s into project", args.file)
        except RhapsodyConnectionError as e:
            self._handle_connection_error(e, "import project")
        except CliExecutionError:
            raise
        except Exception as e:
            self._handle_execution_error(e, "import project")
