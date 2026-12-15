"""`block-diagram draw` — build a SysML block diagram from one plan document."""

from __future__ import annotations

import json
from contextlib import ExitStack
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.block_diagram.draw import BlockDiagramDrawAction
from rhapsody_cli.exceptions import CliExecutionError

BLOCK_PLAN: dict[str, object] = {
    "diagram": {"name": "VehicleBDD"},
    "blocks": [
        {"name": "Engine", "attributes": [{"name": "rpm", "type": "int"}], "operations": ["start"]},
        {"name": "Pump"},
    ],
    "relations": [
        {"kind": "generalization", "from": "Engine", "to": "Pump"},
        {"kind": "composition", "from": "Engine", "to": "Pump", "role": "pump", "multiplicity": "1"},
        {"kind": "dependency", "from": "Engine", "to": "Pump"},
    ],
    "layout": {"mode": "fromto", "relation_types": ["AllRelations"]},
}


def _args(**overrides: object) -> MagicMock:
    defaults = {"plan": "/plans/bdd.yaml", "path": "Blocks", "dry_run": False, "yes": True, "print_schema": False, "format": "json"}
    defaults.update(overrides)
    return MagicMock(**defaults)


def _package(diagram: MagicMock | None = None) -> MagicMock:
    package = MagicMock()
    package.find_nested_element.return_value = None  # nothing pre-exists
    package.find_class.return_value = None
    package.add_object_model_diagram.return_value = diagram if diagram is not None else MagicMock()
    return package


def _patched(action: BlockDiagramDrawAction, package: MagicMock, document: dict[str, object], errors: list[str] | None = None) -> ExitStack:
    """Patch the action's session plumbing and plan document for one execute call."""
    stack = ExitStack()
    app = MagicMock()
    stack.enter_context(patch.object(action, "_connect_app", return_value=app))
    stack.enter_context(patch.object(action, "_get_active_root", return_value=MagicMock()))
    stack.enter_context(patch.object(action, "_resolve_container_or_element", return_value=package))
    plan = MagicMock()
    plan.load.return_value = document
    plan.validate_block.return_value = errors if errors is not None else []
    stack.enter_context(patch("rhapsody_cli.actions.block_diagram.draw.DrawPlanDocument", return_value=plan))
    return stack


def test_print_schema_prints_without_session(capsys: pytest.CaptureFixture) -> None:
    action = BlockDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root:
        action.execute(_args(print_schema=True))
    get_root.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert "composition" in payload["properties"]["relations"]["items"]["properties"]["kind"]["enum"]


def test_missing_path_is_a_validation_error() -> None:
    action = BlockDiagramDrawAction()
    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(_args(path=None))
    assert exc_info.value.exit_code == 2


def test_missing_plan_is_a_validation_error() -> None:
    action = BlockDiagramDrawAction()
    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(_args(plan=None))
    assert exc_info.value.exit_code == 2


def test_print_schema_parses_without_plan() -> None:
    """The parser must accept --print-schema alone: agents fetch the contract before writing a plan."""
    from rhapsody_cli.cli.cli import build_registry, build_root_parser

    namespace = build_root_parser(build_registry()).parse_args(["block-diagram", "draw", "--print-schema"])
    action = namespace.entry.get_actions()[0]
    with patch.object(action, "_get_active_root") as get_root:
        action.execute(namespace)
    get_root.assert_not_called()


def test_invalid_plan_fails_before_com() -> None:
    action = BlockDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.block_diagram.draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.validate_block.return_value = ["relations[0].kind must be one of ..."]
        with pytest.raises(CliExecutionError):
            action.execute(_args())
    get_root.assert_not_called()


def test_draw_creates_stereotyped_blocks_and_relations() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    engine.get_full_path_name.return_value = "Blocks::Engine"
    pump.get_full_path_name.return_value = "Blocks::Pump"
    diagram.name = "VehicleBDD"
    diagram.get_full_path_name.return_value = "Blocks::VehicleBDD"
    package = _package(diagram)
    package.add_class.side_effect = [engine, pump]
    engine.find_nested_element.return_value = None  # no pre-existing operations
    action = BlockDiagramDrawAction()

    with _patched(action, package, dict(BLOCK_PLAN)):
        action.execute(_args())

    package.add_object_model_diagram.assert_called_once_with("VehicleBDD")
    package.add_class.assert_any_call("Engine")
    package.add_class.assert_any_call("Pump")
    engine.add_stereotype.assert_called_once_with("Block", "Class")
    pump.add_stereotype.assert_called_once_with("Block", "Class")
    engine.add_attribute.assert_called_once_with("rpm")
    engine.add_attribute.return_value.set_type_declaration.assert_called_once_with("int")
    engine.add_operation.assert_called_once_with("start")
    engine.add_generalization.assert_called_once_with(pump)
    engine.add_relation_to.assert_called_once_with(pump, "pump", "Association", "1", "", "Composition", "1", "")
    engine.add_dependency_to.assert_called_once_with(pump)
    diagram.populate_diagram.assert_called_once()
    assert diagram.populate_diagram.call_args.args[2] == "fromto"


def test_layout_null_skips_populate() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    package = _package(diagram)
    package.add_class.side_effect = [engine, pump]
    document = dict(BLOCK_PLAN)
    document["layout"] = None
    action = BlockDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    diagram.populate_diagram.assert_not_called()


def test_aggregation_relation_uses_aggregation_link_type() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    package = _package(diagram)
    package.add_class.side_effect = [engine, pump]
    document: dict[str, object] = {
        "diagram": {"name": "VehicleBDD"},
        "blocks": [{"name": "Engine"}, {"name": "Pump"}],
        "relations": [{"kind": "aggregation", "from": "Engine", "to": "Pump", "role": "pump"}],
        "layout": None,
    }
    action = BlockDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    engine.add_relation_to.assert_called_once_with(pump, "pump", "Association", "1", "", "Aggregation", "1", "")


def test_preflight_missing_full_path_block_fails_before_creating() -> None:
    diagram = MagicMock()
    package = _package(diagram)
    root = MagicMock()
    root.find_elements_by_full_name.return_value = None
    document: dict[str, object] = {
        "diagram": {"name": "VehicleBDD"},
        "blocks": [{"name": "Lib::Engine", "create": False}, {"name": "Pump"}],
        "relations": [{"kind": "generalization", "from": "Lib::Engine", "to": "Pump"}],
        "layout": None,
    }
    action = BlockDiagramDrawAction()

    with _patched(action, package, document) as stack:
        stack.enter_context(patch.object(action, "_get_active_root", return_value=root))
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "Lib::Engine" in str(exc_info.value)
    package.add_object_model_diagram.assert_not_called()
    diagram.populate_diagram.assert_not_called()


def test_full_path_block_resolves_for_relations() -> None:
    diagram = MagicMock()
    package = _package(diagram)
    root = MagicMock()
    shared = MagicMock()
    shared.get_full_path_name.return_value = "Lib::Engine"
    root.find_elements_by_full_name.return_value = shared
    document: dict[str, object] = {
        "diagram": {"name": "VehicleBDD"},
        "blocks": [{"name": "Lib::Engine", "create": False}, {"name": "Pump"}],
        "relations": [{"kind": "generalization", "from": "Lib::Engine", "to": "Pump"}],
        "layout": None,
    }
    action = BlockDiagramDrawAction()

    with _patched(action, package, document) as stack:
        stack.enter_context(patch.object(action, "_get_active_root", return_value=root))
        action.execute(_args())

    root.find_elements_by_full_name.assert_called_once_with("Lib::Engine", "Class")
    shared.add_generalization.assert_called_once_with(package.add_class.return_value)
    package.add_class.assert_called_once_with("Pump")  # only the local block is created


def test_dry_run_reports_plan_without_com(capsys: pytest.CaptureFixture) -> None:
    action = BlockDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.block_diagram.draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.load.return_value = dict(BLOCK_PLAN)
        plan_cls.return_value.validate_block.return_value = []
        action.execute(_args(dry_run=True))
    get_root.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert payload["planned"] == "draw_block"
    assert payload["blocks"] == 2
    assert payload["relations"] == 3


def test_block_not_found_without_create_fails() -> None:
    """Pre-flight preempts this in execute(); the draw-phase guard is unit-tested directly."""
    action = BlockDiagramDrawAction()
    package = MagicMock()
    package.find_class.return_value = None

    with pytest.raises(CliExecutionError) as exc_info:
        action._find_or_create_block(MagicMock(), package, {"name": "Ghost", "create": False}, {})

    assert "Block not found" in str(exc_info.value)
    package.add_class.assert_not_called()


def test_find_or_create_block_uses_preflight_resolution_first() -> None:
    """A pre-flight-resolved block is reused without another lookup or stereotype application."""
    action = BlockDiagramDrawAction()
    resolved_block = MagicMock()
    package = MagicMock()

    result = action._find_or_create_block(MagicMock(), package, {"name": "Lib::Engine", "create": False}, {"Lib::Engine": resolved_block})

    assert result is resolved_block
    package.find_class.assert_not_called()
    resolved_block.add_stereotype.assert_not_called()


def test_attribute_without_type_skips_declaration() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    package = _package(diagram)
    package.add_class.side_effect = [engine, pump]
    document: dict[str, object] = {
        "diagram": {"name": "VehicleBDD"},
        "blocks": [{"name": "Engine", "attributes": [{"name": "rpm"}]}],
        "layout": None,
    }
    action = BlockDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    engine.add_attribute.assert_called_once_with("rpm")
    engine.add_attribute.return_value.set_type_declaration.assert_not_called()


def test_existing_operations_are_not_recreated() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    package = _package(diagram)
    package.add_class.side_effect = [engine, pump]
    engine.find_nested_element.return_value = MagicMock()  # operation already exists
    document: dict[str, object] = {
        "diagram": {"name": "VehicleBDD"},
        "blocks": [{"name": "Engine", "operations": ["start"]}],
        "layout": None,
    }
    action = BlockDiagramDrawAction()

    with _patched(action, package, document):
        action.execute(_args())

    engine.add_operation.assert_not_called()


def test_unknown_relation_endpoint_guard_raises() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    package = _package(diagram)
    package.add_class.side_effect = [engine, pump]
    document: dict[str, object] = {
        "diagram": {"name": "VehicleBDD"},
        "blocks": [{"name": "Engine"}, {"name": "Pump"}],
        "relations": [{"kind": "generalization", "from": "Ghost", "to": "Pump"}],
        "layout": None,
    }
    action = BlockDiagramDrawAction()

    with _patched(action, package, document):  # validator bypassed: defense-in-depth guard
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())

    assert "unknown block endpoint" in str(exc_info.value)
