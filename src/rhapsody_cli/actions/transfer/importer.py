"""Root ``import`` command — imports a YAML file into a package.

SWR_XCH_001: Import/Export CLI Actions
"""

import argparse
import sys
from typing import Dict, List, cast

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.actions.package.base import AbstractPackageAction
from rhapsody_cli.actions.support import confirm_or_dry_run
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.importer import RhapsodyImporter
from rhapsody_cli.exchange.validation import validate_document
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ImportAction(RootCommandAction, AbstractPackageAction):
    """Action for the root ``import`` command — imports a YAML file into a package."""

    def __init__(self) -> None:
        super().__init__(command_id="import")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'import' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Import a YAML file into a package")
        self.add_path_argument(parser, required=False, help_text="Path to target package (defaults to root)")
        parser.add_argument("--file", required=True, help="Input YAML/JSON file path (use '-' for stdin; format inferred from the extension)")
        parser.add_argument("--file-format", choices=["yaml", "json"], help="Exchange file format (default: inferred from --file extension)")
        parser.add_argument("--dry-run", action="store_true", help="Validate the YAML and summarize without importing")
        parser.add_argument("--no-save", action="store_true", help="Import without saving the project")
        parser.add_argument("--strict", action="store_true", help="Fail when any reference cannot be resolved")
        parser.add_argument("--yes", action="store_true", help="Proceed without confirmation prompt")

    def execute(self, args: argparse.Namespace) -> None:
        """Import the given YAML file into the resolved package, then save.

        Result output is plain text by default; explicit --format json/csv is
        preserved for scripts.
        """
        super().execute(args)
        try:
            app = self._connect_app()
            # With no --path the importer targets the project root, which is an
            # IRPProject rather than an IRPPackage. The importer supports both.
            package = self._get_active_root() if not args.path else self._resolve_and_validate_package(args.path)
            document_format = getattr(args, "file_format", None)
            if document_format not in ("yaml", "json"):
                document_format = None
            yaml_io = RhapsodyYaml()
            if args.file == "-":
                text = sys.stdin.read()
                data = yaml_io.loads(text) if document_format is None else yaml_io.loads(text, "<stdin>", document_format)
            else:
                data = yaml_io.read(args.file) if document_format is None else yaml_io.read(args.file, document_format)
            # Reject a malformed document before anything is created; the same
            # walk yields the per-type counts --dry-run reports.
            elements_by_type = validate_document(data)
            target_path = args.path if args.path else "(project root)"
            requested_format = getattr(args, "format", "table")
            self.output_format = "plain" if requested_format == "table" else requested_format
            if getattr(args, "dry_run", False):
                payload = {
                    "dry_run": True,
                    "file": args.file,
                    "target_path": target_path,
                    "total": sum(elements_by_type.values()),
                    "elements_by_type": elements_by_type,
                }
                self._print_formatted_output(payload, ["Type", "Count"], [[t, str(c)] for t, c in elements_by_type.items()])
                return
            confirm_or_dry_run(args, f"import '{args.file}' into package")
            importer = RhapsodyImporter(app=app)
            # No undo transaction here: Rhapsody 10.03 faults endUndoTransaction
            # with -2147221498 when an import creates nothing (e.g. re-importing
            # the same package), so the transaction wrapper is not reliable.
            stats = importer.import_template(data, package)
            saved = False
            if not getattr(args, "no_save", False):
                app.save_all()
                saved = True
            payload = {
                "file": args.file,
                "target_path": target_path,
                "created": stats["created"],
                "found": stats["found"],
                "skipped": stats["skipped"],
                "warnings": stats["warnings"],
                "unresolved": stats.get("unresolved", []),
                "saved": saved,
            }
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            unresolved = cast(List[Dict[str, object]], stats.get("unresolved", []))
            if getattr(args, "strict", False) and unresolved:
                raise CliExecutionError(
                    f"{len(unresolved)} unresolved reference(s) during import",
                    exit_code=1,
                    category="validation",
                    hint="Fix the references in the YAML (or drop --strict); see the 'unresolved' list.",
                )
            self.logger.info("Imported %s into package", args.file)
        except RhapsodyConnectionError as e:
            self._handle_connection_error(e, "import package")
        except CliExecutionError:
            raise
        except Exception as e:
            self._handle_execution_error(e, "import package")
