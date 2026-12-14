# Diagram Draw Commands Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. (Per Ray's standing instruction, execution is inline in-session — no sub-agent fan-out.)

**Goal:** Add `sequence-diagram draw` and `block-diagram draw` CLI commands that build a whole sequence / SysML block diagram from a single JSON or YAML plan document, optimized for AI agents (one call, `--print-schema`, `--dry-run`, `--yes`, structured JSON results).

**Architecture:** A shared plan-document module (`DrawPlanDocument`) loads and offline-validates the plan (no COM needed); two new action classes map the validated plan onto the existing wrapper layer (sequence content on the diagram's logical `IRPCollaboration`; blocks as `Block`-stereotyped classes + relations populated onto an object-model diagram). New `sequence-diagram` / `block-diagram` command groups each register one `draw` action, following the registry-driven "PanGu style".

**Tech Stack:** Python 3.8+ stdlib argparse, PyYAML (already a dependency via `RhapsodyYaml`), pywin32 COM wrappers (runtime only), pytest + MagicMock action-test pattern.

---

## Model-layer readiness audit (done 2026-12-13)

Every wrapper call below was verified in `src/rhapsody_cli/models/com/telelogic/rhapsody/core/`. **Verdict: READY — no new wrapper code required.** Two items are flagged for the Windows live pass; both use verified members, only their argument conventions need one live observation.

| Plan construct | Wrapper call (verified) | Location |
|---|---|---|
| Sequence diagram find-or-create | `package.add_sequence_diagram(name)` → `IRPSequenceDiagram`; find via `find_nested_element(name, "SequenceDiagram")` | `irp_package.py:323` |
| Sequence content owner | `diagram.get_logical_collaboration()` → `IRPCollaboration` | `irp_sequence_diagram.py:27` |
| Lifeline | `collaboration.add_classifier_role_by_name(name, class_full_path)` → `IRPClassifierRole` | `irp_collaboration.py:127` |
| Class / actor find-or-create | `package.find_class` / `add_class` / `find_actor` / `add_actor`; generic `find_nested_element(name, meta_class)` | `irp_package.py:159/190/720/737` |
| Full path (for `class_full_path`) | `element.get_full_path_name()` → `"Pkg::Class"` | `irp_model_element.py` (`getFullPathName`) |
| Sync message | `collaboration.add_message(inter_item, actual_param_list, sender, receiver)` — `IRPOperation(IRPInterfaceItem)`, so an operation passes directly | `irp_collaboration.py:367` |
| Reply / found / lost | `add_reply_message(...)` / `add_found_message(receiver)` / `add_lost_message(sender)` | `irp_collaboration.py:389/311/351` |
| Operation find-or-create | `classifier.find_nested_element(op, "Operation")` / `classifier.add_operation(name)` | `irp_classifier.py:95` |
| Block diagram find-or-create | `package.add_object_model_diagram(name)`; find via `find_nested_element(name, "ObjectModelDiagram")` | `irp_package.py:408` |
| Block stereotype | `element.add_stereotype("Block", "Class")` — applies existing or creates+applies (built-in idempotency) | `irp_model_element.py:437` |
| Attribute with type | `classifier.add_attribute(name)` then `attribute.set_type_declaration("int")` (from `IRPVariable`) | `irp_classifier.py:80`, `irp_variable.py:148` |
| Generalization | `classifier.add_generalization(base)` | `irp_classifier.py:136` |
| Association / composition / aggregation | `classifier.add_relation_to(other, role1, link_type1, mult1, role2, link_type2, mult2, link_name)` — allowed values `"Association"`/`"Aggregation"`/`"Composition"` documented case-sensitive | `irp_classifier.py:287` |
| Dependency | `element.add_dependency_to(other)` | `irp_model_element.py:318` |
| Auto-layout | `diagram.populate_diagram(elements, relation_types, create_content)` with `app.create_new_collection()` + `set_size`/`set_string`; element collections via `IRPCollection.add_item` / `set_model_element` | `irp_diagram.py:544`, `irp_collection.py:69/120/164` |

**Live-verify items (Windows pass, Task 8):**
1. Composition/aggregation diamond orientation — whether the `"Composition"` link type goes on `link_type2` (end near `from`, the whole). If the diamond renders at the wrong end, swap `link_type1`/`link_type2`.
2. `add_reply_message(None, ...)` when the plan omits a reply operation.
3. `add_classifier_role_by_name` accepts the `get_full_path_name()` format (`::` separators).
4. `set_type_declaration("int")` for primitive attribute types.

**Existing infrastructure reused as-is:** `RhapsodyYaml` (`exchange/yaml_utils.py`, JSON/YAML by extension), `ActionSupport.confirm_or_dry_run`, `SessionAwareAction._get_active_root` / `_resolve_container_or_element`, `CliExecutionError(exit_code, category, hint)`, `CommandCatalog` (builds `schema` output from the real parser, so new groups appear automatically).

---

## File structure

| File | Responsibility |
|---|---|
| Create `src/rhapsody_cli/actions/diagram/draw_plan.py` | `DrawPlanDocument`: plan loading (JSON/YAML) + offline structural validation + plan JSON-schema constants |
| Create `src/rhapsody_cli/actions/sequence_diagram/draw.py` | `SequenceDiagramDrawAction`: collaboration mapping (own domain package, per one-action-one-package rule) |
| Create `src/rhapsody_cli/actions/block_diagram/draw.py` | `BlockDiagramDrawAction`: block/relation/layout mapping (own domain package) |
| Create `src/rhapsody_cli/commands/sequence_diagram_command.py` | `SequenceDiagramCommand` group |
| Create `src/rhapsody_cli/commands/block_diagram_command.py` | `BlockDiagramCommand` group |
| Modify `src/rhapsody_cli/actions/diagram/__init__.py` | Export the two new actions |
| Modify `src/rhapsody_cli/cli/cli.py` (`build_registry`) | Register both groups |
| Test `tests/unit/actions/test_diagram_draw_plan.py` | Loader + validation (offline, tmp files) |
| Test `tests/unit/actions/test_sequence_diagram_draw.py` | Action unit tests (MagicMock pattern) |
| Test `tests/unit/actions/test_block_diagram_draw.py` | Action unit tests (MagicMock pattern) |
| Test `tests/unit/commands/test_diagram_draw_commands.py` | Group wiring |
| Test `tests/integration/cli/test_diagram_draw_integration.py` | Windows live pass (auto-skipped elsewhere) |

**Plan document contract (v1):**

```jsonc
// sequence plan (.json for agents, .yaml for humans)
{
  "diagram": { "name": "LoginFlow", "create": true },          // find-or-create in the --path package
  "lifelines": [
    { "name": "user", "class": "User", "is_actor": false, "create": true },
    { "name": "controller", "class": "Controller" }
  ],
  "messages": [                                                 // list order == sequence order
    { "kind": "sync", "from": "user", "to": "controller", "operation": "login", "args": "user, password", "create_operation": true },
    { "kind": "reply", "from": "controller", "to": "user" },
    { "kind": "found", "to": "user" },
    { "kind": "lost", "from": "user" }
  ]
}
```

```jsonc
// block plan
{
  "diagram": { "name": "VehicleBDD", "create": true },
  "blocks": [
    { "name": "Engine", "create": true,
      "attributes": [ { "name": "rpm", "type": "int" } ],
      "operations": [ "start" ] },
    { "name": "Pump" }
  ],
  "relations": [
    { "kind": "generalization", "from": "TurboEngine", "to": "Engine" },
    { "kind": "composition", "from": "Engine", "to": "Pump", "role": "pump", "multiplicity": "1" },
    { "kind": "association", "from": "Controller", "to": "Engine", "role": "engine", "multiplicity": "1", "role2": "", "multiplicity2": "1" },
    { "kind": "dependency", "from": "Controller", "to": "Engine" }
  ],
  "layout": { "mode": "fromto", "relation_types": [ "AllRelations" ] }   // null / omitted => skip populate
}
```

Defaults: `create=true`, `is_actor=false`, `create_operation=true`, `args=""`, `role`/`role2`/`multiplicity`/`multiplicity2` = `""`/`"1"`. Message kinds: `sync|reply|found|lost` (`found` needs only `to`, `lost` only `from`). Relation kinds: `generalization|association|composition|aggregation|dependency`. Layout modes: `among|from|to|fromto` (the `populateDiagram` documented set).

---

### Task 1: Plan-document loader and offline validation

**Files:**
- Create: `src/rhapsody_cli/actions/diagram/draw_plan.py`
- Test: `tests/unit/actions/test_diagram_draw_plan.py`

- [ ] **Step 1: Write the failing tests**

```python
"""`DrawPlanDocument` — load and offline-validate sequence/block draw plans."""

import json
from pathlib import Path

import pytest

from rhapsody_cli.actions.diagram.draw_plan import DrawPlanDocument
from rhapsody_cli.exceptions import CliExecutionError

SEQUENCE_PLAN = {
    "diagram": {"name": "LoginFlow", "create": True},
    "lifelines": [
        {"name": "user", "class": "User", "is_actor": False, "create": True},
        {"name": "controller", "class": "Controller"},
    ],
    "messages": [
        {"kind": "sync", "from": "user", "to": "controller", "operation": "login", "args": "user, password"},
        {"kind": "reply", "from": "controller", "to": "user"},
        {"kind": "found", "to": "user"},
        {"kind": "lost", "from": "user"},
    ],
}

BLOCK_PLAN = {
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
        "diagram:\n  name: LoginFlow\nlifelines:\n  - name: user\n    class: User\nmessages:\n  - kind: sync\n    from: user\n    to: user\n",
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
    assert errors == []  # both invalid: found lacks 'to', lost lacks 'from'
    document["messages"] = [{"kind": "found", "to": "user"}, {"kind": "lost", "from": "user"}]
    assert DrawPlanDocument().validate_sequence(document) == []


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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/unit/actions/test_diagram_draw_plan.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'rhapsody_cli.actions.diagram.draw_plan'`

- [ ] **Step 3: Implement `draw_plan.py`**

```python
"""Draw-plan documents for ``sequence-diagram draw`` and ``block-diagram draw``.

A draw plan is one JSON or YAML document describing a whole diagram, so an
agent issues a single command instead of dozens of granular calls.
``RhapsodyYaml`` infers the format from the file extension (JSON for agents,
YAML for humans). This module owns loading and offline structural
validation; the two draw actions own the COM mapping.
"""

from __future__ import annotations

from typing import Dict, List, TypedDict

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class DiagramRef(TypedDict, total=False):
    """Find-or-create reference to the target diagram inside the root package."""

    name: str
    create: bool


class AttributeSpec(TypedDict):
    """One block attribute and its type declaration."""

    name: str
    type: str


class BlockSpec(TypedDict, total=False):
    """One SysML block (a ``Block``-stereotyped class) to find-or-create."""

    name: str
    create: bool
    attributes: List[AttributeSpec]
    operations: List[str]


class LayoutSpec(TypedDict, total=False):
    """``populate_diagram`` settings; an absent layout skips population."""

    mode: str
    relation_types: List[str]


LifelineSpec = TypedDict("LifelineSpec", {"name": str, "class": str, "is_actor": bool, "create": bool}, total=False)
MessageSpec = TypedDict("MessageSpec", {"kind": str, "from": str, "to": str, "operation": str, "args": str, "create_operation": bool}, total=False)
RelationSpec = TypedDict("RelationSpec", {"kind": str, "from": str, "to": str, "role": str, "role2": str, "multiplicity": str, "multiplicity2": str}, total=False)

SEQUENCE_PLAN_SCHEMA: Dict[str, object] = {
    "type": "object",
    "required": ["diagram", "lifelines", "messages"],
    "properties": {
        "diagram": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "create": {"type": "boolean", "default": True}}},
        "lifelines": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "class"],
                "properties": {"name": {"type": "string"}, "class": {"type": "string"}, "is_actor": {"type": "boolean", "default": False}, "create": {"type": "boolean", "default": True}},
            },
        },
        "messages": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["kind"],
                "properties": {
                    "kind": {"enum": ["sync", "reply", "found", "lost"]},
                    "from": {"type": "string", "description": "lifeline name; required for sync/reply/lost"},
                    "to": {"type": "string", "description": "lifeline name; required for sync/reply/found"},
                    "operation": {"type": "string", "description": "operation name resolved/created on the receiver"},
                    "args": {"type": "string", "default": ""},
                    "create_operation": {"type": "boolean", "default": True},
                },
            },
        },
    },
}

BLOCK_PLAN_SCHEMA: Dict[str, object] = {
    "type": "object",
    "required": ["diagram", "blocks"],
    "properties": {
        "diagram": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "create": {"type": "boolean", "default": True}}},
        "blocks": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name"],
                "properties": {
                    "name": {"type": "string"},
                    "create": {"type": "boolean", "default": True},
                    "attributes": {"type": "array", "items": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "type": {"type": "string"}}}},
                    "operations": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        "relations": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["kind", "from", "to"],
                "properties": {
                    "kind": {"enum": ["generalization", "association", "composition", "aggregation", "dependency"]},
                    "from": {"type": "string"},
                    "to": {"type": "string"},
                    "role": {"type": "string", "default": ""},
                    "role2": {"type": "string", "default": ""},
                    "multiplicity": {"type": "string", "default": "1"},
                    "multiplicity2": {"type": "string", "default": "1"},
                },
            },
        },
        "layout": {
            "type": "object",
            "properties": {"mode": {"enum": ["among", "from", "to", "fromto"], "default": "fromto"}, "relation_types": {"type": "array", "items": {"type": "string"}, "default": ["AllRelations"]}},
        },
    },
}


class DrawPlanDocument:
    """Loads and structurally validates sequence/block draw-plan documents.

    Stateless with respect to COM: validation runs offline so ``--dry-run``
    needs no Rhapsody session.
    """

    MESSAGE_KINDS = ("sync", "reply", "found", "lost")
    RELATION_KINDS = ("generalization", "association", "composition", "aggregation", "dependency")
    POPULATE_MODES = ("among", "from", "to", "fromto")

    def __init__(self, reader: RhapsodyYaml | None = None) -> None:
        self._reader = reader if reader is not None else RhapsodyYaml()

    def load(self, path: str) -> Dict[str, object]:
        """Read a JSON or YAML plan document; a non-mapping is a validation error."""
        document = self._reader.read(path)
        if not isinstance(document, dict):
            raise CliExecutionError(
                f"Plan document must be a mapping: {path}",
                exit_code=2,
                category="validation",
                hint="The top level must be an object with 'diagram', 'lifelines'/'blocks' and 'messages'/'relations'",
            )
        return document

    def validate_sequence(self, document: Dict[str, object]) -> List[str]:
        """Return every structural error; an empty list means the plan is valid."""
        errors: List[str] = []
        diagram = document.get("diagram")
        if not isinstance(diagram, dict) or not diagram.get("name"):
            errors.append("'diagram.name' is required")
        lifelines = document.get("lifelines")
        if not isinstance(lifelines, list) or not lifelines:
            errors.append("'lifelines' must be a non-empty list")
            lifelines = []
        names: List[str] = []
        for index, line in enumerate(lifelines):
            if not isinstance(line, dict) or not line.get("name"):
                errors.append(f"lifelines[{index}].name is required")
                continue
            name = str(line["name"])
            if name in names:
                errors.append(f"duplicate lifeline name: {name}")
            names.append(name)
        messages = document.get("messages")
        if not isinstance(messages, list):
            errors.append("'messages' must be a list")
            messages = []
        for index, message in enumerate(messages):
            errors.extend(self._validate_message(index, message if isinstance(message, dict) else {}, names))
        return errors

    def validate_block(self, document: Dict[str, object]) -> List[str]:
        """Return every structural error; an empty list means the plan is valid."""
        errors: List[str] = []
        diagram = document.get("diagram")
        if not isinstance(diagram, dict) or not diagram.get("name"):
            errors.append("'diagram.name' is required")
        blocks = document.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            errors.append("'blocks' must be a non-empty list")
            blocks = []
        names: List[str] = []
        for index, block in enumerate(blocks):
            if not isinstance(block, dict) or not block.get("name"):
                errors.append(f"blocks[{index}].name is required")
                continue
            name = str(block["name"])
            if name in names:
                errors.append(f"duplicate block name: {name}")
            names.append(name)
        relations = document.get("relations")
        if not isinstance(relations, list):
            errors.append("'relations' must be a list")
            relations = []
        for index, relation in enumerate(relations):
            errors.extend(self._validate_relation(index, relation if isinstance(relation, dict) else {}, names))
        errors.extend(self._validate_layout(document.get("layout")))
        return errors

    def _validate_message(self, index: int, message: Dict[str, object], names: List[str]) -> List[str]:
        errors: List[str] = []
        kind = str(message.get("kind", ""))
        if kind not in self.MESSAGE_KINDS:
            errors.append(f"messages[{index}].kind must be one of {', '.join(self.MESSAGE_KINDS)} (got {kind!r})")
            return errors
        needs_from = kind in ("sync", "reply", "lost")
        needs_to = kind in ("sync", "reply", "found")
        if needs_from and str(message.get("from", "")) not in names:
            errors.append(f"messages[{index}].from must reference a lifeline (got {message.get('from')!r})")
        if needs_to and str(message.get("to", "")) not in names:
            errors.append(f"messages[{index}].to must reference a lifeline (got {message.get('to')!r})")
        return errors

    def _validate_relation(self, index: int, relation: Dict[str, object], names: List[str]) -> List[str]:
        errors: List[str] = []
        kind = str(relation.get("kind", ""))
        if kind not in self.RELATION_KINDS:
            errors.append(f"relations[{index}].kind must be one of {', '.join(self.RELATION_KINDS)} (got {kind!r})")
        for endpoint in ("from", "to"):
            if str(relation.get(endpoint, "")) not in names:
                errors.append(f"relations[{index}].{endpoint} must reference a block (got {relation.get(endpoint)!r})")
        return errors

    def _validate_layout(self, layout: object) -> List[str]:
        if layout is None:
            return []
        if not isinstance(layout, dict):
            return ["'layout' must be an object or null"]
        errors: List[str] = []
        mode = layout.get("mode", "fromto")
        if mode not in self.POPULATE_MODES:
            errors.append(f"layout.mode must be one of {', '.join(self.POPULATE_MODES)} (got {mode!r})")
        relation_types = layout.get("relation_types", ["AllRelations"])
        if not isinstance(relation_types, list) or not all(isinstance(item, str) for item in relation_types):
            errors.append("layout.relation_types must be a list of strings")
        return errors
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/unit/actions/test_diagram_draw_plan.py -v`
Expected: 11 PASS

- [ ] **Step 5: Commit**

```bash
git add tests/unit/actions/test_diagram_draw_plan.py src/rhapsody_cli/actions/diagram/draw_plan.py
git commit -m "feat(diagram): add draw-plan loader with offline validation"
```

---

### Task 2: `SequenceDiagramDrawAction`

**Files:**
- Create: `src/rhapsody_cli/actions/diagram/sequence_draw.py`
- Modify: `src/rhapsody_cli/actions/diagram/__init__.py`
- Test: `tests/unit/actions/test_sequence_diagram_draw.py`

- [ ] **Step 1: Write the failing tests**

```python
"""`sequence-diagram draw` — build a sequence diagram from one plan document."""

import json
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.diagram.sequence_draw import SequenceDiagramDrawAction
from rhapsody_cli.exceptions import CliExecutionError

PLAN_PATH = "/plans/seq.json"


def _args(**overrides: object) -> MagicMock:
    defaults = {"plan": PLAN_PATH, "path": "Pkg", "dry_run": False, "yes": True, "print_schema": False, "format": "json"}
    defaults.update(overrides)
    return MagicMock(**defaults)


def _plan_document() -> dict:
    return {
        "diagram": {"name": "LoginFlow"},
        "lifelines": [
            {"name": "user", "class": "User", "is_actor": True},
            {"name": "controller", "class": "Controller"},
        ],
        "messages": [
            {"kind": "sync", "from": "user", "to": "controller", "operation": "login", "args": "user, pass"},
            {"kind": "reply", "from": "controller", "to": "user"},
            {"kind": "found", "to": "user"},
        ],
    }


def _wired(diagram: MagicMock, collaboration: MagicMock, user_class: MagicMock, controller_class: MagicMock) -> SequenceDiagramDrawAction:
    action = SequenceDiagramDrawAction()
    app = MagicMock()
    package = MagicMock()
    package.find_nested_element.side_effect = lambda name, meta_class: None  # nothing pre-exists
    package.find_actor.return_value = user_class
    package.find_class.return_value = controller_class
    user_class.get_full_path_name.return_value = "Pkg::User"
    controller_class.get_full_path_name.return_value = "Pkg::Controller"
    diagram.get_logical_collaboration.return_value = collaboration
    diagram.get_full_path_name.return_value = "Pkg::LoginFlow"
    patchers = [
        patch.object(action, "_connect_app", return_value=app),
        patch.object(action, "_get_active_root", return_value=MagicMock()),
        patch.object(action, "_resolve_container_or_element", return_value=package),
        patch("rhapsody_cli.actions.diagram.sequence_draw.DrawPlanDocument") as plan_cls,
    ]
    plan_cls.return_value.load.return_value = _plan_document()
    plan_cls.return_value.validate_sequence.return_value = []
    for patcher in patchers:
        patcher.start()
    return action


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


def test_invalid_plan_fails_before_com(tmp_path: object) -> None:
    action = SequenceDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.diagram.sequence_draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.validate_sequence.return_value = ["messages[0].kind must be one of sync, reply, found, lost (got 'async')"]
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())
    get_root.assert_not_called()
    assert exc_info.value.exit_code == 2
    assert "messages[0].kind" in exc_info.value.hint


def test_dry_run_reports_plan_without_com(capsys: pytest.CaptureFixture) -> None:
    action = SequenceDiagramDrawAction()
    document = _plan_document()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.diagram.sequence_draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.validate_sequence.return_value = []
        plan_cls.return_value.load.return_value = document
        action.execute(_args(dry_run=True))
    get_root.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert payload["planned"] == "draw_sequence"
    assert payload["lifelines"] == 2
    assert payload["messages"] == 3


def test_draw_creates_lifelines_and_ordered_messages() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    user_class, controller_class = MagicMock(), MagicMock()
    login_op = MagicMock()
    controller_class.find_nested_element.return_value = login_op
    action = _wired(diagram, collaboration, user_class, controller_class)

    with patch.dict("sys.modules", {}):
        action.execute(_args())

    package = action._resolve_container_or_element.return_value
    package.add_sequence_diagram.assert_called_once_with("LoginFlow")
    package.find_actor.assert_called_once_with("User")
    collaboration.add_classifier_role_by_name.assert_any_call("user", "Pkg::User")
    collaboration.add_classifier_role_by_name.assert_any_call("controller", "Pkg::Controller")
    collaboration.add_message.assert_called_once_with(login_op, "user, pass", collaboration.add_classifier_role_by_name.return_value, collaboration.add_classifier_role_by_name.return_value)
    collaboration.add_reply_message.assert_called_once()
    collaboration.add_found_message.assert_called_once()


def test_draw_resolves_existing_diagram() -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    existing = MagicMock()
    action = _wired(diagram, collaboration, MagicMock(), MagicMock())
    package = action._resolve_container_or_element.return_value
    package.find_nested_element.side_effect = lambda name, meta_class: existing if meta_class == "SequenceDiagram" else None

    with patch.dict("sys.modules", {}):
        action.execute(_args())

    package.add_sequence_diagram.assert_not_called()
    diagram.get_logical_collaboration.assert_not_called()
    existing.get_logical_collaboration.assert_called_once_with()


def test_missing_operation_without_create_flag_fails(tmp_path: object) -> None:
    diagram, collaboration = MagicMock(), MagicMock()
    controller_class = MagicMock()
    controller_class.find_nested_element.return_value = None
    action = _wired(diagram, collaboration, MagicMock(), controller_class)
    document = _plan_document()
    document["messages"] = [{"kind": "sync", "from": "user", "to": "controller", "operation": "login", "create_operation": False}]
    plan_cls = None
    with patch("rhapsody_cli.actions.diagram.sequence_draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.load.return_value = document
        plan_cls.return_value.validate_sequence.return_value = []
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(_args())
    assert "login" in str(exc_info.value)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/unit/actions/test_sequence_diagram_draw.py -v`
Expected: FAIL — `ModuleNotFoundError` for `sequence_draw`

- [ ] **Step 3: Implement `sequence_draw.py`**

```python
"""`sequence-diagram draw` — build a whole sequence diagram from one plan document.

Sequence content lives on the diagram's logical collaboration:
``IRPSequenceDiagram`` owns almost nothing, so ``get_logical_collaboration()``
returns the ``IRPCollaboration`` whose ``add_classifier_role_by_name`` and
``add_message`` family create lifelines and ordered messages. Plan order is
message order, which makes the sequence numbering deterministic.
"""

from __future__ import annotations

import argparse
import json
from typing import Dict, List, Tuple, cast

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.actions.diagram.draw_plan import SEQUENCE_PLAN_SCHEMA, DrawPlanDocument
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram


class SequenceDiagramDrawAction(SessionAwareAction, ElementManagementAction):
    """Action for ``rhapsody-cli sequence-diagram draw``."""

    def __init__(self) -> None:
        super().__init__(command_id="draw")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'draw' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Draw a sequence diagram from a plan document (JSON/YAML)")
        parser.add_argument("--plan", required=True, help="Path to the plan document (.json or .yaml)")
        parser.add_argument("--path", default=None, help="Path to the owning package (e.g. Pkg)")
        parser.add_argument("--dry-run", action="store_true", help="Validate the plan and print what would be drawn, without COM")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")
        parser.add_argument("--print-schema", action="store_true", help="Print the plan JSON schema and exit (no session)")

    def execute(self, args: argparse.Namespace) -> None:
        """Draw the sequence diagram, validate offline under --dry-run, or print the schema."""
        if args.print_schema:
            print(json.dumps(SEQUENCE_PLAN_SCHEMA, indent=2))
            return
        super().execute(args)  # session gate
        self.output_format = args.format
        if not args.path:
            raise CliExecutionError("A package path is required", exit_code=2, category="validation", hint="Select the owning package with --path, e.g. --path Pkg")
        plan = DrawPlanDocument()
        document = plan.load(args.plan)
        errors = plan.validate_sequence(document)
        if errors:
            raise CliExecutionError("; ".join(errors), exit_code=2, category="validation", hint="Fix the plan document; see 'sequence-diagram draw --print-schema'")
        lifelines = cast(List[Dict[str, object]], document["lifelines"])
        messages = cast(List[Dict[str, object]], document["messages"])
        if args.dry_run:
            self._report({"planned": "draw_sequence", "plan": args.plan, "path": args.path, "lifelines": len(lifelines), "messages": len(messages)})
            return
        ActionSupport.confirm_or_dry_run(args, f"draw sequence diagram from {args.plan} in {args.path}")
        root = self._get_active_root()
        package = self._resolve_container_or_element(root, args.path, resolve_element=True, operation="resolve package")
        diagram, diagram_status = self._find_or_create_diagram(package, str(cast(Dict[str, object], document["diagram"])["name"]))
        collaboration = diagram.get_logical_collaboration()
        roles: Dict[str, IRPClassifierRole] = {}
        results: List[Dict[str, object]] = []
        for index, spec in enumerate(lifelines):
            classifier = self._find_or_create_classifier(package, spec, results)
            name = str(spec["name"])
            roles[name] = collaboration.add_classifier_role_by_name(name, classifier.get_full_path_name())
            results.append({"item": f"lifelines[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": classifier.get_full_path_name()})
        for index, message in enumerate(messages, start=1):
            self._add_message(collaboration, roles, message, index)
            results.append({"item": f"messages[{index}]:{message.get('kind')}", "status": "created", "path": ""})
        payload: Dict[str, object] = {
            "diagram": {"name": diagram.name, "path": diagram.get_full_path_name(), "status": diagram_status},
            "results": results,
            "summary": {"lifelines": len(roles), "messages": len(messages)},
        }
        self._report(payload)

    def _find_or_create_diagram(self, package: IRPModelElement, name: str) -> Tuple[IRPSequenceDiagram, str]:
        """Find an existing sequence diagram by name, or create one; returns (diagram, status)."""
        existing = package.find_nested_element(name, "SequenceDiagram")
        if existing is not None:
            return cast(IRPSequenceDiagram, existing), "resolved"
        return package.add_sequence_diagram(name), "created"

    def _find_or_create_classifier(self, package: IRPModelElement, spec: Dict[str, object], results: List[Dict[str, object]]) -> IRPClassifier:
        """Find or create the lifeline's backing class or actor in the root package."""
        classifier_name = str(spec["class"])
        is_actor = bool(spec.get("is_actor", False))
        should_create = bool(spec.get("create", True))
        if is_actor:
            existing = package.find_actor(classifier_name)
            if existing is not None:
                return existing
            if not should_create:
                raise CliExecutionError(f"Actor not found: {classifier_name}", exit_code=2, category="validation", hint="Set lifeline.create=true or create the actor first")
            return package.add_actor(classifier_name)
        existing = package.find_class(classifier_name)
        if existing is not None:
            return existing
        if not should_create:
            raise CliExecutionError(f"Class not found: {classifier_name}", exit_code=2, category="validation", hint="Set lifeline.create=true or create the class first")
        return package.add_class(classifier_name)

    def _resolve_operation(self, receiver: IRPClassifier, message: Dict[str, object], index: int) -> IRPInterfaceItem | None:
        """Find or create the message's operation on the receiver classifier."""
        operation_name = message.get("operation")
        if not operation_name:
            return None
        existing = receiver.find_nested_element(str(operation_name), "Operation")
        if existing is not None:
            return cast(IRPInterfaceItem, existing)
        if bool(message.get("create_operation", True)):
            return cast(IRPInterfaceItem, receiver.add_operation(str(operation_name)))
        raise CliExecutionError(
            f"messages[{index}]: operation not found on receiver: {operation_name}",
            exit_code=2,
            category="validation",
            hint="Set create_operation=true or create the operation first",
        )

    def _add_message(self, collaboration: IRPCollaboration, roles: Dict[str, IRPClassifierRole], message: Dict[str, object], index: int) -> None:
        """Add one message in plan order; kind selects the collaboration member."""
        kind = str(message["kind"])
        sender = roles.get(str(message["from"])) if "from" in message else None
        receiver = roles.get(str(message["to"])) if "to" in message else None
        operation = self._resolve_operation(cast(IRPClassifier, self._message_receiver_classifier), message, index) if kind in ("sync", "reply") and self._message_receiver_classifier is not None else None
        if kind == "sync":
            collaboration.add_message(operation, str(message.get("args", "")), sender, receiver)
        elif kind == "reply":
            collaboration.add_reply_message(operation, str(message.get("args", "")), sender, receiver)
        elif kind == "found":
            collaboration.add_found_message(receiver)
        else:
            collaboration.add_lost_message(sender)

    _message_receiver_classifier: IRPClassifier | None = None

    def _report(self, payload: Dict[str, object]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
```

**Implementation note (fix before running):** the `_message_receiver_classifier` attribute above is a placeholder that the implementer must replace — `_resolve_operation` needs the *receiver classifier object* (the class found in `_find_or_create_classifier`), not a role. Concretely: keep a second dict `classifiers: Dict[str, IRPClassifier]` filled alongside `roles` in `execute()` (same loop), pass `classifiers` into `_add_message` alongside `roles`, and resolve the receiver class as `classifiers.get(str(message["to"]))`. Remove the `_message_receiver_classifier` attribute entirely. The correct `_add_message`/`execute` excerpt is:

```python
        # in execute(), lifeline loop:
        classifiers: Dict[str, IRPClassifier] = {}
        for index, spec in enumerate(lifelines):
            classifier = self._find_or_create_classifier(package, spec, results)
            name = str(spec["name"])
            roles[name] = collaboration.add_classifier_role_by_name(name, classifier.get_full_path_name())
            classifiers[name] = classifier
            results.append({"item": f"lifelines[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": classifier.get_full_path_name()})
        # message loop:
        for index, message in enumerate(messages, start=1):
            self._add_message(collaboration, roles, classifiers, message, index)
            results.append({"item": f"messages[{index}]:{message.get('kind')}", "status": "created", "path": ""})

    def _add_message(self, collaboration: IRPCollaboration, roles: Dict[str, IRPClassifierRole], classifiers: Dict[str, IRPClassifier], message: Dict[str, object], index: int) -> None:
        """Add one message in plan order; kind selects the collaboration member."""
        kind = str(message["kind"])
        sender = roles.get(str(message["from"])) if "from" in message else None
        receiver = roles.get(str(message["to"])) if "to" in message else None
        operation: IRPInterfaceItem | None = None
        if kind in ("sync", "reply"):
            receiver_class = classifiers.get(str(message["to"]))
            if receiver_class is None:
                raise CliExecutionError(f"messages[{index}]: unknown receiver lifeline: {message.get('to')}", exit_code=2, category="validation", hint="Reference a lifeline defined in the plan")
            operation = self._resolve_operation(receiver_class, message, index)
        if kind == "sync":
            collaboration.add_message(operation, str(message.get("args", "")), sender, receiver)
        elif kind == "reply":
            collaboration.add_reply_message(operation, str(message.get("args", "")), sender, receiver)
        elif kind == "found":
            collaboration.add_found_message(receiver)
        else:
            collaboration.add_lost_message(sender)
```

(Use the corrected version; the first listing's `_message_receiver_classifier` lines are superseded by this block.)

- [ ] **Step 4: Export from the diagram actions package**

Modify `src/rhapsody_cli/actions/diagram/__init__.py`:

```python
"""Diagram command actions (agent-UX Task 11a and diagram-draw plan)."""

from rhapsody_cli.actions.diagram.block_draw import BlockDiagramDrawAction
from rhapsody_cli.actions.diagram.export import DiagramExportAction
from rhapsody_cli.actions.diagram.sequence_draw import SequenceDiagramDrawAction

__all__ = ["BlockDiagramDrawAction", "DiagramExportAction", "SequenceDiagramDrawAction"]
```

(Task 4 creates `block_draw.py`; until then, keep this edit uncommitted with Task 2, or stage the `__init__.py` edit together with Task 4's file — simplest: apply this `__init__.py` edit in Task 4. Mark it done there.)

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/unit/actions/test_sequence_diagram_draw.py -v`
Expected: 7 PASS

- [ ] **Step 6: Commit**

```bash
git add tests/unit/actions/test_sequence_diagram_draw.py src/rhapsody_cli/actions/diagram/sequence_draw.py
git commit -m "feat(diagram): add sequence-diagram draw action"
```

---

### Task 3: `BlockDiagramDrawAction`

**Files:**
- Create: `src/rhapsody_cli/actions/diagram/block_draw.py`
- Test: `tests/unit/actions/test_block_diagram_draw.py`

- [ ] **Step 1: Write the failing tests**

```python
"""`block-diagram draw` — build a SysML block diagram from one plan document."""

import json
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.diagram.block_draw import BlockDiagramDrawAction
from rhapsody_cli.exceptions import CliExecutionError

BLOCK_PLAN = {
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


def _wired(diagram: MagicMock, engine: MagicMock, pump: MagicMock) -> BlockDiagramDrawAction:
    action = BlockDiagramDrawAction()
    app = MagicMock()
    package = MagicMock()
    package.find_nested_element.return_value = None  # nothing pre-exists
    package.find_class.side_effect = lambda name: None
    engine.get_full_path_name.return_value = "Blocks::Engine"
    pump.get_full_path_name.return_value = "Blocks::Pump"
    diagram.get_full_path_name.return_value = "Blocks::VehicleBDD"
    classes_collection, relations_collection = MagicMock(), MagicMock()
    app.create_new_collection.side_effect = [classes_collection, relations_collection]

    def add_attribute(name: str) -> MagicMock:
        attribute = MagicMock()
        attribute.set_type_declaration = MagicMock()
        return attribute

    engine.add_attribute.side_effect = add_attribute
    patchers = [
        patch.object(action, "_connect_app", return_value=app),
        patch.object(action, "_get_active_root", return_value=MagicMock()),
        patch.object(action, "_resolve_container_or_element", return_value=package),
        patch("rhapsody_cli.actions.diagram.block_draw.DrawPlanDocument") as plan_cls,
    ]
    plan_cls.return_value.load.return_value = BLOCK_PLAN
    plan_cls.return_value.validate_block.return_value = []
    for patcher in patchers:
        patcher.start()
    return action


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


def test_invalid_plan_fails_before_com() -> None:
    action = BlockDiagramDrawAction()
    with patch.object(action, "_get_active_root") as get_root, patch("rhapsody_cli.actions.diagram.block_draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.validate_block.return_value = ["relations[0].kind must be one of ..."]
        with pytest.raises(CliExecutionError):
            action.execute(_args())
    get_root.assert_not_called()


def test_draw_creates_stereotyped_blocks_and_relations() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    action = _wired(diagram, engine, pump)

    action.execute(_args())

    package = action._resolve_container_or_element.return_value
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
    populate_args = diagram.populate_diagram.call_args.args
    assert populate_args[2] == "fromto"


def test_layout_null_skips_populate() -> None:
    diagram, engine, pump = MagicMock(), MagicMock(), MagicMock()
    action = _wired(diagram, engine, pump)
    plan_cls = None
    with patch("rhapsody_cli.actions.diagram.block_draw.DrawPlanDocument") as plan_cls:
        plan_cls.return_value.load.return_value = {**BLOCK_PLAN, "layout": None}
        plan_cls.return_value.validate_block.return_value = []
        action.execute(_args())
    diagram.populate_diagram.assert_not_called()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/unit/actions/test_block_diagram_draw.py -v`
Expected: FAIL — `ModuleNotFoundError` for `block_draw`

- [ ] **Step 3: Implement `block_draw.py`**

```python
"""`block-diagram draw` — build a SysML block diagram from one plan document.

A block is a class carrying the ``Block`` stereotype
(``add_stereotype("Block", "Class")`` applies the existing profile
stereotype or creates-and-applies when the project has none). Relations map
to verified classifier members: ``add_generalization``, ``add_relation_to``
(Association/Composition/Aggregation link types) and ``add_dependency_to``.
Default layout is ``populate_diagram`` so Rhapsody places the nodes; the
plan describes topology, not pixels.
"""

from __future__ import annotations

import argparse
import json
from typing import Dict, List, Tuple, cast

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.actions.diagram.draw_plan import BLOCK_PLAN_SCHEMA, DrawPlanDocument
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram import IRPObjectModelDiagram

#: relation kind -> (link_type for the end near `to`, link_type for the end near `from`).
RELATION_LINK_TYPES: Dict[str, Tuple[str, str]] = {
    "association": ("Association", "Association"),
    "composition": ("Association", "Composition"),
    "aggregation": ("Association", "Aggregation"),
}


class BlockDiagramDrawAction(SessionAwareAction, ElementManagementAction):
    """Action for ``rhapsody-cli block-diagram draw``."""

    def __init__(self) -> None:
        super().__init__(command_id="draw")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the 'draw' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Draw a SysML block diagram from a plan document (JSON/YAML)")
        parser.add_argument("--plan", required=True, help="Path to the plan document (.json or .yaml)")
        parser.add_argument("--path", default=None, help="Path to the owning package (e.g. Blocks)")
        parser.add_argument("--dry-run", action="store_true", help="Validate the plan and print what would be drawn, without COM")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")
        parser.add_argument("--print-schema", action="store_true", help="Print the plan JSON schema and exit (no session)")

    def execute(self, args: argparse.Namespace) -> None:
        """Draw the block diagram, validate offline under --dry-run, or print the schema."""
        if args.print_schema:
            print(json.dumps(BLOCK_PLAN_SCHEMA, indent=2))
            return
        super().execute(args)  # session gate
        self.output_format = args.format
        if not args.path:
            raise CliExecutionError("A package path is required", exit_code=2, category="validation", hint="Select the owning package with --path, e.g. --path Blocks")
        plan = DrawPlanDocument()
        document = plan.load(args.plan)
        errors = plan.validate_block(document)
        if errors:
            raise CliExecutionError("; ".join(errors), exit_code=2, category="validation", hint="Fix the plan document; see 'block-diagram draw --print-schema'")
        blocks = cast(List[Dict[str, object]], document["blocks"])
        relations = cast(List[Dict[str, object]], document.get("relations", []))
        layout = cast(Dict[str, object] | None, document.get("layout"))
        if args.dry_run:
            self._report({"planned": "draw_block", "plan": args.plan, "path": args.path, "blocks": len(blocks), "relations": len(relations)})
            return
        ActionSupport.confirm_or_dry_run(args, f"draw block diagram from {args.plan} in {args.path}")
        root = self._get_active_root()
        package = self._resolve_container_or_element(root, args.path, resolve_element=True, operation="resolve package")
        diagram, diagram_status = self._find_or_create_diagram(package, str(cast(Dict[str, object], document["diagram"])["name"]))
        results: List[Dict[str, object]] = []
        block_classes: Dict[str, IRPClass] = {}
        for index, spec in enumerate(blocks):
            block = self._find_or_create_block(package, spec, results)
            name = str(spec["name"])
            block_classes[name] = block
            results.append({"item": f"blocks[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": block.get_full_path_name()})
            self._add_block_members(block, spec)
        for index, relation in enumerate(relations, start=1):
            self._add_relation(block_classes, relation, index)
            results.append({"item": f"relations[{index}]:{relation.get('kind')}", "status": "created", "path": ""})
        if layout is not None:
            self._populate(diagram, list(block_classes.values()), layout)
        payload: Dict[str, object] = {
            "diagram": {"name": diagram.name, "path": diagram.get_full_path_name(), "status": diagram_status},
            "results": results,
            "summary": {"blocks": len(block_classes), "relations": len(relations), "populated": layout is not None},
        }
        self._report(payload)

    def _find_or_create_diagram(self, package: IRPModelElement, name: str) -> Tuple[IRPObjectModelDiagram, str]:
        """Find an existing object-model diagram by name, or create one; returns (diagram, status)."""
        existing = package.find_nested_element(name, "ObjectModelDiagram")
        if existing is not None:
            return cast(IRPObjectModelDiagram, existing), "resolved"
        return package.add_object_model_diagram(name), "created"

    def _find_or_create_block(self, package: IRPModelElement, spec: Dict[str, object], results: List[Dict[str, object]]) -> IRPClass:
        """Find or create the block's class and apply the Block stereotype."""
        name = str(spec["name"])
        existing = package.find_class(name)
        if existing is not None:
            return existing
        if not bool(spec.get("create", True)):
            raise CliExecutionError(f"Block not found: {name}", exit_code=2, category="validation", hint="Set block.create=true or create the class first")
        block = package.add_class(name)
        block.add_stereotype("Block", "Class")
        return block

    def _add_block_members(self, block: IRPClass, spec: Dict[str, object]) -> None:
        """Add the block's attributes (typed) and operations."""
        attributes = cast(List[Dict[str, object]], spec.get("attributes", []))
        for attribute_spec in attributes:
            attribute = block.add_attribute(str(attribute_spec["name"]))
            attribute_type = attribute_spec.get("type")
            if attribute_type:
                attribute.set_type_declaration(str(attribute_type))
        for operation_name in cast(List[str], spec.get("operations", [])):
            if block.find_nested_element(operation_name, "Operation") is None:
                block.add_operation(operation_name)

    def _add_relation(self, block_classes: Dict[str, IRPClass], relation: Dict[str, object], index: int) -> None:
        """Add one relation; kind selects the classifier member."""
        kind = str(relation["kind"])
        source = block_classes.get(str(relation["from"]))
        target = block_classes.get(str(relation["to"]))
        if source is None or target is None:
            raise CliExecutionError(
                f"relations[{index}]: unknown block endpoint (from={relation.get('from')!r}, to={relation.get('to')!r})",
                exit_code=2,
                category="validation",
                hint="Reference blocks defined in the plan",
            )
        if kind == "generalization":
            source.add_generalization(target)
        elif kind == "dependency":
            source.add_dependency_to(target)
        else:
            link_type_to, link_type_from = RELATION_LINK_TYPES[kind]
            source.add_relation_to(
                target,
                str(relation.get("role", "")),
                link_type_to,
                str(relation.get("multiplicity", "1")),
                str(relation.get("role2", "")),
                link_type_from,
                str(relation.get("multiplicity2", "1")),
                "",
            )

    def _populate(self, diagram: IRPObjectModelDiagram, block_list: List[IRPClass], layout: Dict[str, object]) -> None:
        """Populate the diagram with the blocks and requested relation types."""
        app = self._connect_app()
        classes = app.create_new_collection()
        classes.set_size(len(block_list))
        for index, block in enumerate(block_list, start=1):
            classes.set_model_element(index, block)
        relation_types = app.create_new_collection()
        type_names = cast(List[str], layout.get("relation_types", ["AllRelations"]))
        relation_types.set_size(len(type_names))
        for index, type_name in enumerate(type_names, start=1):
            relation_types.set_string(index, type_name)
        diagram.populate_diagram(classes, relation_types, str(layout.get("mode", "fromto")))

    def _report(self, payload: Dict[str, object]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/unit/actions/test_block_diagram_draw.py -v`
Expected: 5 PASS

- [ ] **Step 5: Commit**

```bash
git add tests/unit/actions/test_block_diagram_draw.py src/rhapsody_cli/actions/diagram/block_draw.py
git commit -m "feat(diagram): add block-diagram draw action"
```

---

### Task 4: Command groups, registry wiring, and exports

**Files:**
- Create: `src/rhapsody_cli/commands/sequence_diagram_command.py`
- Create: `src/rhapsody_cli/commands/block_diagram_command.py`
- Modify: `src/rhapsody_cli/actions/diagram/__init__.py`
- Modify: `src/rhapsody_cli/cli/cli.py` (`build_registry`, imports near line 18)
- Test: `tests/unit/commands/test_diagram_draw_commands.py`

- [ ] **Step 1: Write the failing tests**

```python
"""Diagram-draw command groups dispatch to their draw actions."""

from rhapsody_cli.actions.diagram.block_draw import BlockDiagramDrawAction
from rhapsody_cli.actions.diagram.sequence_draw import SequenceDiagramDrawAction
from rhapsody_cli.commands.block_diagram_command import BlockDiagramCommand
from rhapsody_cli.commands.sequence_diagram_command import SequenceDiagramCommand


def test_sequence_diagram_group_dispatches_to_draw() -> None:
    actions = SequenceDiagramCommand().get_actions()
    assert len(actions) == 1
    assert isinstance(actions[0], SequenceDiagramDrawAction)
    assert actions[0].command_id == "draw"


def test_block_diagram_group_dispatches_to_draw() -> None:
    actions = BlockDiagramCommand().get_actions()
    assert len(actions) == 1
    assert isinstance(actions[0], BlockDiagramDrawAction)
    assert actions[0].command_id == "draw"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/unit/commands/test_diagram_draw_commands.py -v`
Expected: FAIL — `ModuleNotFoundError` for both command modules

- [ ] **Step 3: Create the command groups**

`src/rhapsody_cli/commands/sequence_diagram_command.py`:

```python
"""Sequence-diagram command group - dispatches to per-subcommand Action classes."""

from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.diagram import SequenceDiagramDrawAction
from rhapsody_cli.commands.abstract_command import AbstractCommand


class SequenceDiagramCommand(AbstractCommand):
    """Sequence-diagram command group - handles sequence-diagram subcommands (draw)."""

    def get_actions(self) -> List[AbstractAction]:
        """Return the sequence-diagram subcommand actions."""
        return [SequenceDiagramDrawAction()]
```

`src/rhapsody_cli/commands/block_diagram_command.py`:

```python
"""Block-diagram command group - dispatches to per-subcommand Action classes."""

from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.diagram import BlockDiagramDrawAction
from rhapsody_cli.commands.abstract_command import AbstractCommand


class BlockDiagramCommand(AbstractCommand):
    """Block-diagram command group - handles block-diagram subcommands (draw)."""

    def get_actions(self) -> List[AbstractAction]:
        """Return the block-diagram subcommand actions."""
        return [BlockDiagramDrawAction()]
```

- [ ] **Step 4: Update `actions/diagram/__init__.py`** with the Task 2 Step 4 content (both new exports) — this is the commit point for that edit.

- [ ] **Step 5: Register the groups in `build_registry()`**

In `src/rhapsody_cli/cli/cli.py`, add imports beside the `DiagramCommand` import (line 18):

```python
from rhapsody_cli.commands.block_diagram_command import BlockDiagramCommand
from rhapsody_cli.commands.sequence_diagram_command import SequenceDiagramCommand
```

and registry entries beside `"diagram": DiagramCommand(),` (line 66):

```python
        "sequence-diagram": SequenceDiagramCommand(),
        "block-diagram": BlockDiagramCommand(),
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `pytest tests/unit/commands/test_diagram_draw_commands.py tests/unit/actions -v`
Expected: PASS (both new command tests + all action tests)

- [ ] **Step 7: Verify the `schema` catalog picks the groups up automatically**

Run: `python -c "from rhapsody_cli.cli.schema import CommandCatalog; entries = CommandCatalog.build(__import__('rhapsody_cli.cli.cli', fromlist=['build_registry']).build_registry()); print([e['name'] for e in entries])"`
Expected: the list contains `"sequence-diagram"` and `"block-diagram"` (CommandCatalog builds from the real root parser, so no extra wiring).

- [ ] **Step 8: Commit**

```bash
git add src/rhapsody_cli/commands/sequence_diagram_command.py src/rhapsody_cli/commands/block_diagram_command.py src/rhapsody_cli/actions/diagram/__init__.py src/rhapsody_cli/cli/cli.py tests/unit/commands/test_diagram_draw_commands.py
git commit -m "feat(cli): register sequence-diagram and block-diagram groups"
```

---

### Task 5: Help-text smoke check and full gate

**Files:** none new.

- [ ] **Step 1: Verify both commands parse and print help**

Run:
```bash
.venv/bin/rhapsody-cli sequence-diagram draw --help
.venv/bin/rhapsody-cli block-diagram draw --help
```
Expected: usage with `--plan`, `--path`, `--dry-run`, `--yes`, `--print-schema`, and the global `--format`/`-v` flags accepted after the subcommand.

- [ ] **Step 2: Verify `--print-schema` end-to-end (offline, no COM)**

Run: `.venv/bin/rhapsody-cli sequence-diagram draw --print-schema | python -c "import json,sys; json.load(sys.stdin); print('ok')"`
Expected: `ok`. Repeat for `block-diagram draw --print-schema`.

- [ ] **Step 3: Run the full CI gate**

Run: `scripts/ci-local.sh`
Expected: ruff, black, full-tree mypy, unit tests, integration collect-only — all green. (Refresh `.venv-ci` first if dependencies changed.)

- [ ] **Step 4: Commit any formatting fixes**

```bash
git add -A src tests
git commit -m "style: satisfy gate after diagram-draw commands"
```

---

### Task 6: Documentation

**Files:**
- Modify: `README.md` (command list / history `Unreleased` section)

- [ ] **Step 1: Document the two commands**

Add to the README command table a row for `sequence-diagram` and `block-diagram` (one-line: "Draw a whole sequence / SysML block diagram from a JSON/YAML plan document; JSON plans are the AI-agent contract, published via `--print-schema`"), plus an `Unreleased` history entry:

```markdown
### Added
- `sequence-diagram draw` and `block-diagram draw`: build a whole diagram from a single JSON or YAML plan document (`--print-schema` publishes the plan contract; `--dry-run` validates offline).
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: document sequence-diagram and block-diagram draw"
```

---

### Task 7: Windows live integration tests

**Files:**
- Create: `tests/integration/cli/test_diagram_draw_integration.py`

These run only on Windows with Rhapsody (auto-skipped elsewhere — the `tests/integration/` conftest rules apply). Follow the live-run rules in AGENTS.md: `show_gui=False`, `save_all()` before any project switch, no project-directory deletion while Rhapsody runs, diagnose failures through `tests/java_api_bridge.py`.

- [ ] **Step 1: Write the live tests**

```python
"""Live integration for `sequence-diagram draw` / `block-diagram draw` (Windows + Rhapsody)."""

import pytest

from rhapsody_cli.actions.diagram.block_draw import BlockDiagramDrawAction
from rhapsody_cli.actions.diagram.sequence_draw import SequenceDiagramDrawAction
from tests.unit.actions.test_diagram_draw_plan import BLOCK_PLAN, SEQUENCE_PLAN

pytestmark = pytest.mark.integration


def _write_plan(tmp_path, document, name):
    import json

    plan = tmp_path / name
    plan.write_text(json.dumps(document), encoding="utf-8")
    return str(plan)


def test_sequence_draw_roundtrip(live_app_args, tmp_path):
    args = live_app_args(plan=_write_plan(tmp_path, SEQUENCE_PLAN, "seq.json"), path="IntegrationPkg", yes=True, format="json")
    SequenceDiagramDrawAction().execute(args)


def test_block_draw_roundtrip(live_app_args, tmp_path):
    args = live_app_args(plan=_write_plan(tmp_path, BLOCK_PLAN, "bdd.json"), path="IntegrationPkg", yes=True, format="json")
    BlockDiagramDrawAction().execute(args)
```

(The fixture names follow whatever the integration conftest provides — check `tests/integration/conftest.py` at execution time and adapt the app/session fixture usage to its real names; keep assertions on the JSON payload's `diagram.status` and non-empty `results`.)

- [ ] **Step 2: Verify collection-only passes off-Windows**

Run: `pytest tests/integration/cli/test_diagram_draw_integration.py --collect-only -q`
Expected: collected, no import errors.

- [ ] **Step 3: Run live on Windows, resolve the four audit live-verify items**

Items from the audit table: (1) composition/aggregation diamond orientation — if wrong, swap `link_type_to`/`link_type_from` in `RELATION_LINK_TYPES` and update the unit test; (2) `add_reply_message(None, ...)` — if COM rejects None, make `operation` required for `reply` in the schema/validator; (3) `set_type_declaration("int")`; (4) `add_classifier_role_by_name` with `get_full_path_name()` output. Record outcomes in the PR; diagnose COM failures through the Java bridge before changing wrappers.

- [ ] **Step 4: Commit**

```bash
git add tests/integration/cli/test_diagram_draw_integration.py
git commit -m "test(integration): live pass for diagram draw commands"
```

---

### Task 8: Branch, PR, and merge checklist

- [ ] **Step 1: Branch** (never commit to `main`): `feature/diagram-draw-commands`, created before Task 1.
- [ ] **Step 2: Push and open the PR** with the plan link, the readiness-audit verdict, and the live-verify outcomes from Task 7. No AI attribution in commits.
- [ ] **Step 3: Confirm CI 6/6 green**, then merge per the normal review flow.

---

## Self-review notes

- Spec coverage: declarative JSON+YAML plans (Task 1), `draw` subcommand under `sequence-diagram` / `block-diagram` groups (Tasks 2–4), `--path` as root package (Tasks 2–3), `--print-schema` agent contract (Tasks 2–5), `--dry-run`/`--yes` agent-UX conventions (Tasks 2–3), grouped per-item results (Tasks 2–3), `schema` catalog publication (Task 4 Step 7), live verification (Task 7).
- Model-layer grounding: every COM call in Tasks 2–3 is a verified wrapper member from the audit table; no runtime name probing, no fallback pairs, one authoritative member per call.
- Type consistency: `Dict[str, object]` document values + `cast` at boundaries (matches the codebase's no-`Any` rule); `DrawPlanDocument` method names (`load`, `validate_sequence`, `validate_block`) used identically in both actions; `RELATION_LINK_TYPES` maps exactly the plan's relation kinds minus `generalization`/`dependency`.
