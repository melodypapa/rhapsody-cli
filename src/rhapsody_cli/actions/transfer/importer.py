"""Root ``import`` command — imports a YAML file into a package.

SWR_XCH_001: Import/Export CLI Actions
"""

import argparse
import sys
from typing import Dict, List, Optional, Tuple, cast

from rhapsody_cli.actions.abstract_action import ElementManagementAction, RootCommandAction, SessionAwareAction
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.document_union import DocumentUnion
from rhapsody_cli.exchange.importer import RhapsodyImporter, _ImportStats
from rhapsody_cli.exchange.validation import ExchangeDocumentValidator
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ImportAction(RootCommandAction, SessionAwareAction, ElementManagementAction):
    """Action for the root ``import`` command — imports a YAML file into a package."""

    def __init__(self) -> None:
        super().__init__(command_id="import")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'import' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Import a YAML file into a package")
        self.add_path_argument(parser, required=False, help_text="Path to target package (defaults to root)")
        parser.add_argument(
            "--file",
            required=True,
            nargs="+",
            action="extend",
            help="Input YAML/JSON file path(s); repeat --file or list several (use '-' once for stdin; format inferred from each extension)",
        )
        parser.add_argument("--file-format", choices=["yaml", "json"], help="Exchange file format (default: inferred from --file extension)")
        parser.add_argument(
            "--mode",
            choices=["apply", "merge"],
            default="merge",
            help="apply: overwrite fields and replace matching diagrams (legacy behavior); merge (default): live wins, YAML fills gaps, diagrams merged additively",
        )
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
            root = self._get_active_root()
            package = root if not args.path else self.resolve_and_validate_meta_class(root, args.path, "Package", operation=f"resolve package path '{args.path}'")
            sources: List[str] = list(args.file)
            if sources.count("-") > 1:
                raise CliExecutionError(
                    "stdin ('-') may appear at most once among --file values",
                    exit_code=2,
                    category="validation",
                )
            yaml_io = RhapsodyYaml()
            documents: List[Tuple[str, Dict[str, object]]] = []
            stdin_text: Optional[str] = None
            for source in sources:
                if source == "-":
                    if stdin_text is None:
                        stdin_text = sys.stdin.read()
                    text = stdin_text
                    data = yaml_io.loads(text, "<stdin>", args.file_format)
                    label = "<stdin>"
                else:
                    # Keep the raw text so validation can report source line numbers.
                    data, text = yaml_io.read_with_source(source, args.file_format)
                    label = source
                # The validator embeds "source:line" in its errors, so no extra
                # source prefix is needed here.
                counts = ExchangeDocumentValidator.validate_document(data, text=text, source=label)
                documents.append((source, data))
                self.logger.info("Reading %s (%d elements)", label, sum(counts.values()))
            union = DocumentUnion()
            data = union.merge(documents)
            if union.conflicts:
                lines = [
                    f"Conflicting definitions for {conflict['context']} field '{conflict['field']}': "
                    f"{conflict['first_source']}={conflict['first_value']!r} vs {conflict['second_source']}={conflict['second_value']!r}"
                    for conflict in union.conflicts
                ]
                raise CliExecutionError(
                    f"{len(lines)} conflicting definition(s) across input files:\n" + "\n".join(lines),
                    exit_code=2,
                    category="validation",
                    hint="Align the conflicting fields across the files (or import them one at a time).",
                )
            # Reject a malformed union before anything is created; the same
            # walk yields the per-type counts --dry-run reports.
            elements_by_type = ExchangeDocumentValidator.validate_document(data)
            self.logger.info(
                "Merged %d document(s): %d element(s) (%d overlap(s) merged, %d conflict(s))",
                len(documents),
                sum(elements_by_type.values()),
                union.overlaps,
                len(union.conflicts),
            )
            target_path = args.path if args.path else "(project root)"
            self.logger.info(
                "Importing %d elements into '%s' (mode: %s)",
                sum(elements_by_type.values()),
                target_path,
                args.mode,
            )
            # Global --format (registered with a default, so always present); a
            # results payload reads badly as a table, so table degrades to plain.
            self.output_format = "plain" if args.format == "table" else args.format
            source_payload: Dict[str, object] = {"file": args.file[0]} if len(args.file) == 1 else {"files": list(args.file)}
            files_label = args.file[0] if len(args.file) == 1 else f"{len(args.file)} files"
            if args.dry_run:
                payload = {
                    "dry_run": True,
                    "mode": args.mode,
                    **source_payload,
                    "target_path": target_path,
                    "total": sum(elements_by_type.values()),
                    "elements_by_type": elements_by_type,
                }
                self._print_formatted_output(payload, ["Type", "Count"], [[t, str(c)] for t, c in elements_by_type.items()])
                return
            ActionSupport.confirm_or_dry_run(args, f"import {files_label} into package")
            importer = RhapsodyImporter(app=app)
            importer.import_mode = args.mode
            # No undo transaction here: Rhapsody 10.03 faults endUndoTransaction
            # with -2147221498 when an import creates nothing (e.g. re-importing
            # the same package), so the transaction wrapper is not reliable.
            stats = importer.import_template(data, package)
            saved = False
            if not args.no_save:
                app.save_all()
                saved = True
            payload = {
                **source_payload,
                "target_path": target_path,
                "mode": args.mode,
                "created": stats["created"],
                "found": stats["found"],
                "skipped": stats["skipped"],
                "warnings": stats["warnings"],
                "unresolved": stats.get("unresolved", []),
                "saved": saved,
            }
            self._print_import_result(payload, stats)
            self.logger.info(
                "Imported %s: created %d, found %d, filled %d, skipped %d",
                files_label,
                stats["created"],
                stats["found"],
                stats["filled"],
                stats["skipped"],
            )
            unresolved = cast(List[Dict[str, object]], stats.get("unresolved", []))
            if args.strict and unresolved:
                raise CliExecutionError(
                    f"{len(unresolved)} unresolved reference(s) during import",
                    exit_code=1,
                    category="validation",
                    hint="Fix the references in the YAML (or drop --strict); see the 'unresolved' list.",
                )
        except RhapsodyConnectionError as e:
            self._handle_connection_error(e, "import package")
        except CliExecutionError:
            raise
        except Exception as e:
            self._handle_execution_error(e, "import package")

    def _print_import_result(self, payload: Dict[str, object], stats: _ImportStats) -> None:
        """Readable grouped result for text formats; json/csv keep the payload.

        Counts table first (``kept = found - filled``, rendered only), then the
        Warnings and Unresolved blocks — each only when non-empty.
        """
        if self.output_format in ("json", "csv"):
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            return
        counts: Dict[str, int] = {
            "created": stats["created"],
            "found": stats["found"],
            "filled": stats["filled"],
            "kept": stats["found"] - stats["filled"],
            "skipped": stats["skipped"],
        }
        self._print_formatted_output(counts, ["Count", "Value"], [[key, str(value)] for key, value in counts.items()])
        warnings = stats["warnings"]
        if warnings:
            print("Warnings:")
            for warning in warnings:
                print(f"  - {warning}")
        unresolved = cast(List[Dict[str, object]], stats.get("unresolved", []))
        if unresolved:
            print("Unresolved references:")
            for item in unresolved:
                print(f"  - {item.get('name')}")
