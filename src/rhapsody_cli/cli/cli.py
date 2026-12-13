"""Main CLI entry point: registry-driven root parser (PanGu style)."""

import argparse
import json
import logging
import sys
from typing import Dict, Protocol

from rhapsody_cli.actions.session import ConnectAction, DisconnectAction, DoctorAction, HelpAction, SchemaAction, StatusAction, VersionAction
from rhapsody_cli.actions.transfer import ExportAction, ImportAction
from rhapsody_cli.cli.logging_config import CliLoggingConfigurator
from rhapsody_cli.cli.schema import CommandCatalog
from rhapsody_cli.commands.attribute_command import AttributeCommand
from rhapsody_cli.commands.block_diagram_command import BlockDiagramCommand
from rhapsody_cli.commands.class_command import ClassCommand
from rhapsody_cli.commands.codegen_command import CodegenCommand
from rhapsody_cli.commands.config_command import ConfigCommand
from rhapsody_cli.commands.demo_command import DemoCommand
from rhapsody_cli.commands.diagram_command import DiagramCommand
from rhapsody_cli.commands.history_command import HistoryCommand
from rhapsody_cli.commands.model_command import ModelCommand
from rhapsody_cli.commands.operation_command import OperationCommand
from rhapsody_cli.commands.package_command import PackageCommand
from rhapsody_cli.commands.port_command import PortCommand
from rhapsody_cli.commands.project_command import ProjectCommand
from rhapsody_cli.commands.report_command import ReportCommand
from rhapsody_cli.commands.requirement_command import RequirementCommand
from rhapsody_cli.commands.sequence_diagram_command import SequenceDiagramCommand
from rhapsody_cli.exceptions import CliExecutionError


class CliEntry(Protocol):
    """A top-level CLI command: registers a subparser and runs from the namespace."""

    def register(self, subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Create this entry's subparser under the root subparsers action."""
        ...

    def run(self, namespace: argparse.Namespace) -> None:
        """Execute this entry using values from the parsed namespace."""
        ...


def build_registry() -> Dict[str, CliEntry]:
    """Build the top-level command registry (name -> entry instance)."""
    registry: Dict[str, CliEntry] = {
        "connect": ConnectAction(),
        "disconnect": DisconnectAction(),
        "status": StatusAction(),
        "version": VersionAction(),
        "config": ConfigCommand(),
        "help": HelpAction(),
        "schema": SchemaAction(),
        "doctor": DoctorAction(),
        "export": ExportAction(),
        "import": ImportAction(),
        "class": ClassCommand(),
        "attribute": AttributeCommand(),
        "operation": OperationCommand(),
        "package": PackageCommand(),
        "port": PortCommand(),
        "codegen": CodegenCommand(),
        "model": ModelCommand(),
        "project": ProjectCommand(),
        "report": ReportCommand(),
        "requirement": RequirementCommand(),
        "history": HistoryCommand(),
        "diagram": DiagramCommand(),
        "sequence-diagram": SequenceDiagramCommand(),
        "block-diagram": BlockDiagramCommand(),
        "demo": DemoCommand(),
    }
    HelpAction.command_registry = registry
    return registry


class RootParserBuilder:
    """CLI infrastructure for enable_trailing_global_flags."""

    @staticmethod
    def enable_trailing_global_flags(parser: argparse.ArgumentParser) -> None:
        """Install the global flags on every subparser beneath ``parser``.

        argparse only accepts options that belong to the parser handling the
        current token, so a flag placed after a command would otherwise be an
        unknown argument. ``default=argparse.SUPPRESS`` is essential: when the
        flag is absent in the trailing position, the subparser must not reset a
        value that the root parser already read in the leading position.
        """
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                for sub_parser in action.choices.values():
                    sub_parser.add_argument("--format", choices=["table", "json", "csv"], default=argparse.SUPPRESS, help="Output format (global; before or after the command)")
                    sub_parser.add_argument("-v", "--verbose", action="store_true", default=argparse.SUPPRESS, help="Enable debug logging")
                    RootParserBuilder.enable_trailing_global_flags(sub_parser)


def build_root_parser(commands: Dict[str, CliEntry]) -> argparse.ArgumentParser:
    """Build the root parser with global flags and every registered command.

    Args:
        commands: The command registry from build_registry().

    Returns:
        The fully wired root ArgumentParser. Every subparser carries a
        ``set_defaults(entry=...)`` pointing at its registry entry, so the
        parsed namespace selects the dispatcher.
    """
    parser = argparse.ArgumentParser(prog="rhapsody-cli", description="Rhapsody CLI")
    parser.add_argument("--format", choices=["table", "json", "csv"], default="table", help="Output format (global; before or after the command)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")
    subparsers = parser.add_subparsers(dest="command", required=True, metavar="<command>")
    for entry in commands.values():
        entry.register(subparsers)
    for name, sub_parser in subparsers.choices.items():
        sub_parser.set_defaults(entry=commands[name])
    RootParserBuilder.enable_trailing_global_flags(parser)
    return parser


CommandCatalog.parser_factory = build_root_parser


class CliErrorEnvelope:
    """CLI infrastructure for emit."""

    @staticmethod
    def emit(category: str, message: str, hint: str) -> None:
        """Write the failure envelope as one JSON object on stderr.

        Result data stays on stdout; the envelope never mixes with it.
        """
        envelope = {"ok": False, "error": {"category": category, "message": message, "hint": hint}}
        print(json.dumps(envelope, default=str), file=sys.stderr)


def main() -> None:
    """Main CLI entry point."""
    logger = logging.getLogger("rhapsody_cli")
    root_parser = build_root_parser(build_registry())
    namespace = root_parser.parse_args()
    CliLoggingConfigurator(verbose=namespace.verbose).configure()
    try:
        namespace.entry.run(namespace)
    except KeyboardInterrupt:
        # NOTE: Terminal feedback for interactive Ctrl+C; print() to stdout
        # with a leading newline to clear the ^C echo. Logger would add
        # timestamps/levels that clutter this one-word message.
        print("\nInterrupted")
        sys.exit(130)
    except SystemExit:
        raise
    except CliExecutionError as e:
        # The single legitimate place sys.exit() is called for our own
        # errors: all CLI actions/commands raise CliExecutionError instead
        # of calling sys.exit() directly.
        if namespace.format == "json":
            CliErrorEnvelope.emit(e.category, str(e), e.hint)
        elif e.hint:
            logger.error("%s\nHint: %s", e, e.hint)
        else:
            logger.error("%s", e)
        sys.exit(e.exit_code)
    except Exception as e:
        if namespace.format == "json":
            CliErrorEnvelope.emit("internal", str(e), "")
        else:
            # exc_info=True: this is an unexpected bug, so the stack trace is
            # the diagnostic payload — log it (stderr + file), not just the message.
            logger.exception("Command failed: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
