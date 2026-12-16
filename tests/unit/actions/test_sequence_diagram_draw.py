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
    collaboration.add_classifier_role.assert_any_call("user", user)
    collaboration.add_classifier_role.assert_any_call("controller", controller)
    role = collaboration.add_classifier_role.return_value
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


def test_preflight_collects_all_missing_references_before_creating() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    package.find_class.return_value = None  # no pre-existing bare-name classes
    root = MagicMock()
    root.find_elements_by_full_name.return_value = None
    document = _plan_document()
    document["lifelines"] = [
        {"name": "logger", "class": "Common::Logger", "create": False},
        {"name": "user", "class": "User", "is_actor": True},
        {"name": "controller", "class": "Controller", "create": False},
    ]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document) as stack:
        stack.enter_context(patch.object(action, "_get_active_root", return_value=root))
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "Common::Logger" in str(exc_info.value)
    assert "Controller" in str(exc_info.value)
    package.find_nested_element.assert_not_called()  # nothing created: pre-flight failed first
    collaboration.add_classifier_role.assert_not_called()


def test_full_path_class_resolves_for_lifeline() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    root = MagicMock()
    shared = MagicMock()
    shared.get_full_path_name.return_value = "Lib::Logger"
    root.find_elements_by_full_name.return_value = shared
    document = _plan_document()
    document["lifelines"] = [{"name": "logger", "class": "Common::Logger", "create": False}]
    document["messages"] = [{"kind": "found", "to": "logger"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document) as stack:
        stack.enter_context(patch.object(action, "_get_active_root", return_value=root))
        action.execute(_args())

    root.find_elements_by_full_name.assert_called_once_with("Common::Logger", "Class")
    collaboration.add_classifier_role.assert_called_once_with("logger", shared)
    package.find_class.assert_not_called()


def test_pre_existing_operation_required_when_create_operation_false() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    root = MagicMock()
    controller = MagicMock()
    controller.find_nested_element.return_value = None
    package.find_class.return_value = controller
    document = _plan_document()
    document["lifelines"] = [{"name": "controller", "class": "Controller", "create": False}]
    document["messages"] = [{"kind": "sync", "from": "controller", "to": "controller", "operation": "login", "create_operation": False}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document) as stack:
        stack.enter_context(patch.object(action, "_get_active_root", return_value=root))
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "login" in str(exc_info.value)
    collaboration.add_message.assert_not_called()


def test_actor_created_when_missing() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    package.find_actor.return_value = None  # actor does not pre-exist
    new_actor = MagicMock()
    new_actor.get_full_path_name.return_value = "Pkg::User"
    package.add_actor.return_value = new_actor
    document = _plan_document()
    document["lifelines"] = [{"name": "user", "class": "User", "is_actor": True}]
    document["messages"] = [{"kind": "found", "to": "user"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    package.add_actor.assert_called_once_with("User")
    collaboration.add_classifier_role.assert_called_once_with("user", new_actor)


def test_find_or_create_classifier_actor_not_found_without_create_fails() -> None:
    """Pre-flight preempts this in execute(); the draw-phase guard is unit-tested directly."""
    action = SequenceDiagramDrawAction()
    package = MagicMock()
    package.find_actor.return_value = None

    with pytest.raises(CliExecutionError) as exc_info:
        action._find_or_create_classifier(MagicMock(), package, {"name": "user", "class": "User", "is_actor": True, "create": False}, {})

    assert "Actor not found" in str(exc_info.value)
    package.add_actor.assert_not_called()


def test_find_or_create_classifier_class_not_found_without_create_fails() -> None:
    """Pre-flight preempts this in execute(); the draw-phase guard is unit-tested directly."""
    action = SequenceDiagramDrawAction()
    package = MagicMock()
    package.find_class.return_value = None

    with pytest.raises(CliExecutionError) as exc_info:
        action._find_or_create_classifier(MagicMock(), package, {"name": "controller", "class": "Controller", "create": False}, {})

    assert "Class not found" in str(exc_info.value)
    package.add_class.assert_not_called()


def test_find_or_create_classifier_uses_preflight_resolution_first() -> None:
    """A pre-flight-resolved classifier is reused without another lookup."""
    action = SequenceDiagramDrawAction()
    resolved_class = MagicMock()
    package = MagicMock()

    result = action._find_or_create_classifier(MagicMock(), package, {"name": "logger", "class": "Lib::Logger", "create": False}, {"logger": resolved_class})

    assert result is resolved_class
    package.find_class.assert_not_called()


def test_operation_created_when_missing() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    controller = MagicMock()
    controller.get_full_path_name.return_value = "Pkg::Controller"
    package.find_class.return_value = controller
    controller.find_nested_element.return_value = None  # operation does not pre-exist
    created_operation = MagicMock()
    controller.add_operation.return_value = created_operation
    user = MagicMock()
    user.get_full_path_name.return_value = "Pkg::User"
    package.find_actor.return_value = user
    document = _plan_document()
    document["lifelines"] = [{"name": "user", "class": "User", "is_actor": True}, {"name": "controller", "class": "Controller"}]
    document["messages"] = [{"kind": "sync", "from": "user", "to": "controller", "operation": "login"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    controller.add_operation.assert_called_once_with("login")
    role = collaboration.add_classifier_role.return_value
    collaboration.add_message.assert_called_once_with(created_operation, "", role, role)


def test_lost_message_draws_to_sender() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    user = MagicMock()
    package.find_actor.return_value = user
    document = _plan_document()
    document["lifelines"] = [{"name": "user", "class": "User", "is_actor": True}]
    document["messages"] = [{"kind": "lost", "from": "user"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    collaboration.add_lost_message.assert_called_once_with(collaboration.add_classifier_role.return_value)


def test_sync_unknown_sender_endpoint_guard_raises() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    document = _plan_document()
    document["messages"] = [{"kind": "sync", "from": "ghost", "to": "controller", "operation": "login"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):  # validator bypassed: defense-in-depth guard
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "unknown lifeline endpoint" in str(exc_info.value)


def test_reply_unknown_endpoint_guard_raises() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    document = _plan_document()
    document["messages"] = [{"kind": "reply", "from": "user", "to": "ghost", "operation": "login"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "unknown lifeline endpoint" in str(exc_info.value)


def test_found_unknown_receiver_guard_raises() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    document = _plan_document()
    document["messages"] = [{"kind": "found", "to": "ghost"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "unknown receiver lifeline" in str(exc_info.value)


def test_lost_unknown_sender_guard_raises() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    package = _package(diagram)
    diagram.get_logical_collaboration.return_value = collaboration
    document = _plan_document()
    document["messages"] = [{"kind": "lost", "from": "ghost"}]
    action = SequenceDiagramDrawAction()

    with _patched(action, package, document):
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "unknown sender lifeline" in str(exc_info.value)
