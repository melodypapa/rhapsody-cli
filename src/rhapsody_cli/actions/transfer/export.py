"""Root ``export`` command — exports a package to a YAML file.

SWR_XCH_001: Import/Export CLI Actions
"""

import argparse
import sys
from pathlib import Path

from rhapsody_cli.actions.abstract_action import RootCommandAction
from rhapsody_cli.actions.package.base import AbstractPackageAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.exporter import RhapsodyExporter
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ExportAction(RootCommandAction, AbstractPackageAction):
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
        if not to_stdout and Path(args.file).exists() and not getattr(args, "force", False):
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
            package = self._get_active_root() if not args.path else self._resolve_and_validate_package(args.path)
            exporter = RhapsodyExporter(app=app)
            data = exporter.export(package)
            document_format = getattr(args, "file_format", None)
            if document_format not in ("yaml", "json"):
                document_format = None
            yaml_io = RhapsodyYaml()
            if to_stdout:
                # Stdout carries the exchange document only; the summary would corrupt it.
                sys.stdout.write(yaml_io.dumps(data) if document_format is None else yaml_io.dumps(data, document_format))
                self.logger.info("Exported package to stdout")
                return
            if document_format is None:
                yaml_io.write(args.file, data)
            else:
                yaml_io.write(args.file, data, document_format)
            stats = exporter.exchange_stats
            if stats is None:  # export() always assigns; guard keeps the payload shape stable
                stats = {"elements": 0, "skipped": []}
            payload = {
                "file": args.file,
                "scope_path": args.path if args.path else "(project root)",
                "elements": stats["elements"],
                "skipped": stats["skipped"],
            }
            self.output_format = getattr(args, "format", "table")
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            self.logger.info("Exported package to %s", args.file)
        except RhapsodyConnectionError as e:
            self._handle_connection_error(e, "export package")
        except CliExecutionError:
            raise
        except Exception as e:
            self._handle_execution_error(e, "export package")
