"""Root ``export`` command — exports a package to a YAML file.

SWR_XCH_001: Import/Export CLI Actions
"""

import argparse
import sys
from pathlib import Path
from typing import Dict

from rhapsody_cli.actions.abstract_action import ElementManagementAction, RootCommandAction, SessionAwareAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.exporter import ExchangeStats, RhapsodyExporter
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ExportAction(RootCommandAction, SessionAwareAction, ElementManagementAction):
    """Action for the root ``export`` command — exports a package to a YAML file."""

    def __init__(self) -> None:
        super().__init__(command_id="export")

    def _connect_app(self) -> RhapsodyApplication:
        """Connect attach-only: export is read-only and must never launch Rhapsody.

        The shared default launches a full visible instance whenever attach
        fails — the "window flash" — and a freshly launched instance has no
        project open, so the export would fail anyway. Attaching only turns
        that into a fast, clear connection error; ``rhapsody connect`` is the
        explicit way to launch.
        """
        if self._app is None:
            self._app = RhapsodyApplication.connect(attach_only=True)
        return self._app

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'export' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Export a package to a YAML file")
        self.add_path_argument(parser, required=False, help_text="Path to package (defaults to root)")
        parser.add_argument("--file", required=True, help="Output YAML/JSON file path (use '-' for stdout; format inferred from the extension)")
        parser.add_argument("--file-format", choices=["yaml", "json"], help="Exchange file format (default: inferred from --file extension)")
        parser.add_argument("--force", action="store_true", help="Overwrite an existing file")

    def execute(self, args: argparse.Namespace) -> None:
        """Export the resolved package to the given YAML file."""
        super().execute(args)
        to_stdout = args.file == "-"
        if not to_stdout and Path(args.file).exists() and not args.force:
            raise CliExecutionError(
                f"Output file already exists: {args.file}",
                exit_code=2,
                category="validation",
                hint="Re-run with --force to overwrite.",
            )
        try:
            app = self._connect_app()
            # With no --path the export targets the project root, which is an
            # IRPProject rather than an IRPPackage (parity with import).
            root = self._get_active_root()
            package = root if not args.path else self.resolve_and_validate_meta_class(root, args.path, "Package", operation=f"resolve package path '{args.path}'")
            exporter = RhapsodyExporter(app=app)
            data = exporter.export(package)
            yaml_io = RhapsodyYaml()
            if to_stdout:
                # Stdout carries the exchange document only; the summary would corrupt it.
                # dumps() normalizes the raw --file-format; unrecognizable → YAML.
                sys.stdout.write(yaml_io.dumps(data, args.file_format))
                self.logger.info("Exported package to stdout")
                return
            # write() normalizes the raw --file-format; unrecognizable → infer
            # from the extension.
            yaml_io.write(args.file, data, args.file_format)
            stats = exporter.exchange_stats
            if stats is None:  # export() always assigns; guard keeps the payload shape stable
                stats = {"elements": 0, "skipped": []}
            payload = {
                "file": args.file,
                "scope_path": args.path if args.path else "(project root)",
                "elements": stats["elements"],
                "skipped": stats["skipped"],
            }
            # Global --format (registered with a default, so always present).
            self.output_format = args.format
            self._print_export_result(payload, stats)
            self.logger.info(
                "Exported %d elements to %s (%d skipped)",
                stats["elements"],
                "stdout" if to_stdout else args.file,
                len(stats["skipped"]),
            )
        except RhapsodyConnectionError as e:
            self._handle_connection_error(e, "export package")
        except CliExecutionError:
            raise
        except Exception as e:
            self._handle_execution_error(e, "export package")

    def _print_export_result(self, payload: Dict[str, object], stats: ExchangeStats) -> None:
        """Readable grouped export result for text formats; json/csv keep the payload."""
        if self.output_format in ("json", "csv"):
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            return
        skipped = stats["skipped"]
        counts = {"elements": stats["elements"], "skipped": len(skipped)}
        self._print_formatted_output(counts, ["Count", "Value"], [[key, str(value)] for key, value in counts.items()])
        if skipped:
            print("Skipped elements:")
            for entry in skipped:
                print(f"  - {entry.get('meta_class')} '{entry.get('name')}': {entry.get('error')}")
