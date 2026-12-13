"""`sequence-diagram draw` — build a sequence diagram from one plan document."""

from __future__ import annotations

import json
from contextlib import ExitStack
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.sequence_diagram.draw import SequenceDiagramDrawAction
from rhapsody_cli.exceptions import CliExecutionError


def _args(**overrides: object) -> MagicMock:
    defaults = {"plan": "/plans/seq.json", "path": "Pkg", "dry_run": False, "yes": True, "print_schema": False, "format": "json"}
    defaults.update(overrides)
    return MagicMock(**defaults)


def _plan_document() -> dict[str, object]:
    return {
        "diagram": {"name": "LoginFlow"},
        "lifelines": [
            {"name": "user", "class": "User", "is_actor": True},
            {"name": "controller", "class": "Controller"},
        ],
        "messages": [
            {"kind": "sync", "from": "user", "to": "controller", "operation": "login", "args": "user, pass"},
            {"kind": "reply", "from": "controller", "to": "user", "operation": "login"},
            {"kind": "found", "to": "user"},
        ],
    }


def _package(diagram: MagicMock | None = None) -> MagicMock:
    package = MagicMock()
    package.find_nested_element.return_value = None  # nothing pre-exists
    package.add_sequence_diagram.return_value = diagram if diagram is not None else MagicMock()
    return package


def _patched(action: SequenceDiagramDrawAction, package: MagicMock, document: dict[str, object], errors: list[str] | None = None) -> ExitStack:
    """Patch the action's session plumbing and plan document for one execute call."""
    stack = ExitStack()
    stack.enter_context(patch.object(action, "_connect_app", return_value=MagicMock()))
    stack.enter_context(patch.object(action, "_get_active_root", return_value=MagicMock()))
    stack.enter_context(patch.object(action, "_resolve_container_or_element", return_value=package))
    plan = MagicMock()
    plan.load.return_value = document
    plan.validate_sequence.return_value = errors if errors is not None else []
    stack.enter_context(patch("rhapsody_cli.actions.sequence_diagram.draw.DrawPlanDocument", return_value=plan))
    return stack


def test_print_schema_prints_without_session(capsys: pytest.CaptureFixture) -> None:
    action = SequenceDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root:
        action.execute(_args(print_schema=True))
    get_root.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert payload["properties"]["messages"]["items"]["properties"]["kind"]["enum"] == ["sync", "reply", "found", "lost"]


def test_missing_path_is_a_validation_error() -> None:
    action = SequenceDiagramDrawAction()
    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(_args(path=None))
    assert exc_info.value.exit_code == 2
    assert exc_info.value.category == "validation"


def test_missing_plan_is_a_validation_error() -> None:
    action = SequenceDiagramDrawAction()
    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(_args(plan=None))
    assert exc_info.value.exit_code == 2


def test_print_schema_parses_without_plan() -> None:
    """The parser must accept --print-schema alone: agents fetch the contract before writing a plan."""
    from rhapsody_cli.cli.cli import build_registry, build_root_parser

    namespace = build_root_parser(build_registry()).parse_args(["sequence-diagram", "draw", "--print-schema"])
    action = namespace.entry.get_actions()[0]
    with patch.object(action, "_get_active_root") as get_root:
        action.execute(namespace)
    get_root.assert_not_called()


def test_invalid_plan_fails_before_com() -> None:
    action = SequenceDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.sequence_diagram.draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.validate_sequence.return_value = ["messages[0].kind must be one of sync, reply, found, lost (got 'async')"]
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())
    get_root.assert_not_called()
    assert exc_info.value.exit_code == 2
    assert "messages[0].kind" in str(exc_info.value)


def test_dry_run_reports_plan_without_com(capsys: pytest.CaptureFixture) -> None:
    action = SequenceDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.sequence_diagram.draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.load.return_value = _plan_document()
        plan_cls.return_value.validate_sequence.return_value = []
        action.execute(_args(dry_run=True))
    get_root.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert payload["planned"] == "draw_sequence"
    assert payload["lifelines"] == 2
    assert payload["messages"] == 3


def test_draw_creates_lifelines_and_ordered_messages() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    user, controller = MagicMock(), MagicMock()
    user.get_full_path_name.return_value = "Pkg::User"
    controller.get_full_path_name.return_value = "Pkg::Controller"
    package.find_actor.return_value = user
    package.find_class.return_value = controller
    login = MagicMock()
    controller.find_nested_element.return_value = login
    action = SequenceDiagramDrawAction()

    with _patched(action, package, _plan_document()):
        action.execute(_args())

    package.add_sequence_diagram.assert_called_once_with("LoginFlow")
    package.find_actor.assert_called_once_with("User")
    package.find_class.assert_called_once_with("Controller")
    collaboration.add_classifier_role_by_name.assert_any_call("user", "Pkg::User")
    collaboration.add_classifier_role_by_name.assert_any_call("controller", "Pkg::Controller")
    role = collaboration.add_classifier_role_by_name.return_value
    collaboration.add_message.assert_called_once_with(login, "user, pass", role, role)
    collaboration.add_reply_message.assert_called_once()
    collaboration.add_found_message.assert_called_once_with(role)


def test_draw_resolves_existing_diagram() -> None:
    existing = MagicMock()
    package = _package()
    package.find_nested_element.side_effect = lambda name, meta_class: existing if meta_class == "SequenceDiagram" else None
    action = SequenceDiagramDrawAction()

    with _patched(action, package, _plan_document()):
        action.execute(_args())

    package.add_sequence_diagram.assert_not_called()
    existing.get_logical_collaboration.assert_called_once_with()


def test_missing_operation_without_create_flag_fails() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    user, controller = MagicMock(), MagicMock()
    package.find_actor.return_value = user
    package.find_class.return_value = controller
    controller.find_nested_element.return_value = None
    document = _plan_document()
    document["messages"] = [{"kind": "sync", "from": "user", "to": "controller", "operation": "login", "create_operation": False}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "login" in str(exc_info.value)
