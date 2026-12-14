"""Tests for the registry-driven root CLI dispatcher (rhapsody_cli.cli.cli)."""

import argparse
from typing import List
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.cli.cli import build_registry, build_root_parser, main
from rhapsody_cli.exceptions import CliExecutionError


def test_registry_covers_all_commands() -> None:
    commands = build_registry()
    assert set(commands) == {
        "connect",
        "disconnect",
        "status",
        "version",
        "config",
        "doctor",
        "export",
        "help",
        "schema",
        "import",
        "codegen",
        "model",
        "class",
        "attribute",
        "operation",
        "package",
        "port",
        "project",
        "report",
        "requirement",
        "history",
        "diagram",
        "sequence-diagram",
        "block-diagram",
        "demo",
    }


def test_root_parser_registers_every_command() -> None:
    parser = build_root_parser(build_registry())
    subparsers = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    assert set(subparsers.choices) == set(build_registry())


def test_global_format_default_is_table() -> None:
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["package", "list", "--path", "X"])
    assert namespace.format == "table"
    assert namespace.subcommand == "list"


def test_unknown_command_exits_2(capsys: pytest.CaptureFixture) -> None:
    with patch("sys.argv", ["rhapsody-cli", "bogus"]):
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 2
    assert "invalid choice" in capsys.readouterr().err


def test_missing_command_exits_2(capsys: pytest.CaptureFixture) -> None:
    with patch("sys.argv", ["rhapsody-cli"]):
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 2
    assert "the following arguments are required: <command>" in capsys.readouterr().err


def test_main_runs_selected_entry() -> None:
    entry = MagicMock()
    namespace = MagicMock(subcommand="list", verbose=False, entry=entry)
    with patch("sys.argv", ["rhapsody-cli", "package", "list"]):
        with patch("rhapsody_cli.cli.cli.build_registry") as mock_registry:
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                mock_parser = MagicMock()
                mock_parser.parse_args.return_value = namespace
                mock_build.return_value = mock_parser
                mock_registry.return_value = {"package": entry}
                with patch("rhapsody_cli.cli.cli.CliLoggingConfigurator") as mock_log:
                    main()
    entry.run.assert_called_once_with(namespace)
    mock_log.return_value.configure.assert_called_once()


def test_main_cli_execution_error_uses_exit_code() -> None:
    entry = MagicMock()
    entry.run.side_effect = CliExecutionError("boom", exit_code=3)
    with patch("sys.argv", ["rhapsody-cli", "package", "list"]):
        with patch("rhapsody_cli.cli.cli.build_registry", return_value={"package": entry}):
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                mock_parser = MagicMock()
                mock_parser.parse_args.return_value = MagicMock(verbose=False, entry=entry)
                mock_build.return_value = mock_parser
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 3


def test_main_keyboard_interrupt_exits_130() -> None:
    entry = MagicMock()
    entry.run.side_effect = KeyboardInterrupt
    with patch("sys.argv", ["rhapsody-cli", "package", "list"]):
        with patch("rhapsody_cli.cli.cli.build_registry", return_value={"package": entry}):
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                mock_parser = MagicMock()
                mock_parser.parse_args.return_value = MagicMock(verbose=False, entry=entry)
                mock_build.return_value = mock_parser
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 130


def test_main_generic_exception_exits_1() -> None:
    entry = MagicMock()
    entry.run.side_effect = RuntimeError("kaboom")
    with patch("sys.argv", ["rhapsody-cli", "package", "list"]):
        with patch("rhapsody_cli.cli.cli.build_registry", return_value={"package": entry}):
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                mock_parser = MagicMock()
                mock_parser.parse_args.return_value = MagicMock(verbose=False, entry=entry)
                mock_build.return_value = mock_parser
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 1


def test_table_mode_error_logs_hint(capsys: pytest.CaptureFixture) -> None:
    """Non-json formats surface the actionable hint, not just the message."""
    entry = MagicMock()
    entry.run.side_effect = CliExecutionError("boom", exit_code=4, category="validation", hint="check args")
    namespace = MagicMock(format="table", verbose=False, entry=entry)
    with patch("sys.argv", ["rhapsody-cli", "demo"]):
        with patch("rhapsody_cli.cli.cli.build_registry", return_value={"demo": entry}):
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                parser = MagicMock()
                parser.parse_args.return_value = namespace
                mock_build.return_value = parser
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 4
    err = capsys.readouterr().err
    assert "boom" in err
    assert "Hint: check args" in err
    assert '"ok"' not in err  # no JSON envelope in table mode


def test_table_mode_error_without_hint_keeps_message_only(capsys: pytest.CaptureFixture) -> None:
    """Errors with no hint log the bare message (no dangling 'Hint:' line)."""
    entry = MagicMock()
    entry.run.side_effect = CliExecutionError("boom", exit_code=4)
    namespace = MagicMock(format="table", verbose=False, entry=entry)
    with patch("sys.argv", ["rhapsody-cli", "demo"]):
        with patch("rhapsody_cli.cli.cli.build_registry", return_value={"demo": entry}):
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                parser = MagicMock()
                parser.parse_args.return_value = namespace
                mock_build.return_value = parser
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 4
    err = capsys.readouterr().err
    assert "boom" in err
    assert "Hint:" not in err


def test_generic_exception_logs_traceback(capsys: pytest.CaptureFixture) -> None:
    """Unexpected crashes record the stack trace, not just the message."""
    entry = MagicMock()
    entry.run.side_effect = RuntimeError("kaboom")
    namespace = MagicMock(format="table", verbose=False, entry=entry)
    with patch("sys.argv", ["rhapsody-cli", "demo"]):
        with patch("rhapsody_cli.cli.cli.build_registry", return_value={"demo": entry}):
            with patch("rhapsody_cli.cli.cli.build_root_parser") as mock_build:
                parser = MagicMock()
                parser.parse_args.return_value = namespace
                mock_build.return_value = parser
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 1
    assert "Traceback (most recent call last)" in capsys.readouterr().err


def test_global_format_before_group_is_accepted() -> None:
    """--format as a root flag works in the leading position (consolidated)."""
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["--format", "json", "package", "list", "--path", "X"])
    assert namespace.format == "json"


def test_format_after_root_command_is_accepted() -> None:
    """The preferred grammar is ``command [subcommand] [options]``."""
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["status", "--format", "json"])
    assert namespace.format == "json"
    assert namespace.command == "status"


def test_format_after_subcommand_is_accepted() -> None:
    """--format after a group's subcommand is no longer an unknown option."""
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["package", "list", "--path", "X", "--format", "json"])
    assert namespace.format == "json"
    assert namespace.subcommand == "list"


def test_verbose_after_root_command_is_accepted() -> None:
    """``rhapsody-cli status -v`` is the supported form."""
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["status", "-v"])
    assert namespace.verbose is True


def test_verbose_long_flag_after_subcommand_is_accepted() -> None:
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["project", "list", "--verbose"])
    assert namespace.verbose is True


def test_verbose_after_group_before_subcommand_is_accepted() -> None:
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["project", "-v", "list"])
    assert namespace.verbose is True


def test_global_verbose_flag_propagates() -> None:
    """The legacy leading form keeps working for backwards compatibility."""
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["-v", "project", "list"])
    assert namespace.verbose is True


def test_every_command_and_subcommand_accepts_global_flags() -> None:
    """No command may opt out of --format/-v in the trailing position."""
    parser = build_root_parser(build_registry())
    pending: List[argparse.ArgumentParser] = [parser]
    visited: List[str] = []
    while pending:
        current = pending.pop()
        options = {option for action in current._actions for option in action.option_strings}
        assert "--format" in options, f"{current.prog} is missing --format"
        assert "-v" in options and "--verbose" in options, f"{current.prog} is missing -v/--verbose"
        visited.append(current.prog)
        for action in current._actions:
            if isinstance(action, argparse._SubParsersAction):
                pending.extend(action.choices.values())
    assert len(visited) > 60


def test_import_mode_defaults_to_merge() -> None:
    """The import command defaults to merge mode (spec §2)."""
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["import", "--file", "model.yaml"])
    assert namespace.mode == "merge"


def test_import_mode_apply_is_explicit() -> None:
    parser = build_root_parser(build_registry())
    namespace = parser.parse_args(["import", "--file", "model.yaml", "--mode", "apply"])
    assert namespace.mode == "apply"


def test_main_module_reexports_the_entry_point() -> None:
    """cli.main exists so `python -m rhapsody_cli` resolves the entry point."""
    import rhapsody_cli.cli.main as cli_main

    assert callable(cli_main.main)
