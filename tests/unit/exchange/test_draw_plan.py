"""`DrawPlanDocument` — load and offline-validate sequence/block draw plans."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.draw_plan import DrawPlanDocument

SEQUENCE_PLAN: dict[str, object] = {
    "diagram": {"name": "LoginFlow", "create": True},
    "lifelines": [
        {"name": "user", "class": "User", "is_actor": False, "create": True},
        {"name": "controller", "class": "Controller"},
    ],
    "messages": [
        {"kind": "sync", "from": "user", "to": "controller", "operation": "login", "args": "user, password"},
        {"kind": "reply", "from": "controller", "to": "user", "operation": "login"},
        {"kind": "found", "to": "user"},
        {"kind": "lost", "from": "user"},
    ],
}

BLOCK_PLAN: dict[str, object] = {
    "diagram": {"name": "VehicleBDD"},
    "blocks": [{"name": "Engine", "attributes": [{"name": "rpm", "type": "int"}], "operations": ["start"]}, {"name": "Pump"}],
    "relations": [
        {"kind": "generalization", "from": "Engine", "to": "Pump"},
        {"kind": "composition", "from": "Engine", "to": "Pump", "role": "pump", "multiplicity": "1"},
    ],
    "layout": {"mode": "fromto", "relation_types": ["AllRelations"]},
}


def _write(path: Path, name: str, document: object) -> str:
    plan = path / name
    if name.endswith(".json"):
        plan.write_text(json.dumps(document), encoding="utf-8")
    else:
        plan.write_text("diagram:\n  name: X\n", encoding="utf-8")
    return str(plan)


def test_load_reads_json_plan(tmp_path: Path) -> None:
    path = _write(tmp_path, "seq.json", SEQUENCE_PLAN)
    document = DrawPlanDocument().load(path)
    assert document["diagram"] == {"name": "LoginFlow", "create": True}


def test_load_reads_yaml_plan(tmp_path: Path) -> None:
    plan = tmp_path / "seq.yaml"
    plan.write_text(
        "diagram:\n  name: LoginFlow\nlifelines:\n  - name: user\n    class: User\nmessages:\n  - kind: sync\n    from: user\n    to: user\n    operation: login\n",
        encoding="utf-8",
    )
    document = DrawPlanDocument().load(str(plan))
    assert DrawPlanDocument().validate_sequence(document) == []


def test_load_rejects_non_mapping(tmp_path: Path) -> None:
    path = _write(tmp_path, "seq.json", [1, 2])
    with pytest.raises(CliExecutionError) as exc_info:
        DrawPlanDocument().load(path)
    assert exc_info.value.exit_code == 2
    assert exc_info.value.category == "validation"


def test_valid_sequence_plan_has_no_errors() -> None:
    assert DrawPlanDocument().validate_sequence(dict(SEQUENCE_PLAN)) == []


def test_sequence_requires_diagram_name_and_lifelines() -> None:
    errors = DrawPlanDocument().validate_sequence({"diagram": {}, "lifelines": [], "messages": []})
    joined = "; ".join(errors)
    assert "diagram.name" in joined
    assert "lifelines" in joined


def test_sequence_message_kind_is_validated() -> None:
    document = dict(SEQUENCE_PLAN)
    document["messages"] = [{"kind": "async", "from": "user", "to": "controller"}]
    assert any("kind" in error for error in DrawPlanDocument().validate_sequence(document))


def test_sequence_message_endpoints_must_reference_lifelines() -> None:
    document = dict(SEQUENCE_PLAN)
    document["messages"] = [{"kind": "sync", "from": "ghost", "to": "controller"}]
    errors = DrawPlanDocument().validate_sequence(document)
    assert any("ghost" in error for error in errors)


def test_found_message_needs_only_to_and_lost_only_from() -> None:
    document = dict(SEQUENCE_PLAN)
    document["messages"] = [{"kind": "found"}, {"kind": "lost"}]
    errors = DrawPlanDocument().validate_sequence(document)
    assert len(errors) == 2  # found lacks 'to', lost lacks 'from'
    document["messages"] = [{"kind": "found", "to": "user"}, {"kind": "lost", "from": "user"}]
    assert DrawPlanDocument().validate_sequence(document) == []


def test_sync_and_reply_require_an_operation() -> None:
    document = dict(SEQUENCE_PLAN)
    document["messages"] = [{"kind": "sync", "from": "user", "to": "controller"}, {"kind": "reply", "from": "controller", "to": "user", "operation": "login"}]
    errors = DrawPlanDocument().validate_sequence(document)
    assert len(errors) == 1
    assert "operation" in errors[0]


def test_valid_block_plan_has_no_errors() -> None:
    assert DrawPlanDocument().validate_block(dict(BLOCK_PLAN)) == []


def test_block_relation_kind_and_endpoints_are_validated() -> None:
    document = dict(BLOCK_PLAN)
    document["relations"] = [{"kind": "realization", "from": "Engine", "to": "Pump"}, {"kind": "dependency", "from": "Ghost", "to": "Pump"}]
    errors = DrawPlanDocument().validate_block(document)
    assert any("kind" in error for error in errors)
    assert any("Ghost" in error for error in errors)


def test_block_layout_mode_is_validated() -> None:
    document = dict(BLOCK_PLAN)
    document["layout"] = {"mode": "around"}
    assert any("mode" in error for error in DrawPlanDocument().validate_block(document))


def test_block_layout_can_be_omitted() -> None:
    document = dict(BLOCK_PLAN)
    del document["layout"]
    assert DrawPlanDocument().validate_block(document) == []


def test_full_path_lifeline_reference_requires_create_false() -> None:
    document = dict(SEQUENCE_PLAN)
    lifelines: list[dict[str, object]] = [
        {"name": "logger", "class": "Common::Logger"},
        {"name": "user", "class": "User", "is_actor": True},
        {"name": "controller", "class": "Controller"},
    ]
    document["lifelines"] = lifelines
    errors = DrawPlanDocument().validate_sequence(document)
    assert any("Common::Logger" in error and "create=false" in error for error in errors)
    lifelines[0]["create"] = False
    assert DrawPlanDocument().validate_sequence(document) == []


def test_full_path_block_reference_requires_create_false() -> None:
    document = dict(BLOCK_PLAN)
    blocks: list[dict[str, object]] = [{"name": "Lib::Engine"}, {"name": "Pump"}, {"name": "TurboEngine"}]
    document["blocks"] = blocks
    document["relations"] = [{"kind": "generalization", "from": "TurboEngine", "to": "Pump"}]
    errors = DrawPlanDocument().validate_block(document)
    assert any("Lib::Engine" in error and "create=false" in error for error in errors)
    blocks[0]["create"] = False
    assert DrawPlanDocument().validate_block(document) == []
