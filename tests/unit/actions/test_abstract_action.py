"""Tests for AbstractAction and its subclasses' shared helpers."""

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, List, Optional, cast
from unittest.mock import MagicMock, Mock, patch

import pytest

from rhapsody_cli.actions.abstract_action import (
    ElementManagementAction,
    RhapsodyContextAction,
    RootCommandAction,
    SessionAwareAction,
)
from rhapsody_cli.cli.path_resolver import PathResolver, PathResolverError
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class TestElementManagementActionAddPathArgument:
    """Test the shared --path argument registration helper."""

    def test_add_path_argument_default_none_optional(self) -> None:
        """Optional --path should default to None when omitted."""
        parser = argparse.ArgumentParser()
        ElementManagementAction.add_path_argument(parser)

        args = parser.parse_args([])

        assert args.path is None

    def test_add_path_argument_required_raises_without_flag(self) -> None:
        """Required --path should make argparse exit if the flag is missing."""
        parser = argparse.ArgumentParser()
        ElementManagementAction.add_path_argument(parser, required=True)

        with pytest.raises(SystemExit):
            parser.parse_args([])

    def test_add_path_argument_accepts_separator_path(self) -> None:
        """--path should accept paths with '/' separators."""
        parser = argparse.ArgumentParser()
        ElementManagementAction.add_path_argument(parser)

        args = parser.parse_args(["--path", "pkg/sub/Class"])

        assert args.path == "pkg/sub/Class"

    def test_add_path_argument_help_text_mentions_separators(self) -> None:
        """The default help text should mention path separators for discoverability."""
        parser = argparse.ArgumentParser()
        ElementManagementAction.add_path_argument(parser)

        help_text = parser.format_help()

        assert "/" in help_text


class TestElementManagementActionAddRecursiveArgument:
    """Test the shared --recursive argument registration helper."""

    def test_add_recursive_argument_defaults_false(self) -> None:
        """--recursive should default to False when omitted."""
        parser = argparse.ArgumentParser()
        ElementManagementAction.add_recursive_argument(parser, help_text="any help")

        args = parser.parse_args([])

        assert args.recursive is False

    def test_add_recursive_argument_sets_true_when_passed(self) -> None:
        """--recursive should parse as True when the flag is supplied."""
        parser = argparse.ArgumentParser()
        ElementManagementAction.add_recursive_argument(parser, help_text="any help")

        args = parser.parse_args(["--recursive"])

        assert args.recursive is True


class _FakeElementAction(ElementManagementAction):
    """Minimal concrete subclass for testing base-class helpers in isolation."""

    def init_arguments(self, sub_parser: Any) -> None:  # pragma: no cover - not exercised
        """Unused: test scaffold only."""

    def execute(self, args: argparse.Namespace) -> None:  # pragma: no cover - not exercised
        """Unused: test scaffold only."""


class TestElementManagementActionGetActiveRoot:
    """Test the _get_active_root() helper."""

    def test_get_active_root_returns_root_of_active_project(self) -> None:
        """_get_active_root() returns the active project, which is the model root (no separate getRoot in the Java API)."""
        action = _FakeElementAction(command_id="fake")
        fake_project = Mock(name="project")
        # Bypass the real _get_active_project (which hits RhapsodyContext).
        action._get_active_project = lambda: fake_project  # type: ignore[method-assign]

        result = action._get_active_root()

        assert result is fake_project


class TestElementManagementActionGetActiveProject:
    """Test the _get_active_project() helper's connection wiring."""

    def test_get_active_project_uses_connect_app_and_stores_project(self) -> None:
        """_get_active_project() should call _connect_app().active_project() and cache the result."""
        action = _FakeElementAction(command_id="fake")
        fake_project = Mock(name="project")
        fake_app = MagicMock(name="FakeApplication")
        fake_app.active_project.return_value = fake_project
        action._connect_app = lambda: fake_app  # type: ignore[method-assign]

        result = action._get_active_project()

        assert result is fake_project
        assert action._project is fake_project

    def test_get_active_project_raises_cli_error_when_no_project_is_active(self) -> None:
        action = _FakeElementAction(command_id="fake")
        fake_app = MagicMock(name="FakeApplication")
        fake_app.active_project.return_value = None
        action._connect_app = lambda: fake_app  # type: ignore[method-assign]

        with pytest.raises(CliExecutionError, match="No active project is open"):
            action._get_active_project()

    def test_get_active_project_propagates_connection_error(self) -> None:
        """RhapsodyConnectionError from _connect_app() should surface as CliExecutionError."""

        def raise_connection_error() -> None:
            raise RhapsodyConnectionError("no running instance")

        action = _FakeElementAction(command_id="fake")
        action._connect_app = raise_connection_error  # type: ignore[assignment]

        with pytest.raises(CliExecutionError):
            action._get_active_project()


class _FakeElement:
    """Minimal stand-in for a wrapped model element with a name and children."""

    def __init__(self, name: str, children: Optional[List["_FakeElement"]] = None) -> None:
        self.name = name
        self._children = children or []

    def get_nested_elements(self) -> List["_FakeElement"]:
        return self._children


def _make_root_with(*children: _FakeElement) -> _FakeElement:
    """Build a root element with the given named children."""
    return _FakeElement("Root", list(children))


class TestElementManagementActionResolveContainer:
    """Test _resolve_container_or_element() in container mode."""

    def test_resolve_container_returns_container_for_valid_path(self) -> None:
        """Container mode should walk the path and return the matching child."""
        action = _FakeElementAction(command_id="fake")
        pkg = _FakeElement("pkg")
        root = _make_root_with(pkg)

        result = action._resolve_container_or_element(cast(IRPModelElement, root), "pkg", resolve_element=False)

        assert cast(_FakeElement, result) is pkg

    def test_resolve_container_returns_root_for_empty_path(self) -> None:
        """Container mode with empty/None path should return the root itself."""
        action = _FakeElementAction(command_id="fake")
        root = _make_root_with()

        result = action._resolve_container_or_element(cast(IRPModelElement, root), None, resolve_element=False)

        assert cast(_FakeElement, result) is root

    def test_resolve_container_raises_cli_error_on_path_error(self) -> None:
        """PathResolverError should be re-raised as CliExecutionError."""
        action = _FakeElementAction(command_id="fake")
        root = _make_root_with()

        with pytest.raises(CliExecutionError) as exc_info:
            action._resolve_container_or_element(cast(IRPModelElement, root), "missing", resolve_element=False)

        assert exc_info.value.__cause__ is not None
        assert isinstance(exc_info.value.__cause__, PathResolverError)

    def test_resolve_container_raises_cli_error_on_unexpected_exception(self) -> None:
        """Non-PathResolverError exceptions should also surface as CliExecutionError."""
        action = _FakeElementAction(command_id="fake")
        root = _make_root_with()
        original = PathResolver.resolve_container

        def boom(root_arg: object, path: Optional[str]) -> _FakeElement:
            raise RuntimeError("boom")

        PathResolver.resolve_container = staticmethod(boom)  # type: ignore[method-assign,assignment]
        try:
            with pytest.raises(CliExecutionError):
                action._resolve_container_or_element(cast(IRPModelElement, root), "pkg", resolve_element=False)
        finally:
            PathResolver.resolve_container = staticmethod(original)  # type: ignore[method-assign,assignment]


class TestElementManagementActionResolveElement:
    """Test _resolve_container_or_element() in element mode."""

    def test_resolve_element_returns_element_for_valid_path(self) -> None:
        """Element mode should walk the path and return the matching child."""
        action = _FakeElementAction(command_id="fake")
        cls = _FakeElement("MyClass")
        pkg = _FakeElement("pkg", [cls])
        root = _make_root_with(pkg)

        result = action._resolve_container_or_element(cast(IRPModelElement, root), "pkg/MyClass", resolve_element=True)

        assert cast(_FakeElement, result) is cls

    def test_resolve_element_raises_cli_error_on_path_error(self) -> None:
        """PathResolverError should be re-raised as CliExecutionError."""
        action = _FakeElementAction(command_id="fake")
        root = _make_root_with()

        with pytest.raises(CliExecutionError) as exc_info:
            action._resolve_container_or_element(cast(IRPModelElement, root), "missing", resolve_element=True)

        assert isinstance(exc_info.value.__cause__, PathResolverError)

    def test_resolve_element_raises_cli_error_on_unexpected_exception(self) -> None:
        """Non-PathResolverError exceptions should also surface as CliExecutionError."""
        action = _FakeElementAction(command_id="fake")
        root = _make_root_with()
        original = PathResolver.resolve_element

        def boom(root_arg: object, path: str) -> _FakeElement:
            raise RuntimeError("boom")

        PathResolver.resolve_element = staticmethod(boom)  # type: ignore[method-assign,assignment]
        try:
            with pytest.raises(CliExecutionError):
                action._resolve_container_or_element(cast(IRPModelElement, root), "pkg", resolve_element=True)
        finally:
            PathResolver.resolve_element = staticmethod(original)  # type: ignore[method-assign,assignment]


class _FakeContextAction(RhapsodyContextAction):
    """Minimal concrete subclass of RhapsodyContextAction for testing shared helpers."""

    def init_arguments(self, sub_parser: Any) -> None:  # pragma: no cover - not exercised
        """Unused: test scaffold only."""

    def execute(self, args: argparse.Namespace) -> None:  # pragma: no cover - not exercised
        """Unused: test scaffold only."""


class TestRhapsodyContextActionConnectApp:
    """Test the _connect_app() lazily-cached helper on RhapsodyContextAction."""

    def test_connect_app_returns_rhapsody_application_instance(self) -> None:
        """_connect_app() should return a RhapsodyApplication instance."""
        action = _FakeContextAction(command_id="fake")
        fake_app = MagicMock(name="FakeApplication")
        with patch("rhapsody_cli.actions.abstract_action.RhapsodyApplication.connect", return_value=fake_app):
            result = action._connect_app()

        assert result is fake_app

    def test_connect_app_caches_instance_per_action(self) -> None:
        """Repeated calls should reuse the same cached RhapsodyApplication (no repeat connect())."""
        action = _FakeContextAction(command_id="fake")
        fake_app = MagicMock(name="FakeApplication")
        with patch("rhapsody_cli.actions.abstract_action.RhapsodyApplication.connect", return_value=fake_app) as mock_connect:
            first = action._connect_app()
            second = action._connect_app()

        mock_connect.assert_called_once()
        assert first is second


class TestRhapsodyContextActionDefaults:
    """Test the default instance state of a fresh RhapsodyContextAction."""

    def test_new_action_has_no_app_or_project(self) -> None:
        """A freshly constructed action must start with no cached app/project."""
        action = _FakeContextAction(command_id="fake")

        assert action._app is None
        assert action._project is None

    def test_new_action_defaults_output_format_to_table(self) -> None:
        """output_format should default to 'table' until set by AbstractCommand."""
        action = _FakeContextAction(command_id="fake")

        assert action.output_format == "table"


class TestRhapsodyContextActionPrintFormattedOutput:
    """Test the _print_formatted_output() helper."""

    def test_print_formatted_output_json_when_output_format_is_json(self, capsys: pytest.CaptureFixture[str]) -> None:
        """When output_format is 'json', the helper should render data as JSON to stdout."""
        action = _FakeContextAction(command_id="fake")
        action.output_format = "json"

        action._print_formatted_output(data={"a": 1}, headers=["a"], table_rows=[["1"]])

        captured = capsys.readouterr()
        assert '"a"' in captured.out
        assert "1" in captured.out

    def test_print_formatted_output_table_by_default(self, capsys: pytest.CaptureFixture[str]) -> None:
        """By default (non-json), the helper should render a table to stdout."""
        action = _FakeContextAction(command_id="fake")

        action._print_formatted_output(data={}, headers=["Name"], table_rows=[["Foo"]])

        captured = capsys.readouterr()
        assert "Foo" in captured.out
        assert "Name" in captured.out

    def test_print_formatted_output_force_table_skips_json_branch(self, capsys: pytest.CaptureFixture[str]) -> None:
        """force_table=True should keep table output even when format is 'json'."""
        action = _FakeContextAction(command_id="fake")
        action.output_format = "json"

        action._print_formatted_output(data={"a": 1}, headers=["Name"], table_rows=[["Foo"]], force_table=True)

        captured = capsys.readouterr()
        assert "Foo" in captured.out
        assert "Name" in captured.out


class _FakeSessionAction(SessionAwareAction):
    """Minimal concrete subclass of SessionAwareAction for testing."""

    def init_arguments(self, sub_parser: Any) -> None:  # pragma: no cover - not exercised
        """Unused: test scaffold only."""

    def execute(self, args: argparse.Namespace) -> None:
        """Execute with session check (calls super().execute())."""
        super().execute(args)  # This triggers the session check


@pytest.mark.no_session
class TestSessionAwareAction:
    """Tests for SessionAwareAction base class."""

    def test_validate_session_raises_without_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        from rhapsody_cli.session import SessionManager

        monkeypatch.setattr(SessionManager, "SESSION_DIR", tmp_path / ".rhapsody-cli")
        action = _FakeSessionAction(command_id="test")

        with pytest.raises(CliExecutionError, match="Not connected"):
            SessionAwareAction.validate_session(action)

    def test_validate_session_updates_activity_with_valid_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        from rhapsody_cli.session import Session, SessionManager

        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"
        old_time = datetime.now() - timedelta(minutes=5)
        session: Session = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": old_time.isoformat(),
            "last_activity": old_time.isoformat(),
            "timeout_minutes": 10,
        }
        session_file.write_text(json.dumps(session))
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        SessionAwareAction.validate_session(_FakeSessionAction(command_id="test"))

        loaded = json.loads(session_file.read_text())
        last_activity = datetime.fromisoformat(loaded["last_activity"])
        assert (datetime.now() - last_activity).total_seconds() < 1.0

    def test_execute_raises_without_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """SessionAwareAction.execute() raises if no valid session."""
        from rhapsody_cli.session import SessionManager

        # Ensure no session exists
        monkeypatch.setattr(SessionManager, "SESSION_DIR", tmp_path / ".rhapsody-cli")

        action = _FakeSessionAction(command_id="test")
        args = argparse.Namespace()

        with pytest.raises(CliExecutionError, match="Not connected"):
            action.execute(args)

    def test_execute_updates_activity_with_valid_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """SessionAwareAction.execute() updates last_activity for valid session."""
        from rhapsody_cli.session import Session, SessionManager

        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        old_time = datetime.now() - timedelta(minutes=5)
        session: Session = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": old_time.isoformat(),
            "last_activity": old_time.isoformat(),
            "timeout_minutes": 10,
        }
        session_file.write_text(json.dumps(session))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        executed = False

        class TestAction(SessionAwareAction):
            def __init__(self) -> None:
                super().__init__(command_id="test")

            def init_arguments(self, sub_parser: Any) -> None:
                pass

            def execute(self, args: argparse.Namespace) -> None:
                super().execute(args)
                nonlocal executed
                executed = True

        action = TestAction()
        args = argparse.Namespace()
        action.execute(args)

        assert executed

        # Verify last_activity was updated
        loaded = json.loads(session_file.read_text())
        last_activity = datetime.fromisoformat(loaded["last_activity"])
        now = datetime.now()
        assert (now - last_activity).total_seconds() < 1.0

    def test_execute_raises_on_timed_out_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """SessionAwareAction.execute() raises if session is timed out."""
        from rhapsody_cli.session import Session, SessionManager

        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        old_time = datetime.now() - timedelta(minutes=10)
        session: Session = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": old_time.isoformat(),
            "last_activity": old_time.isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = _FakeSessionAction(command_id="test")
        args = argparse.Namespace()

        with pytest.raises(CliExecutionError, match="Not connected"):
            action.execute(args)


class TestPrintFormattedOutputCsv:
    """The shared output helper must support csv like the per-file copies do."""

    def _action(self, output_format: str) -> RhapsodyContextAction:
        action = RhapsodyContextAction(command_id="probe")
        action.output_format = output_format
        return action

    def test_csv_renders_headers_and_rows(self, capsys: "pytest.CaptureFixture[str]") -> None:
        # Exact csv output (csv.writer \r\n terminator) — distinguishes from the
        # table grid that the pre-csv fallthrough produced.
        self._action("csv")._print_formatted_output({"a": 1}, ["Name"], [["Alpha"]])
        assert capsys.readouterr().out == "Name\r\nAlpha\r\n\n"  # print() adds the final newline

    def test_json_still_renders_payload(self, capsys: "pytest.CaptureFixture[str]") -> None:
        self._action("json")._print_formatted_output({"a": 1}, ["Name"], [["Alpha"]])
        assert '"a"' in capsys.readouterr().out

    def test_table_renders_rows(self, capsys: "pytest.CaptureFixture[str]") -> None:
        self._action("table")._print_formatted_output({"a": 1}, ["Name"], [["Alpha"]])
        assert "Alpha" in capsys.readouterr().out


class TestRootCommandAction:
    """Top-level single commands satisfy the register/run entry protocol."""

    @staticmethod
    def _probe() -> "RootCommandAction":
        class ProbeRootAction(RootCommandAction):
            """Minimal concrete RootCommandAction for protocol testing."""

            def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
                parser = sub_parser.add_parser(self.command_id, help="probe")
                parser.add_argument("--x")

            def execute(self, args: argparse.Namespace) -> None:
                raise AssertionError("execute should only run via run()")

        action = ProbeRootAction(command_id="probe")
        with patch.object(action, "execute"):
            return action

    def test_register_creates_subparser(self) -> None:
        root = argparse.ArgumentParser()
        subparsers = root.add_subparsers()
        self._probe().register(subparsers)
        assert "probe" in subparsers.choices

    def test_run_delegates_to_execute(self) -> None:
        action = self._probe()
        args = argparse.Namespace(format="table", x=1)
        with patch.object(action, "execute") as mock_execute:
            action.run(args)
        mock_execute.assert_called_once_with(args)


class TestRenderOutput:
    """_render_output returns the formatted string; _print_formatted_output prints it."""

    def _action(self, output_format: str) -> RhapsodyContextAction:
        action = RhapsodyContextAction(command_id="probe")
        action.output_format = output_format
        return action

    def test_render_json_returns_payload_string(self) -> None:
        assert self._action("json")._render_output({"a": 1}, ["Name"], [["Alpha"]]) == '{\n  "a": 1\n}'

    def test_render_csv_returns_exact_csv(self) -> None:
        assert self._action("csv")._render_output(["A"], ["Name"], [["Alpha"]]) == "Name\r\nAlpha\r\n"

    def test_render_table_returns_grid(self) -> None:
        out = self._action("table")._render_output(["A"], ["Name"], [["Alpha"]])
        assert "Name" in out and "Alpha" in out

    def test_print_formatted_output_uses_render_output(self, capsys: "pytest.CaptureFixture[str]") -> None:
        self._action("csv")._print_formatted_output(["A"], ["Name"], [["Alpha"]])
        assert capsys.readouterr().out == "Name\r\nAlpha\r\n\n"

    def test_emit_result_json_prints_payload(self, capsys: "pytest.CaptureFixture[str]") -> None:
        self._action("json").emit_result("Created X", {"created": ["X"]})
        assert json.loads(capsys.readouterr().out) == {"created": ["X"]}

    def test_emit_result_csv_prints_rows(self, capsys: "pytest.CaptureFixture[str]") -> None:
        self._action("csv").emit_result("Created X", {"created": 1})
        out = capsys.readouterr().out
        assert "Field,Value" in out and "created,1" in out

    def test_emit_result_table_logs_only(self, capsys: "pytest.CaptureFixture[str]") -> None:
        action = self._action("table")
        with patch.object(action.logger, "info") as mock_info:
            action.emit_result("Created X")
        mock_info.assert_called_once_with("Created X")
        assert capsys.readouterr().out == ""
