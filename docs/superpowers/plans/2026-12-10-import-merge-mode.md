# Import Merge Mode Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the approved spec `docs/superpowers/specs/2026-12-10-import-merge-mode-design.md`: `import --mode {apply,merge}` (default **merge** — live wins, YAML fills gaps, diagrams merged additively), multi-file `--file` union with conflict-abort, progress logging for import and export, and a readable grouped result.

**Architecture:** A pure `DocumentUnion` component merges several validated documents (conflicts collected, caller aborts). `RhapsodyImporter` gains `import_mode` ("apply" = today's byte-for-byte behavior, "merge" = gate every optional write through `_should_fill`/`_should_fill_bool` after reading the live value). Diagrams get a mode-aware `_flush_diagrams` branch. Progress lines flow through the existing loggers (stderr + logfile; stdout stays pipe-safe). The readable grouped result is an action-side rendering concern.

**Tech Stack:** Python 3.8+ (mypy target 3.9), pytest with `MagicMock` fakes, pywin32-generated wrappers under `src/rhapsody_cli/models/com/telelogic/rhapsody/core/`.

## Global Constraints

- **No `getattr()`/`setattr()`/`hasattr()` in `src/**`** (AGENTS.md). Merge gates read live values through *statically named* lambdas (`self._read_current(lambda: operation.returns)`); dynamic member-name access is forbidden. The two sanctioned waivers (`ComHelper.get/set_com_property`, registry `__getattr__`) are untouched.
- **Class-based architecture** (AGENTS.md): new behavior is a method on the owning class — the union is a class (`DocumentUnion`), the gates are `RhapsodyImporter` methods, the grouped rendering is an `ImportAction`/`ExportAction` method.
- **Guard policy (SWR_XCH_009):** one rejected field/element warns-and-skips, never aborts (union conflicts are the exception — they abort *before* any COM work).
- **`apply` mode is byte-for-byte today's behavior.** Every existing write path stays; gates open unconditionally in apply mode. The only exception is `Type.kind`, which today is never written for *found* types — its merge-only fill is guarded by `import_mode == "merge"` explicitly.
- Schema v3 is frozen; `SCHEMA_VERSION` stays 3. Payload changes are additive (`mode`, `filled`, `files`).
- **Importer class default is `"apply"`** (deliberate deviation from spec §8's class-level default): the existing `test_importer.py` suite (~65 tests) constructs `RhapsodyImporter` directly and pins legacy semantics. The spec's user-facing contract — merge as the default — is enforced at the CLI (`--mode` default `"merge"`). Note this deviation in the PR body.
- Commit early with explicit `git add` paths (shared-tree rule). Run `pytest tests/unit/` per task; `scripts/ci-local.sh` before the final push.
- TDD: every task writes the failing test first, sees it fail, implements, sees it pass, commits.
- **Branch:** implement on `feature/import-merge-mode`, created off up-to-date `origin/main` (`git fetch` first; merge `origin/main` in before opening the PR). The PR body must note the importer-class-default deviation (apply) from spec §8 and that `filled` counts gate-opened writes (attempted, not only successful).
- **Logger names:** exchange classes inherit the class attribute `logger = logging.getLogger("rhapsody_cli.exchange.core")` from `RhapsodyModelHelper` — importer/exporter progress tests target that logger name in `caplog.at_level(...)`. Action classes log under their own class name (`ImportAction`/`ExportAction`).

## File Structure

- Create: `src/rhapsody_cli/exchange/document_union.py` — pure multi-document union with conflict collection (no COM).
- Create: `tests/unit/exchange/test_document_union.py` — union unit tests.
- Modify: `src/rhapsody_cli/exchange/importer.py` — `import_mode`, merge gates, diagram merge branch, progress counters, `filled` stat.
- Modify: `src/rhapsody_cli/exchange/exporter.py` — per-child progress lines.
- Modify: `src/rhapsody_cli/actions/transfer/importer.py` — `--mode`, multi-file `--file`, union/conflict handling, start/completion lines, grouped result.
- Modify: `src/rhapsody_cli/actions/transfer/export.py` — completion line, grouped result.
- Modify: `tests/unit/exchange/test_importer.py`, `tests/unit/exchange/test_exporter.py`, `tests/unit/actions/test_transfer.py`, `tests/unit/actions/test_exchange_payload.py` — new merge tests + legacy suites pinned to `--mode apply`.
- Modify: `README.md` — Breaking/Added release-notes entries.

---

### Task 1: `DocumentUnion` — pure multi-document union with conflict collection

**Files:**
- Create: `src/rhapsody_cli/exchange/document_union.py`
- Test: `tests/unit/exchange/test_document_union.py`

**Interfaces:**
- `DocumentUnion.merge(documents: List[Tuple[str, Dict[str, object]]]) -> Dict[str, object]` — returns the union of one or more validated documents; `documents` are `(source_label, document)` pairs.
- `DocumentUnion.conflicts: List[UnionConflict]` — structured conflicts (`context`, `field`, `first_source`, `first_value`, `second_source`, `second_value`); the caller renders and aborts.
- `DocumentUnion.overlaps: int` — number of same-identity element pairs that were merged.
- Merge rules (spec §4): key present in one file only → taken; equal values kept once; different values → conflict; `children` recurse by `(type, name)` per container; `arguments`/`literals` merge by `name`, `graphics` by `model_element`, entries recurse field-wise; `stereotypes`/`provided_interfaces`/`required_interfaces`/`elements`/`scope` merge as order-preserving sets; `tags` merge per key with the conflict rule.

- [ ] **Step 1: Write the failing tests**

Create `tests/unit/exchange/test_document_union.py`:

```python
"""Tests for DocumentUnion — multi-file exchange document union.

UTS_XCH_00110: union fills fields missing from the first document
UTS_XCH_00111: identical values are kept once
UTS_XCH_00112: differing values are conflicts with file attribution
UTS_XCH_00113: children merge recursively by (type, name)
UTS_XCH_00114: arguments merge by name; graphics merge by model_element
UTS_XCH_00115: list-of-strings fields merge as order-preserving sets
UTS_XCH_00116: tags merge per key with the conflict rule
UTS_XCH_00117: union is order-independent (same inputs, any order)
UTS_XCH_00118: overlaps counts merged pairs; single document passes through
"""

from typing import Any, Dict, List, cast

import pytest

from rhapsody_cli.exchange.document_union import DocumentUnion


def _doc(*specs: Dict[str, object]) -> Dict[str, object]:
    return {"version": 3, "project": "P", "rhapsody-model": list(specs)}


def _cls(name: str, **fields: object) -> Dict[str, object]:
    fields.update({"name": name, "type": "Class"})
    return fields


class TestUnionFillAndKeep:
    """UTS_XCH_00110/00111/00118: gap-fill, identical keep, passthrough."""

    def test_later_file_fills_field_missing_from_first(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", visibility="public"))), ("b.yaml", _doc(_cls("X", multiplicity="1")))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert specs[0]["visibility"] == "public"
        assert specs[0]["multiplicity"] == "1"
        assert unioner.conflicts == []

    def test_identical_values_kept_once(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", visibility="public"))), ("b.yaml", _doc(_cls("X", visibility="public")))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert specs[0]["visibility"] == "public"
        assert unioner.conflicts == []

    def test_single_document_passes_through_and_counts_no_overlaps(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X")))])
        assert unioner.overlaps == 0
        assert union["rhapsody-model"] == [_cls("X")]


class TestUnionConflicts:
    """UTS_XCH_00112: conflicts are collected with file attribution."""

    def test_conflicting_scalar_is_collected_not_resolved(self) -> None:
        unioner = DocumentUnion()
        unioner.merge([("a.yaml", _doc(_cls("X", multiplicity="1"))), ("b.yaml", _doc(_cls("X", multiplicity="0..*")))])
        assert len(unioner.conflicts) == 1
        conflict = unioner.conflicts[0]
        assert conflict["field"] == "multiplicity"
        assert {conflict["first_source"], conflict["second_source"]} == {"a.yaml", "b.yaml"}
        assert conflict["first_value"] == "1"
        assert conflict["second_value"] == "0..*"

    def test_all_conflicts_across_files_are_collected(self) -> None:
        unioner = DocumentUnion()
        unioner.merge(
            [
                ("a.yaml", _doc(_cls("X", visibility="public", multiplicity="1"))),
                ("b.yaml", _doc(_cls("X", visibility="private", multiplicity="0..*"))),
            ]
        )
        assert len(unioner.conflicts) == 2

    def test_elements_only_in_one_file_never_conflict(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X"))), ("b.yaml", _doc(_cls("Y")))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert [spec["name"] for spec in specs] == ["X", "Y"]
        assert unioner.conflicts == []


class TestUnionChildrenAndIdentityLists:
    """UTS_XCH_00113/00114: recursion and identity-keyed list merges."""

    def test_children_merge_recursively_by_type_and_name(self) -> None:
        unioner = DocumentUnion()
        first = _doc({"name": "P", "type": "Package", "children": [_cls("X", visibility="public")]})
        second = _doc({"name": "P", "type": "Package", "children": [_cls("X", multiplicity="1"), _cls("Y")]})
        union = unioner.merge([("a.yaml", first), ("b.yaml", second)])
        packages = cast(List[Dict[str, object]], union["rhapsody-model"])
        children = cast(List[Dict[str, object]], packages[0]["children"])
        assert [child["name"] for child in children] == ["X", "Y"]
        assert children[0]["visibility"] == "public"
        assert children[0]["multiplicity"] == "1"
        assert unioner.overlaps == 2  # the Package and its Class X

    def test_arguments_merge_by_name(self) -> None:
        unioner = DocumentUnion()
        first = _doc({"name": "op", "type": "Operation", "arguments": [{"name": "speed", "type": "Argument", "direction": "in"}]})
        second = _doc({"name": "op", "type": "Operation", "arguments": [{"name": "speed", "type": "Argument", "data_type": "int"}]})
        union = unioner.merge([("a.yaml", first), ("b.yaml", second)])
        operations = cast(List[Dict[str, object]], union["rhapsody-model"])
        arguments = cast(List[Dict[str, object]], operations[0]["arguments"])
        assert arguments[0]["direction"] == "in"
        assert arguments[0]["data_type"] == "int"

    def test_graphics_merge_by_model_element(self) -> None:
        unioner = DocumentUnion()
        graphic_a = {"type": "IRPGraphNode", "model_element": "P::X", "geometry": {"x": 1, "y": 2, "width": 3, "height": 4}}
        graphic_b = {"type": "IRPGraphNode", "model_element": "P::Y"}
        first = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [graphic_a]})
        second = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [graphic_b]})
        union = unioner.merge([("a.yaml", first), ("b.yaml", second)])
        diagrams = cast(List[Dict[str, object]], union["rhapsody-model"])
        graphics = cast(List[Dict[str, object]], diagrams[0]["graphics"])
        assert len(graphics) == 2

    def test_conflicting_geometry_is_a_conflict(self) -> None:
        unioner = DocumentUnion()
        first = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::X", "geometry": {"x": 1, "y": 2, "width": 3, "height": 4}}]})
        second = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::X", "geometry": {"x": 9, "y": 9, "width": 3, "height": 4}}]})
        unioner.merge([("a.yaml", first), ("b.yaml", second)])
        assert len(unioner.conflicts) == 1
        assert unioner.conflicts[0]["field"] == "geometry"


class TestUnionListsAndTags:
    """UTS_XCH_00115/00116: set-lists and tags."""

    def test_stereotypes_merge_as_set(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", **{"stereotypes": ["Interface"]}))), ("b.yaml", _doc(_cls("X", **{"stereotypes": ["Interface", "SwComponent"]})))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert specs[0]["stereotypes"] == ["Interface", "SwComponent"]

    def test_tags_conflict_on_different_values(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", **{"tags": {"status": "draft"}}))), ("b.yaml", _doc(_cls("X", **{"tags": {"status": "final"}})))])
        assert len(unioner.conflicts) == 1
        assert unioner.conflicts[0]["field"] == "tag 'status'"


class TestUnionOrderIndependence:
    """UTS_XCH_00117: same inputs in any order produce the same conflicts."""

    def test_conflicts_are_order_independent(self) -> None:
        first = _doc(_cls("X", multiplicity="1"))
        second = _doc(_cls("X", multiplicity="0..*"))
        forward = DocumentUnion()
        forward.merge([("a.yaml", first), ("b.yaml", second)])
        reverse = DocumentUnion()
        reverse.merge([("b.yaml", second), ("a.yaml", first)])
        key = lambda conflict: (conflict["field"], conflict["first_value"], conflict["second_value"], conflict["first_source"], conflict["second_source"])
        assert sorted(map(key, forward.conflicts)) == sorted(map(key, reverse.conflicts))
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_document_union.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'rhapsody_cli.exchange.document_union'`

- [ ] **Step 3: Implement `DocumentUnion`**

Create `src/rhapsody_cli/exchange/document_union.py`:

```python
"""Union of several exchange documents into one (multi-file import).

Elements with the same (type, name) in the same container position are merged
field-by-field; a field set by several files with different values is a
conflict — nothing is given precedence and nothing is dropped. All conflicts
are collected with file attribution; the caller reports them and aborts the
import when any exist, so a conflict never reaches the importer.

SWR_XCH_001: Import Command (multi-file union)
"""

from typing import Dict, List, Tuple, TypedDict, cast

from rhapsody_cli.exchange.schema import ExchangeSchema

# List-of-dict fields whose entries are matched by an identity key inside each entry.
_IDENTITY_LIST_KEY: Dict[str, str] = {"arguments": "name", "literals": "name", "graphics": "model_element"}
# List-of-string fields merged as an order-preserving set (never a conflict).
_SET_LIST_KEYS = frozenset({"stereotypes", "provided_interfaces", "required_interfaces", "elements", "scope"})


class UnionConflict(TypedDict):
    """One conflicting field definition, attributed to both source files."""

    context: str
    field: str
    first_source: str
    first_value: object
    second_source: str
    second_value: object


class DocumentUnion:
    """Union several validated exchange documents into one.

    Input is a list of ``(source_label, document)`` pairs; the label names the
    file in conflict reports. ``conflicts`` accumulates across the whole union
    — the caller renders them and aborts when non-empty. Union results are
    order-independent: the same inputs in any order produce the same union or
    the same conflicts, because no rule ever prefers one file over another.
    """

    def __init__(self) -> None:
        self.conflicts: List[UnionConflict] = []
        self.overlaps: int = 0

    def merge(self, documents: List[Tuple[str, Dict[str, object]]]) -> Dict[str, object]:
        """Return the union document of one or more validated documents."""
        if not documents:
            raise ValueError("no documents to union")
        union = documents[0][1]
        base_source = documents[0][0]
        for source, document in documents[1:]:
            union = self._union_documents(union, document, base_source, source, "<document>")
        return union

    def _union_documents(self, first: Dict[str, object], second: Dict[str, object], first_source: str, second_source: str, context: str) -> Dict[str, object]:
        """Merge two element documents field-by-field (``second`` fills gaps)."""
        union = dict(first)
        for key, second_value in second.items():
            if key not in first:
                union[key] = second_value
                continue
            union[key] = self._merge_field(key, first[key], second_value, first_source, second_source, context)
        return union

    def _merge_field(self, key: str, first_value: object, second_value: object, first_source: str, second_source: str, context: str) -> object:
        """Merge one field present in both documents."""
        if key == ExchangeSchema.CHILDREN_KEY:
            return self._merge_children(first_value, second_value, first_source, second_source)
        if key in _IDENTITY_LIST_KEY:
            return self._merge_identity_list(key, first_value, second_value, first_source, second_source)
        if key in _SET_LIST_KEYS:
            return self._merge_set_list(first_value, second_value)
        if key == ExchangeSchema.TAGS_KEY:
            return self._merge_tags(first_value, second_value, first_source, second_source)
        if first_value == second_value:
            return first_value
        self._record_conflict(context, key, first_value, second_value, first_source, second_source)
        return first_value  # placeholder: the caller aborts while conflicts exist

    def _merge_children(self, first_value: object, second_value: object, first_source: str, second_source: str) -> List[Dict[str, object]]:
        """Merge ``children`` lists by (type, name); unmatched entries append."""
        union = list(cast(List[Dict[str, object]], first_value))
        positions: Dict[Tuple[str, str], int] = {}
        for index, child in enumerate(union):
            positions[self._child_identity(child)] = index
        for child in cast(List[Dict[str, object]], second_value):
            identity = self._child_identity(child)
            if identity in positions:
                position = positions[identity]
                self.overlaps += 1
                context = f"{identity[0]} '{identity[1]}'"
                union[position] = self._union_documents(union[position], child, first_source, second_source, context)
            else:
                positions[identity] = len(union)
                union.append(child)
        return union

    @staticmethod
    def _child_identity(child: Dict[str, object]) -> Tuple[str, str]:
        return (cast(str, child.get(ExchangeSchema.TYPE_KEY)), cast(str, child.get(ExchangeSchema.NAME_KEY)))

    def _merge_identity_list(self, key: str, first_value: object, second_value: object, first_source: str, second_source: str) -> List[Dict[str, object]]:
        """Merge list-of-dict fields entry-wise by the field's identity key."""
        identity_key = _IDENTITY_LIST_KEY[key]
        union = list(cast(List[Dict[str, object]], first_value))
        positions: Dict[object, int] = {}
        for index, item in enumerate(union):
            positions[item.get(identity_key)] = index
        for item in cast(List[Dict[str, object]], second_value):
            identity = item.get(identity_key)
            if identity in positions:
                position = positions[identity]
                self.overlaps += 1
                union[position] = self._union_documents(union[position], item, first_source, second_source, context=f"'{identity}'")
            else:
                positions[identity] = len(union)
                union.append(item)
        return union

    @staticmethod
    def _merge_set_list(first_value: object, second_value: object) -> List[object]:
        """Merge list-of-string fields as an order-preserving set."""
        union = list(cast(List[object], first_value))
        for item in cast(List[object], second_value):
            if item not in union:
                union.append(item)
        return union

    def _merge_tags(self, first_value: object, second_value: object, first_source: str, second_source: str) -> Dict[str, object]:
        """Merge ``tags`` per key; differing values for one key are conflicts."""
        union = dict(cast(Dict[str, object], first_value))
        for key, value in cast(Dict[str, object], second_value).items():
            if key not in union:
                union[key] = value
            elif union[key] != value:
                self._record_conflict("<tags>", f"tag '{key}'", union[key], value, first_source, second_source)
        return union

    def _record_conflict(self, context: str, field: str, first_value: object, second_value: object, first_source: str, second_source: str) -> None:
        self.conflicts.append(
            UnionConflict(
                context=context,
                field=field,
                first_source=first_source,
                first_value=first_value,
                second_source=second_source,
                second_value=second_value,
            )
        )
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/unit/exchange/test_document_union.py -q`
Expected: PASS (all)

- [ ] **Step 5: Lint and commit**

```bash
.venv/bin/ruff check src/rhapsody_cli/exchange/document_union.py tests/unit/exchange/test_document_union.py
.venv/bin/black src/rhapsody_cli/exchange/document_union.py tests/unit/exchange/test_document_union.py
git add src/rhapsody_cli/exchange/document_union.py tests/unit/exchange/test_document_union.py
git commit -m "feat(exchange): DocumentUnion — multi-file union with conflict collection"
```

---

### Task 2: ImportAction multi-file — `--file` list, per-file validation, union, conflict abort

**Files:**
- Modify: `src/rhapsody_cli/actions/transfer/importer.py`
- Test: `tests/unit/actions/test_transfer.py`

- [ ] **Step 1: Write the failing tests**

Add to `tests/unit/actions/test_transfer.py` (module imports gain `from rhapsody_cli.exchange.document_union import DocumentUnion` — not needed here — and `from pathlib import Path` if absent; the file already has `Path` via `tmp_path` usage only — add `import argparse` only if missing):

```python
class TestMultiFileImport:
    """Several --file values union into one document; conflicts abort before COM."""

    def _args(self, tmp_path: Any, files: List[str]) -> argparse.Namespace:
        return argparse.Namespace(
            path=None,
            file=[str(tmp_path / name) for name in files],
            file_format=None,
            mode="merge",
            dry_run=False,
            no_save=True,
            strict=False,
            format="json",
        )

    def _write_doc(self, tmp_path: Any, name: str, text: str) -> None:
        (tmp_path / name).write_text(text, encoding="utf-8")

    def test_two_files_union_and_import_once(self, tmp_path: Any) -> None:
        action = ImportAction()
        self._write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, visibility: public}\n")
        self._write_doc(tmp_path, "b.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, multiplicity: '1'}\n  - {name: Y, type: Class}\n")
        captured: Dict[str, object] = {}

        def fake_import(data: Dict[str, object], package: object) -> Dict[str, object]:
            captured["document"] = data
            return {"created": 2, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.side_effect = fake_import
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(self._args(tmp_path, ["a.yaml", "b.yaml"]))

        document = cast(Dict[str, object], captured["document"])
        specs = cast(List[Dict[str, object]], document["rhapsody-model"])
        assert [spec["name"] for spec in specs] == ["X", "Y"]
        assert specs[0]["visibility"] == "public"
        assert specs[0]["multiplicity"] == "1"
        assert mock_importer_cls.return_value.import_template.call_count == 1

    def test_conflicting_files_abort_before_any_import(self, tmp_path: Any) -> None:
        action = ImportAction()
        self._write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, multiplicity: '1'}\n")
        self._write_doc(tmp_path, "b.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, multiplicity: '0..*'}\n")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with pytest.raises(CliExecutionError) as exc_info:
                        action.execute(self._args(tmp_path, ["a.yaml", "b.yaml"]))

        assert "Conflicting definitions" in str(exc_info.value)
        assert exc_info.value.exit_code == 2
        mock_importer_cls.return_value.import_template.assert_not_called()

    def test_per_file_validation_error_is_file_attributed(self, tmp_path: Any) -> None:
        action = ImportAction()
        self._write_doc(tmp_path, "good.yaml", "version: 3\nproject: P\nrhapsody-model: []\n")
        self._write_doc(tmp_path, "bad.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {type: Class}\n")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(self._args(tmp_path, ["good.yaml", "bad.yaml"]))

        assert str(exc_info.value).startswith("bad.yaml:")

    def test_stdin_may_appear_at_most_once(self, capsys: pytest.CaptureFixture) -> None:
        action = ImportAction()
        args = argparse.Namespace(path=None, file=["-", "-"], file_format=None, mode="merge", dry_run=False, no_save=True, strict=False, format="json")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "at most once" in str(exc_info.value)
```

Add `from typing import Any` to the test module imports if absent (it is present), and `List` (present).

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/pytest tests/unit/actions/test_transfer.py::TestMultiFileImport -q`
Expected: FAIL — `args.file` is a list but `execute` calls `yaml_io.read(args.file, ...)` with a list (`TypeError`/`OSError`), and `--mode` is unknown so `args.mode` is unset on the real parser.

- [ ] **Step 3: Implement multi-file handling in `ImportAction`**

In `src/rhapsody_cli/actions/transfer/importer.py`:

1. Imports gain `from typing import Optional, Tuple` and `from rhapsody_cli.exchange.document_union import DocumentUnion`:

```python
from typing import Dict, List, Optional, Tuple, cast
```

2. `init_arguments` — `--file` becomes multi-value:

```python
        parser.add_argument(
            "--file",
            required=True,
            nargs="+",
            action="extend",
            help="Input YAML/JSON file path(s); repeat --file or list several (use '-' once for stdin; format inferred from each extension)",
        )
```

3. `execute` — replace the read/validate block (everything from `yaml_io = RhapsodyYaml()` through `elements_by_type = ...`) with:

```python
            sources: List[str] = list(args.file)
            if sources.count("-") > 1:
                raise CliExecutionError(
                    "stdin ('-') may appear at most once among --file values",
                    exit_code=2,
                    category="validation",
                )
            yaml_io = RhapsodyYaml()
            documents: List[Tuple[str, Dict[str, object]]] = []
            stdin_text: Optional[str] = None
            for source in sources:
                if source == "-":
                    if stdin_text is None:
                        stdin_text = sys.stdin.read()
                    data = yaml_io.loads(stdin_text, "<stdin>", args.file_format)
                else:
                    data = yaml_io.read(source, args.file_format)
                try:
                    counts = ExchangeDocumentValidator.validate_document(data)
                except CliExecutionError as exc:
                    raise CliExecutionError(f"{source}: {exc}") from exc
                documents.append((source, data))
                self.logger.info("Reading %s (%d elements)", "<stdin>" if source == "-" else source, sum(counts.values()))
            union = DocumentUnion()
            data = union.merge(documents)
            if union.conflicts:
                lines = [
                    f"Conflicting definitions for {conflict['context']} field '{conflict['field']}': "
                    f"{conflict['first_source']}={conflict['first_value']!r} vs {conflict['second_source']}={conflict['second_value']!r}"
                    for conflict in union.conflicts
                ]
                raise CliExecutionError(
                    f"{len(lines)} conflicting definition(s) across input files:\n" + "\n".join(lines),
                    exit_code=2,
                    category="validation",
                    hint="Align the conflicting fields across the files (or import them one at a time).",
                )
            # Reject a malformed union before anything is created; the same
            # walk yields the per-type counts --dry-run reports.
            elements_by_type = ExchangeDocumentValidator.validate_document(data)
            self.logger.info(
                "Merged %d document(s): %d element(s) (%d overlap(s) merged, %d conflict(s))",
                len(documents),
                sum(elements_by_type.values()),
                union.overlaps,
                len(union.conflicts),
            )
```

(The triple `validate_document(data)` on the union is cheap and keeps the counts contract; `import_template` re-validates.)

4. Payload keys — in the dry-run payload and the result payload, replace `"file": args.file` with:

```python
            source_label = args.file[0] if len(args.file) == 1 else args.file
```

and use `"file": source_label` for single-file runs, `"files": list(args.file)` for multi-file runs. Concretely, in **both** payloads:

```python
            source_payload: Dict[str, object] = {"file": args.file[0]} if len(args.file) == 1 else {"files": list(args.file)}
```

then `payload = {**source_payload, "target_path": target_path, ...}` (dry-run keeps `"dry_run": True` first).

5. The confirmation line and the completion line adapt:

```python
            files_label = args.file[0] if len(args.file) == 1 else f"{len(args.file)} files"
            ActionSupport.confirm_or_dry_run(args, f"import {files_label} into package")
```

and at the end `self.logger.info("Imported %s into package", files_label)`.

The `args.file == "-"` check disappears (stdin is now one possible source among several).

- [ ] **Step 4: Run the transfer suite — expect exactly the new tests to pass and the legacy single-file tests to fail on payload shape**

Run: `.venv/bin/pytest tests/unit/actions/test_transfer.py tests/unit/actions/test_exchange_payload.py -q`
Expected: `TestMultiFileImport` PASS; legacy tests that assert `"file": ...` payloads still pass (single-file keeps `file`); tests passing `args.file` as a *string* (`MagicMock(file="in.yaml", ...)`) now hit `list(args.file)` which iterates the **string** into characters — this is the intended breakage. Fix by converting those `file="in.yaml"` constructor kwargs to `file=["in.yaml"]` in `tests/unit/actions/test_transfer.py` and `tests/unit/actions/test_exchange_payload.py` (every occurrence; `file=str(yaml_file)` → `file=[str(yaml_file)]`, `file="-"` → `file=["-"]`, `file=[str(plan)]` already a list stays). Run a scripted pass and verify:

```bash
.venv/bin/python - << 'EOF'
import pathlib
for name in ["tests/unit/actions/test_transfer.py", "tests/unit/actions/test_exchange_payload.py"]:
    path = pathlib.Path(name)
    text = path.read_text()
    text = text.replace('file="in.yaml"', 'file=["in.yaml"]')
    text = text.replace('file=str(existing)', 'file=[str(existing)]')
    text = text.replace('file=str(yaml_file)', 'file=[str(yaml_file)]')
    text = text.replace('file=str(plan)', 'file=[str(plan)]')
    text = text.replace('file="-"', 'file=["-"]')
    text = text.replace('file="sensors.yaml"', 'file=["sensors.yaml"]')
    text = text.replace('file="out.yaml"', 'file=["out.yaml"]')
    path.write_text(text)
print("patched")
EOF
grep -n 'file="' tests/unit/actions/test_transfer.py tests/unit/actions/test_exchange_payload.py | grep -v "file=\[" || echo "all file args are lists"
```

Also update the overwrite-guard-adjacent export tests? No — `export` keeps single `--file`; only import tests change. If the grep still finds bare `file="..."` occurrences in import tests (kwargs spelled differently, e.g. `file=str(existing)` inside `Namespace(...)`), patch them individually.

- [ ] **Step 5: Run the full actions+exchange suites**

Run: `.venv/bin/pytest tests/unit/actions/ tests/unit/exchange/ -q`
Expected: PASS (the two pre-existing failures on this branch base — if any remain from main — stay out of scope; verify with `git stash` if unsure).

- [ ] **Step 6: Lint and commit**

```bash
.venv/bin/ruff check src/rhapsody_cli/actions/transfer/ tests/unit/actions/
.venv/bin/black src/rhapsody_cli/actions/transfer/importer.py tests/unit/actions/test_transfer.py tests/unit/actions/test_exchange_payload.py
git add src/rhapsody_cli/actions/transfer/importer.py tests/unit/actions/test_transfer.py tests/unit/actions/test_exchange_payload.py
git commit -m "feat(import): multi-file --file unions documents and aborts on conflicts"
```

---

### Task 3: `--mode {apply,merge}` — CLI default merge, importer `import_mode` (class default apply)

**Files:**
- Modify: `src/rhapsody_cli/actions/transfer/importer.py`
- Modify: `src/rhapsody_cli/exchange/importer.py`
- Test: `tests/unit/actions/test_transfer.py`, `tests/unit/cli/test_cli.py`

**Deviation note (PR body):** the importer *class* attribute defaults to `"apply"` — the existing direct-construction unit suite pins legacy semantics; the spec's user-facing default (merge) lives at the CLI flag, which the action forwards explicitly on every run.

- [ ] **Step 1: Write the failing tests**

In `tests/unit/cli/test_cli.py`, add (module has `parser` fixtures — mirror the existing parse_args style):

```python
def test_import_mode_defaults_to_merge() -> None:
    """The import command defaults to merge mode (spec §2)."""
    commands = build_registry()
    parser = build_root_parser(commands)
    namespace = parser.parse_args(["import", "--file", "model.yaml"])
    assert namespace.mode == "merge"


def test_import_mode_apply_is_explicit() -> None:
    commands = build_registry()
    parser = build_root_parser(commands)
    namespace = parser.parse_args(["import", "--file", "model.yaml", "--mode", "apply"])
    assert namespace.mode == "apply"
```

(Adapt to the file's existing registry/parser helper names — read its imports first; `build_registry`/`build_root_parser` are imported from `rhapsody_cli.cli.cli`.)

In `tests/unit/actions/test_transfer.py`, add to `TestMultiFileImport`:

```python
    def test_payload_reports_mode(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        import json as _json

        action = ImportAction()
        self._write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model: []\n")
        args = self._args(tmp_path, ["a.yaml"])
        args.mode = "merge"

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(args)

        payload = _json.loads(capsys.readouterr().out)
        assert payload["mode"] == "merge"
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/cli/test_cli.py -k import_mode tests/unit/actions/test_transfer.py::TestMultiFileImport::test_payload_reports_mode -q`
Expected: FAIL — unknown `--mode` argument / missing payload key.

- [ ] **Step 3: Implement**

`src/rhapsody_cli/actions/transfer/importer.py` — `init_arguments` gains:

```python
        parser.add_argument(
            "--mode",
            choices=["apply", "merge"],
            default="merge",
            help="apply: overwrite fields and replace matching diagrams (legacy behavior); merge (default): live wins, YAML fills gaps, diagrams merged additively",
        )
```

`execute` — after `importer = RhapsodyImporter(app=app)`:

```python
            importer.import_mode = args.mode
```

payloads (dry-run and result) gain `"mode": args.mode`.

`src/rhapsody_cli/exchange/importer.py` — class attribute on `RhapsodyImporter`:

```python
    #: Wiring semantics: "apply" overwrites fields and replaces matching diagrams
    #: (legacy behavior); "merge" keeps live values and only fills gaps.
    #: Class default is "apply" so direct API users keep legacy semantics; the
    #: CLI forwards its own --mode default (merge) explicitly on every run.
    import_mode: str = "apply"
```

- [ ] **Step 4: Verify**

Run: `.venv/bin/pytest tests/unit/cli/test_cli.py tests/unit/actions/ tests/unit/exchange/ -q`
Expected: PASS (MagicMock `args.mode` child mocks compare unequal to `"merge"`, so legacy direct-execute tests keep apply semantics — real parser namespaces always carry the flag).

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/actions/transfer/importer.py src/rhapsody_cli/exchange/importer.py tests/unit/cli/test_cli.py tests/unit/actions/test_transfer.py
git commit -m "feat(import): --mode {apply,merge} with merge as the CLI default"
```

---

### Task 4: Merge gates and `filled` stat — triples carry created-ness, `_should_fill`/`_should_fill_bool`/`_read_current`/`_tally_fill`, description and tag gates

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py`
- Test: `tests/unit/exchange/test_importer.py`

**Design notes:**
- `_Triple` becomes a 4-tuple: the created flag rides along so `filled` counts only gap-fills on *already-existing* elements (spec §7). `_wire_element(parent, spec, element, created=True)` — the default keeps direct test calls legacy.
- Gates: `_should_fill(current)` (None or "" is unset), `_should_fill_bool(current, value)` (upgrade-only: `True` fills, `False` never written), `_read_current(read)` (unreadable → unset). Gates open unconditionally when `import_mode != "merge"`, so apply paths are untouched.
- `_tally_fill()` counts a gate-opened write when merge mode *and* the element pre-existed. Approximation (documented): a gate-opened write that the server then rejects (warn-skip) still counts.
- `_wiring_created` is an instance flag set at `_wire_element` entry (nested argument/literal wiring inside an applier reuses the owning element's flag — documented approximation).

- [ ] **Step 1: Write the failing tests**

Add to `tests/unit/exchange/test_importer.py`:

```python
class TestMergeGates:
    """Merge mode fills gaps only; apply mode writes unconditionally."""

    def _merge_importer(self, project: Optional[IRPModelElement] = None) -> RhapsodyImporter:
        importer = _make_importer(project)
        importer.import_mode = "merge"
        return importer

    def test_should_fill_lets_empty_values_through(self) -> None:
        assert self._merge_importer()._should_fill(None) is True
        assert self._merge_importer()._should_fill("") is True

    def test_should_fill_blocks_set_values_in_merge_mode(self) -> None:
        importer = self._merge_importer()
        importer.import_mode = "merge"
        assert importer._should_fill("public") is False

    def test_apply_mode_always_fills(self) -> None:
        importer = _make_importer()
        importer.import_mode = "apply"
        assert importer._should_fill("public") is True

    def test_bool_gate_is_upgrade_only(self) -> None:
        importer = self._merge_importer()
        assert importer._should_fill_bool(False, True) is True
        assert importer._should_fill_bool(0, True) is True
        assert importer._should_fill_bool(True, False) is False
        assert importer._should_fill_bool(False, False) is False

    def test_description_filled_when_live_empty(self) -> None:
        importer = self._merge_importer(project=MagicMock())
        element = MagicMock()
        element.name = "X"
        element.description = ""
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wire_element(MagicMock(), {"name": "X", "type": "Class", "description": "from yaml"}, element, False)
        assert element.description == "from yaml"
        assert importer.exchange_stats["filled"] == 1

    def test_description_kept_when_live_set(self) -> None:
        importer = self._merge_importer(project=MagicMock())
        element = MagicMock()
        element.name = "X"
        element.description = "live text"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wire_element(MagicMock(), {"name": "X", "type": "Class", "description": "from yaml"}, element, False)
        assert element.description == "live text"
        assert importer.exchange_stats["filled"] == 0

    def test_tags_keep_nonempty_live_values_in_merge(self) -> None:
        importer = self._merge_importer(project=MagicMock())
        element = MagicMock()
        element.name = "X"
        live_tag = MagicMock()
        live_tag.value = "live"
        element.get_tag.return_value = live_tag
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wire_element(MagicMock(), {"name": "X", "type": "Class", "tags": {"status": "yaml"}}, element, False)
        element.set_tag_value.assert_not_called()
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_importer.py::TestMergeGates -q`
Expected: FAIL — `_should_fill`/`_should_fill_bool` missing; `_wire_element` takes 3 args; `_ImportStats` has no `filled`.

- [ ] **Step 3: Implement the plumbing**

`src/rhapsody_cli/exchange/importer.py`:

1. `_ImportStats` gains `filled: int` (add the line inside the TypedDict). `import_template` initializes it:

```python
        self.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
```

2. Triple becomes a 4-tuple — replace the `_Triple` alias:

```python
# (owning container, element document, found/created element, created flag — False when found)
_Triple = Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]
```

3. New gates (place near `_record`):

```python
    #: Set by _wire_element; merge tallies only fill writes on pre-existing elements.
    _wiring_created: bool = True

    def _read_current(self, read: Callable[[], "_T"]) -> Optional["_T"]:
        """Read one live value for the merge gate; unreadable counts as unset."""
        try:
            return read()
        except (AttributeError, RhapsodyRuntimeException):
            return None

    def _should_fill(self, current: object) -> bool:
        """Merge gate for plain fields: apply always writes; merge writes only when live is unset."""
        if self.import_mode != "merge":
            return True
        if current is None or current == "":
            self._tally_fill()
            return True
        return False

    def _should_fill_bool(self, current: object, value: object) -> bool:
        """Merge gate for bool fields: upgrade-only (False is the unset state)."""
        if self.import_mode != "merge":
            return True
        if value is not True:
            return False
        if not current:
            self._tally_fill()
            return True
        return False

    def _tally_fill(self) -> None:
        """Count one gate-opened write on a pre-existing element (merge mode only)."""
        if self.import_mode == "merge" and not self._wiring_created and self.exchange_stats is not None:
            self.exchange_stats["filled"] += 1
```

Add `_T = TypeVar("_T")` near the module aliases and `TypeVar` to the typing import.

4. `_create_tree` records created-ness (capture the stats delta around `_create_element`):

```python
        created_before = self.exchange_stats["created"] if self.exchange_stats is not None else 0
        found_before = self.exchange_stats["found"] if self.exchange_stats is not None else 0
        try:
            element = self._create_element(parent, spec)
        except RhapsodyRuntimeException as exc:
            # Rhapsody refused this type under this container: report it, drop
            # its subtree and keep importing the siblings.
            self._skip(parent, spec, exc)
            triples.append((parent, spec, None, False))
            return
        created = not (self.exchange_stats is not None and self.exchange_stats["found"] > found_before and self.exchange_stats["created"] == created_before)
        triples.append((parent, spec, element, created))
        for child_spec in cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, [])):
            self._create_tree(element, child_spec, triples, diagrams)
```

5. `_flush_diagrams` adapts its two `triples.append(...)`/`_wire_element` sites to the 4-tuple (created=True on the create path, `self._wire_element(*triple)` unchanged):

```python
                triples.append((parent, spec, None, False))
```

```python
            start = len(triples)
            triples.append((parent, spec, element, True))
```

6. `_process_element` unpacks 4-tuples:

```python
        for triple_parent, triple_spec, element, created in triples:
            self._wire_element(triple_parent, triple_spec, element, created)
```

7. `_wire_element` signature and the description gate:

```python
    def _wire_element(self, parent: IRPModelElement, spec: Dict[str, object], element: Optional[IRPModelElement], created: bool = True) -> None:
        """Phase 2: apply common properties and type-specific reference wiring."""
        if element is None:
            return
        self._wiring_created = created
        element_type = ExchangeSchema.normalize_type(cast(str, spec[ExchangeSchema.TYPE_KEY]))

        # Common properties
        self.apply_stereotypes(element, cast(List[str], spec.get("stereotypes", [])))
        self.apply_tags(element, cast(Dict[str, str], spec.get("tags", {})))
        if ExchangeSchema.DESCRIPTION_KEY in spec:
            current_description = self._read_current(lambda: element.description)
            if self._should_fill(current_description):
                try:
                    element.description = cast(str, spec[ExchangeSchema.DESCRIPTION_KEY])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set description on '%s' (%s); skipped", element.name, exc)
```

(The rest of the dispatch chain is unchanged — appliers gain gates in Tasks 5–6.)

8. `apply_tags` gains the merge gate:

```python
        for key, value in tags.items():
            name = key.split("::")[-1]
            try:
                tag = element.get_tag(name)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot resolve tag '%s' on '%s' (%s); skipped", key, element.name, exc)
                continue
            if tag is None:
                continue
            if self.import_mode == "merge":
                try:
                    current_value = tag.value
                except (AttributeError, RhapsodyRuntimeException):
                    current_value = None
                if current_value not in (None, ""):
                    continue  # live tag value wins (spec §3)
            try:
                element.set_tag_value(tag, str(value))
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set tag '%s' on '%s' (%s); skipped", key, element.name, exc)
```

- [ ] **Step 4: Run the exchange suite**

Run: `.venv/bin/pytest tests/unit/exchange/ -q`
Expected: PASS — including the new gates tests. Existing `_wire_element`/`_process_element` tests pass unchanged (created defaults True; apply default mode).

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "feat(exchange): merge gates (_should_fill/_should_fill_bool) and the filled stat"
```

---

### Task 5: Structural appliers — Operation, Attribute, Argument, Type.kind, Object

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py`
- Test: `tests/unit/exchange/test_importer.py`

- [ ] **Step 1: Write the failing tests**

```python
class TestMergeStructuralAppliers:
    """Merge gates on Operation/Attribute/Argument/Type/Object fields."""

    def _merge_importer(self) -> RhapsodyImporter:
        importer = _make_importer(MagicMock())
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        return importer

    def test_operation_is_static_upgrade_only(self) -> None:
        importer = self._merge_importer()
        operation = MagicMock()
        operation.name = "run"
        operation.is_static = 0
        importer._apply_operation_extras(operation, {"is_static": True})
        assert operation.is_static == True  # noqa: E712 - gate opened for the upgrade

    def test_operation_is_static_never_downgrades(self) -> None:
        importer = self._merge_importer()
        operation = MagicMock()
        operation.name = "run"
        operation.is_static = 1
        importer._apply_operation_extras(operation, {"is_static": False})
        assert operation.is_static == 1

    def test_attribute_multiplicity_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        attribute = MagicMock()
        attribute.name = "speed"
        attribute.multiplicity = ""
        importer._apply_attribute_extras(attribute, {"multiplicity": "0..*"})
        assert attribute.multiplicity == "0..*"
        assert importer.exchange_stats["filled"] == 1

    def test_attribute_multiplicity_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        attribute = MagicMock()
        attribute.name = "speed"
        attribute.multiplicity = "1"
        importer._apply_attribute_extras(attribute, {"multiplicity": "0..*"})
        assert attribute.multiplicity == "1"
        assert importer.exchange_stats["filled"] == 0

    def test_type_kind_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        type_element = MagicMock()
        type_element.name = "Colors"
        type_element.kind = ""
        importer._apply_type_extras(type_element, {"kind": "Enumeration"})
        assert type_element.kind == "Enumeration"

    def test_type_kind_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        type_element = MagicMock()
        type_element.name = "Colors"
        type_element.kind = "Structure"
        importer._apply_type_extras(type_element, {"kind": "Enumeration"})
        assert type_element.kind == "Structure"

    def test_object_classifier_kept_when_live_has_one(self) -> None:
        importer = self._merge_importer()
        obj = MagicMock()
        obj.name = "part"
        live_class = MagicMock()
        live_class.name = "LiveClass"
        obj.other_class = live_class
        yaml_class = MagicMock()
        yaml_class.name = "YamlClass"
        importer.resolve_classifier = MagicMock(return_value=yaml_class)  # type: ignore[assignment]
        importer._apply_object_extras(obj, {"classifier": "YamlClass"})
        assert importer._deferred_classifiers == []
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_importer.py::TestMergeStructuralAppliers -q`
Expected: FAIL — no gates yet (upgrade/downgrade cases write unconditionally; `Type.kind` never written for found elements).

- [ ] **Step 3: Implement the gates**

`src/rhapsody_cli/exchange/importer.py` (each method shown in full — replace the existing body):

```python
    def _apply_operation_extras(self, operation: IRPOperation, spec: Dict[str, object]) -> None:
        """Apply Operation-specific fields: return_type, is_static, arguments."""
        if "return_type" in spec:
            current_returns = self._read_current(lambda: operation.returns)
            if self._should_fill(current_returns):
                return_type = cast(str, spec["return_type"])
                classifier = self.resolve_classifier(return_type, "Type")
                if classifier is not None:
                    try:
                        operation.returns = cast(IRPClassifier, classifier)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set return_type on '%s' (%s); skipped", operation.name, exc)
                else:
                    self._warn(
                        "Cannot resolve return_type '%s' for operation '%s'",
                        return_type,
                        operation.name,
                    )
        if "is_static" in spec:
            current_is_static = self._read_current(lambda: operation.is_static)
            if self._should_fill_bool(current_is_static, cast(bool, spec["is_static"])):
                try:
                    operation.is_static = cast(bool, spec["is_static"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_static on '%s' (%s); skipped", operation.name, exc)
        for arg_spec in cast(List[Dict[str, object]], spec.get("arguments", [])):
            arg = self.find_or_create_argument(operation, cast(str, arg_spec["name"]))
            self._apply_argument_extras(arg, arg_spec)

    def _apply_argument_extras(self, arg: IRPModelElement, spec: Dict[str, object]) -> None:
        """Apply Argument-specific fields: data_type, direction, stereotypes, tags."""
        argument = cast(IRPArgument, arg)
        if "data_type" in spec:
            current_type = self._read_current(lambda: argument.type)
            if self._should_fill(current_type):
                data_type = cast(str, spec["data_type"])
                classifier = self.resolve_classifier(data_type)
                if classifier is not None:
                    argument.type = cast(IRPClassifier, classifier)
                else:
                    self._warn(
                        "Cannot resolve data_type '%s' for argument '%s'",
                        data_type,
                        argument.name,
                    )
        if "direction" in spec:
            current_direction = self._read_current(lambda: argument.argument_direction)
            if self._should_fill(current_direction):
                argument.argument_direction = cast(str, spec["direction"])
        # Common properties (parity with the nested-argument path)
        self.apply_stereotypes(arg, cast(List[str], spec.get("stereotypes", [])))
        self.apply_tags(arg, cast(Dict[str, str], spec.get("tags", {})))
```

Add `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument` to the imports (alphabetical, before `irp_attribute`).

> Behavior note: `_apply_argument_extras` loses its bare `# type: ignore[attr-defined]` writes — `IRPArgument` (via `IRPVariable`) declares `type`/`argument_direction`. The unguarded writes stay unguarded (apply-mode parity; the pending typed-handler pass adds guards).

```python
    def _apply_attribute_extras(self, attribute: IRPAttribute, spec: Dict[str, object]) -> None:
        """Apply Attribute-specific fields: data_type, visibility, multiplicity, is_static."""
        if "data_type" in spec:
            current_type = self._read_current(lambda: attribute.type)
            if self._should_fill(current_type):
                data_type = cast(str, spec["data_type"])
                classifier = self.resolve_classifier(data_type, "Type")
                if classifier is not None:
                    try:
                        attribute.type = cast(IRPClassifier, classifier)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set data_type on '%s' (%s); skipped", attribute.name, exc)
                else:
                    self._warn(
                        "Cannot resolve data_type '%s' for attribute '%s'",
                        data_type,
                        attribute.name,
                    )
        if "visibility" in spec:
            current_visibility = self._read_current(lambda: attribute.visibility)
            if self._should_fill(current_visibility):
                try:
                    attribute.visibility = cast(str, spec["visibility"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set visibility on '%s' (%s); skipped", attribute.name, exc)
        if "multiplicity" in spec:
            current_multiplicity = self._read_current(lambda: attribute.multiplicity)
            if self._should_fill(current_multiplicity):
                try:
                    attribute.multiplicity = cast(str, spec["multiplicity"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set multiplicity on '%s' (%s); skipped", attribute.name, exc)
        if "is_static" in spec:
            current_is_static = self._read_current(lambda: attribute.is_static)
            if self._should_fill_bool(current_is_static, cast(bool, spec["is_static"])):
                try:
                    attribute.is_static = cast(bool, spec["is_static"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_static on '%s' (%s); skipped", attribute.name, exc)

    def _apply_type_extras(self, type_element: IRPType, spec: Dict[str, object]) -> None:
        """Apply Type-specific fields: kind (merge-only fill), enumeration literals."""
        if "kind" in spec and self.import_mode == "merge":
            current_kind = self._read_current(lambda: type_element.kind)
            if current_kind in (None, ""):
                try:
                    type_element.kind = cast(str, spec["kind"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set kind on '%s' (%s); skipped", type_element.name, exc)
                self._tally_fill()
        if spec.get("kind") == "Enumeration":
            for literal_spec in cast(List[Dict[str, object]], spec.get("literals", [])):
                literal = self.find_or_create_enumeration_literal(type_element, cast(str, literal_spec["name"]))
                self.apply_stereotypes(literal, cast(List[str], literal_spec.get("stereotypes", [])))
                self.apply_tags(literal, cast(Dict[str, str], literal_spec.get("tags", {})))

    def _apply_object_extras(self, obj: IRPInstance, spec: Dict[str, object]) -> None:
        """Apply Object-specific fields: classifier.

        The Java tool models a typed composition Object with ``setOtherClass``:
        ``ofClass`` is fixed by the owning Class at creation and cannot be
        reassigned, while ``otherClass`` is the reference to the component's
        Class. Apply it in the final pass, after every Class exists.
        Merge mode keeps a live other-class reference; apply mode overwrites
        when the name differs (legacy).
        """
        if "classifier" in spec:
            classifier_name = cast(str, spec["classifier"])
            classifier = self.resolve_classifier(classifier_name, "Class")
            if classifier is not None:
                try:
                    current = obj.other_class
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot read other class on '%s' (%s); skipped", obj.name, exc)
                    return
                if self.import_mode == "merge" and current is not None:
                    return  # live classifier wins (spec §3)
                if current is None or current.name != classifier.name:
                    self._tally_fill()
                    self._deferred_classifiers.append((obj, cast(IRPClassifier, classifier), classifier_name))
            else:
                self._warn(
                    "Cannot resolve classifier '%s' for object '%s'",
                    classifier_name,
                    obj.name,
                )
```

- [ ] **Step 4: Run the exchange suite**

Run: `.venv/bin/pytest tests/unit/exchange/ -q`
Expected: PASS — legacy `_apply_*` tests pass unchanged (apply gates open; MagicMock currents are child mocks: `_read_current` returns them, `_should_fill(child_mock)` → not None/"" → False in merge mode, True in apply mode — the legacy tests run with `import_mode="apply"` class default, so unchanged).

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "feat(exchange): merge gates on structural appliers (Operation/Attribute/Argument/Type/Object)"
```

---

### Task 6: Reference appliers — Dependency, Generalization (typed, `_set_field` deleted), Relation, Port, Event, EventReception, HyperLink, Requirement, Tag, TableView

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py`
- Test: `tests/unit/exchange/test_importer.py`

- [ ] **Step 1: Write the failing tests**

```python
class TestMergeReferenceAppliers:
    """Merge gates on reference and scalar appliers."""

    def _merge_importer(self) -> RhapsodyImporter:
        importer = _make_importer(MagicMock())
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        return importer

    def test_dependency_depends_on_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        dependency = MagicMock()
        dependency.name = "dep"
        dependency.depends_on = None
        target = MagicMock()
        target.name = "Target"
        importer.resolve_classifier = MagicMock(return_value=target)  # type: ignore[assignment]
        importer._apply_dependency_extras(dependency, {"depends_on": "Target"}, MagicMock())
        assert dependency.depends_on == target

    def test_dependency_depends_on_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        dependency = MagicMock()
        dependency.name = "dep"
        live = MagicMock()
        live.name = "Live"
        dependency.depends_on = live
        importer.resolve_classifier = MagicMock(return_value=MagicMock())  # type: ignore[assignment]
        importer._apply_dependency_extras(dependency, {"depends_on": "Other"}, MagicMock())
        assert dependency.depends_on == live

    def test_generalization_visibility_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        generalization = MagicMock()
        generalization.name = "gen"
        generalization.visibility = ""
        generalization.base_class = None
        generalization.is_virtual = 0
        importer.resolve_classifier = MagicMock(return_value=MagicMock())  # type: ignore[assignment]
        importer._apply_generalization_extras(generalization, {"visibility": "public", "base_class": "Base"}, MagicMock())
        assert generalization.visibility == "public"

    def test_relation_is_navigable_upgrade_only(self) -> None:
        importer = self._merge_importer()
        relation = MagicMock()
        relation.name = "rel"
        relation.is_navigable = 0
        importer._apply_relation_extras(relation, {"is_navigable": True}, MagicMock())
        assert relation.is_navigable == True  # noqa: E712

    def test_hyperlink_url_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        link = MagicMock()
        link.name = "link"
        link.url = ""
        link.target = None
        importer._apply_hyperlink_extras(link, {"url": "https://example.com", "target": "T"})
        assert link.url == "https://example.com"

    def test_requirement_id_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        requirement = MagicMock()
        requirement.name = "req"
        requirement.requirement_id = "REQ-1"
        importer._apply_requirement_extras(requirement, {"requirement_id": "REQ-2"})
        assert requirement.requirement_id == "REQ-1"
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_importer.py::TestMergeReferenceAppliers -q`
Expected: FAIL — no gates; `_set_field`-based generalization writes don't consult live values.

- [ ] **Step 3: Implement the gates (full replacement methods)**

Add imports `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization` (after `irp_event_reception`, alphabetical) and `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument` if Task 5 did not already add it.

```python
    def _apply_dependency_extras(self, dependency: IRPDependency, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Dependency-specific fields: source (parent) and target (depends_on)."""
        try:
            dependency.dependent = parent
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set dependency source on '%s' (%s); skipped", dependency.name, exc)
        if "depends_on" in spec:
            current_target = self._read_current(lambda: dependency.depends_on)
            if self._should_fill(current_target):
                depends_on = cast(str, spec["depends_on"])
                target = self.resolve_classifier(depends_on)
                if target is not None:
                    try:
                        dependency.depends_on = target
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set depends_on on '%s' (%s); skipped", dependency.name, exc)
                else:
                    self._warn(
                        "Cannot resolve depends_on '%s' for dependency '%s'",
                        depends_on,
                        dependency.name,
                    )

    def _apply_generalization_extras(self, generalization: IRPModelElement, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Generalization-specific fields: derived_class (parent), base_class, visibility, is_virtual.

        Typed against IRPGeneralization with merge gates; ``derived_class`` is
        structural (the owning parent) and is written unconditionally in both modes.
        """
        typed_generalization = cast(IRPGeneralization, generalization)
        try:
            typed_generalization.derived_class = parent
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set derived_class on '%s' (%s); skipped", typed_generalization.name, exc)
        if "base_class" in spec:
            current_base = self._read_current(lambda: typed_generalization.base_class)
            if self._should_fill(current_base):
                base_class = cast(str, spec["base_class"])
                target = self.resolve_classifier(base_class)
                if target is not None:
                    try:
                        typed_generalization.base_class = cast(IRPClassifier, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set base_class on '%s' (%s); skipped", typed_generalization.name, exc)
                else:
                    self._warn(
                        "Cannot resolve base_class '%s' for generalization '%s'",
                        base_class,
                        typed_generalization.name,
                    )
        if "visibility" in spec:
            current_visibility = self._read_current(lambda: typed_generalization.visibility)
            if self._should_fill(current_visibility):
                try:
                    typed_generalization.visibility = cast(str, spec["visibility"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set visibility on '%s' (%s); skipped", typed_generalization.name, exc)
        if "is_virtual" in spec:
            current_is_virtual = self._read_current(lambda: typed_generalization.is_virtual)
            if self._should_fill_bool(current_is_virtual, cast(bool, spec["is_virtual"])):
                try:
                    typed_generalization.is_virtual = int(cast(bool, spec["is_virtual"]))
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_virtual on '%s' (%s); skipped", typed_generalization.name, exc)
```

Delete `_set_field` (its last callers were the generalization lines just replaced).

> `is_virtual` is an `int` (0/1) in the pywin32 wrapper — the write coerces with `int()`. `base_class`/`derived_class` take `IRPClassifier` per the wrapper.

```python
    def _apply_relation_extras(self, relation: IRPRelation, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Relation-specific fields: from (source), to (target), relation_type, multiplicity, etc."""
        if "from" in spec:
            from_name = cast(str, spec["from"])
            source = self.resolve_classifier(from_name)
            if source is None:
                self._warn(
                    "Cannot resolve from '%s' for relation '%s'; using parent",
                    from_name,
                    relation.name,
                )
                source = parent
        else:
            source = parent
        current_source = self._read_current(lambda: relation.of_class)
        if self._should_fill(current_source):
            try:
                relation.of_class = cast(IRPClassifier, source)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set relation source on '%s' (%s); skipped", relation.name, exc)
        if "to" in spec:
            current_target = self._read_current(lambda: relation.other_class)
            if self._should_fill(current_target):
                to_name = cast(str, spec["to"])
                target = self.resolve_classifier(to_name)
                if target is not None:
                    try:
                        relation.other_class = cast(IRPClassifier, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set relation target on '%s' (%s); skipped", relation.name, exc)
                else:
                    self._warn(
                        "Cannot resolve to '%s' for relation '%s'",
                        to_name,
                        relation.name,
                    )
        if "relation_type" in spec:
            current_relation_type = self._read_current(lambda: relation.relation_type)
            if self._should_fill(current_relation_type):
                try:
                    relation.relation_type = cast(str, spec["relation_type"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set relation_type on '%s' (%s); skipped", relation.name, exc)
        if "multiplicity" in spec:
            current_multiplicity = self._read_current(lambda: relation.multiplicity)
            if self._should_fill(current_multiplicity):
                try:
                    relation.multiplicity = cast(str, spec["multiplicity"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set multiplicity on '%s' (%s); skipped", relation.name, exc)
        if "is_navigable" in spec:
            current_is_navigable = self._read_current(lambda: relation.is_navigable)
            if self._should_fill_bool(current_is_navigable, cast(bool, spec["is_navigable"])):
                try:
                    relation.is_navigable = cast(bool, spec["is_navigable"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_navigable on '%s' (%s); skipped", relation.name, exc)
        if "role" in spec:
            current_role = self._read_current(lambda: relation.relation_role_name)
            if self._should_fill(current_role):
                try:
                    relation.relation_role_name = cast(str, spec["role"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set role on '%s' (%s); skipped", relation.name, exc)
        if "visibility" in spec:
            self._warn(
                "pywin32 exposes IRPRelation.visibility read-only; skipped visibility for relation '%s'",
                relation.name,
            )

    def _apply_port_extras(self, port: IRPPort, spec: Dict[str, object]) -> None:
        """Apply Port-specific fields: is_behavioral, is_reversed, contract, provided/required_interfaces.

        Interface adds are already additive (``_has_element_named``), so they
        need no merge gate.
        """
        if "is_behavioral" in spec:
            current_is_behavioral = self._read_current(lambda: port.is_behavioral)
            if self._should_fill_bool(current_is_behavioral, cast(bool, spec["is_behavioral"])):
                try:
                    port.is_behavioral = cast(bool, spec["is_behavioral"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_behavioral on '%s' (%s); skipped", port.name, exc)
        if "is_reversed" in spec:
            current_is_reversed = self._read_current(lambda: port.is_reversed)
            if self._should_fill_bool(current_is_reversed, cast(bool, spec["is_reversed"])):
                try:
                    port.is_reversed = cast(bool, spec["is_reversed"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_reversed on '%s' (%s); skipped", port.name, exc)
        if "contract" in spec:
            current_contract = self._read_current(lambda: port.port_contract)
            if self._should_fill(current_contract):
                contract_name = cast(str, spec["contract"])
                classifier = self.resolve_classifier(contract_name, "Class")
                if classifier is not None:
                    try:
                        port.port_contract = cast(IRPClass, classifier)
                    except (AttributeError, RhapsodyRuntimeException):
                        # The contract Class may still be mid-wiring; retry at the end.
                        self._deferred_contracts.append((port, cast(IRPClass, classifier), contract_name))
                else:
                    self._warn(
                        "Cannot resolve contract '%s' for port '%s'",
                        contract_name,
                        port.name,
                    )
        for iface_name in cast(List[str], spec.get("provided_interfaces", [])):
            iface = self.resolve_classifier(iface_name, "Class")
            if iface is None:
                self._warn(
                    "Cannot resolve provided_interface '%s' for port '%s'",
                    iface_name,
                    port.name,
                )
                continue
            if self._has_element_named(port.provided_interfaces, iface.name):
                continue
            self._defer_interface_add(port, cast(IRPClass, iface), iface_name, True)
        for iface_name in cast(List[str], spec.get("required_interfaces", [])):
            iface = self.resolve_classifier(iface_name, "Class")
            if iface is None:
                self._warn(
                    "Cannot resolve required_interface '%s' for port '%s'",
                    iface_name,
                    port.name,
                )
                continue
            if self._has_element_named(port.required_interfaces, iface.name):
                continue
            self._defer_interface_add(port, cast(IRPClass, iface), iface_name, False)

    def _apply_event_extras(self, event: IRPEvent, spec: Dict[str, object]) -> None:
        """Apply Event-specific fields: base_event, super_event."""
        if "base_event" in spec:
            current_base = self._read_current(lambda: event.base_event)
            if self._should_fill(current_base):
                base_event_name = cast(str, spec["base_event"])
                target = self.resolve_classifier(base_event_name, "Event")
                if target is not None:
                    try:
                        event.base_event = cast(IRPEvent, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set base_event on '%s' (%s); skipped", event.name, exc)
                else:
                    self._warn(
                        "Cannot resolve base_event '%s' for event '%s'",
                        base_event_name,
                        event.name,
                    )
        if "super_event" in spec:
            current_super = self._read_current(lambda: event.super_event)
            if self._should_fill(current_super):
                super_event_name = cast(str, spec["super_event"])
                target = self.resolve_classifier(super_event_name, "Event")
                if target is not None:
                    try:
                        event.super_event = cast(IRPEvent, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set super_event on '%s' (%s); skipped", event.name, exc)
                else:
                    self._warn(
                        "Cannot resolve super_event '%s' for event '%s'",
                        super_event_name,
                        event.name,
                    )

    def _apply_event_reception_extras(self, reception: IRPEventReception, spec: Dict[str, object]) -> None:
        """Apply EventReception-specific fields: event reference."""
        if "event" in spec:
            current_event = self._read_current(reception.get_event)
            if self._should_fill(current_event):
                event_name = cast(str, spec["event"])
                target = self.resolve_classifier(event_name, "Event")
                if target is not None:
                    try:
                        reception.set_event(cast(IRPEvent, target))
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set event '%s' on reception '%s' (%s); skipped", event_name, reception.name, exc)
                else:
                    self._warn(
                        "Cannot resolve event '%s' for reception '%s'",
                        event_name,
                        reception.name,
                    )

    def _apply_tag_extras(self, tag: IRPTag, spec: Dict[str, object]) -> None:
        """Apply Tag-specific fields.

        ``value``/``multiplicity``/``tag_meta_class`` are writable. ``base`` and
        ``from_profile`` are derived from the tag's profile definition — they
        have no setter in JavaDoc or pywin32 — so those document keys are
        informational and ignored on import (the export side still reads them).
        """
        if "value" in spec:
            current_value = self._read_current(lambda: tag.value)
            if self._should_fill(current_value):
                try:
                    tag.value = cast(str, spec["value"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set value on '%s' (%s); skipped", tag.name, exc)
        if "multiplicity" in spec:
            current_multiplicity = self._read_current(lambda: tag.multiplicity)
            if self._should_fill(current_multiplicity):
                try:
                    tag.multiplicity = cast(str, spec["multiplicity"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set multiplicity on '%s' (%s); skipped", tag.name, exc)
        if "tag_meta_class" in spec:
            current_meta_class = self._read_current(lambda: tag.tag_meta_class)
            if self._should_fill(current_meta_class):
                try:
                    tag.tag_meta_class = cast(str, spec["tag_meta_class"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set tag_meta_class on '%s' (%s); skipped", tag.name, exc)

    def _apply_hyperlink_extras(self, link: IRPHyperLink, spec: Dict[str, object]) -> None:
        """Apply HyperLink-specific fields: url, target."""
        if "url" in spec:
            current_url = self._read_current(lambda: link.url)
            if self._should_fill(current_url):
                try:
                    link.url = cast(str, spec["url"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set url on '%s' (%s); skipped", link.name, exc)
        if "target" in spec:
            current_target = self._read_current(lambda: link.target)
            if self._should_fill(current_target):
                target_name = cast(str, spec["target"])
                target = self.resolve_classifier(target_name)
                if target is None:
                    self._warn("Cannot resolve target '%s' for hyperlink '%s'", target_name, link.name)
                    return
                try:
                    link.target = target
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set target on '%s' (%s); skipped", link.name, exc)

    def _apply_requirement_extras(self, requirement: IRPRequirement, spec: Dict[str, object]) -> None:
        """Apply Requirement-specific fields: requirement_id (body is pywin32-unavailable)."""
        if "requirement_id" in spec:
            current_id = self._read_current(lambda: requirement.requirement_id)
            if self._should_fill(current_id):
                try:
                    requirement.requirement_id = cast(str, spec["requirement_id"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set requirement_id on '%s' (%s); skipped", requirement.name, exc)
        if "body" in spec:
            self._warn(
                "pywin32 exposes no IRPRequirement.body member; skipped body for requirement '%s'",
                requirement.name,
            )
```

TableView is handled in Task 7's file edits? No — it has no diagram coupling; include it here:

```python
    def _apply_table_view_extras(self, view: IRPTableView, spec: Dict[str, object]) -> None:
        """Apply TableView-specific fields.

        ``use_owner_scope`` is not exposed by pywin32 at all — the wrapper's
        ``get/set_use_owner_scope`` are JavaDoc-only stubs (documented
        unavailable), so the key is warned and skipped, never invoked.
        Merge mode unions the live scope with the YAML scope instead of
        replacing it.
        """
        if "include_descendants" in spec:
            current_include = self._read_current(lambda: view.include_descendants)
            if self.import_mode != "merge" or current_include in (None, 0):
                try:
                    view.include_descendants = int(cast(int, spec["include_descendants"]))
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set include_descendants on '%s' (%s); skipped", view.name, exc)
                self._tally_fill()
        if "use_owner_scope" in spec:
            self._warn(
                "pywin32 does not expose IRPTableView.useOwnerScope (JavaDoc-only stub); skipped use_owner_scope for table view '%s'",
                view.name,
            )
        scope_names = list(cast(List[str], spec.get("scope", [])))
        if self.import_mode == "merge":
            live_scope = self._read_current(view.get_scope)
            if live_scope is not None:
                try:
                    for index in range(1, int(live_scope.count) + 1):
                        live_name = cast(str, live_scope.get_item(index).name)
                        if live_name not in scope_names:
                            scope_names.append(live_name)
                except (AttributeError, RhapsodyRuntimeException, TypeError):
                    pass
        targets = [target for name in scope_names if (target := self.resolve_classifier(name)) is not None]
        if not targets:
            return
        try:
            collection = self.app.create_new_collection()
        except Exception:
            self._warn("Cannot create scope collection for table view '%s'; skipped", view.name)
            return
        for target in targets:
            self._try_call(f"add table scope '{target.name}'", partial(collection.add_item, target))
        self._try_call(f"set table scope on '{view.name}'", partial(view.set_scope, collection))
```

- [ ] **Step 4: Run the exchange suite**

Run: `.venv/bin/pytest tests/unit/exchange/ -q`
Expected: PASS (legacy apply tests unchanged).

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "feat(exchange): merge gates on reference appliers; type Generalization and drop _set_field"
```

---

### Task 7: Diagram merge — `_flush_diagrams` never deletes in merge mode, `_apply_diagram_extras` merges additively

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py`
- Test: `tests/unit/exchange/test_importer.py`

- [ ] **Step 1: Write the failing tests**

```python
class TestMergeDiagrams:
    """Merge mode keeps existing diagrams and adds only missing nodes."""

    def _merge_importer(self) -> RhapsodyImporter:
        importer = _make_importer(MagicMock())
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        return importer

    def test_existing_diagram_is_not_deleted_in_merge(self) -> None:
        importer = self._merge_importer()
        existing = MagicMock()
        existing.name = "D"
        parent = MagicMock()
        importer.find_child_by_name = MagicMock(return_value=existing)  # type: ignore[assignment]
        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._flush_diagrams([(parent, {"name": "D", "type": "ObjectModelDiagram"})], triples)
        existing.delete_from_project.assert_not_called()
        assert triples[-1][2] is existing
        assert triples[-1][3] is False

    def test_existing_diagram_is_replaced_in_apply(self) -> None:
        importer = _make_importer(MagicMock())
        importer.import_mode = "apply"
        existing = MagicMock()
        existing.name = "D"
        parent = MagicMock()
        importer.find_child_by_name = MagicMock(return_value=existing)  # type: ignore[assignment]
        created = MagicMock()
        importer._create_element = MagicMock(return_value=created)  # type: ignore[method-assign]
        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._flush_diagrams([(parent, {"name": "D", "type": "ObjectModelDiagram"})], triples)
        existing.delete_from_project.assert_called_once()

    def test_merge_keeps_live_geometry_and_adds_missing_nodes(self) -> None:
        importer = self._merge_importer()
        diagram = MagicMock()
        diagram.name = "D"

        def node(name: str) -> MagicMock:
            node_item = MagicMock()
            node_item.model_object.name = name
            return node_item

        graphics = MagicMock()
        graphics.count = 2
        graphics.get_item.side_effect = [node("Live"), node("Other")]
        diagram.graphical_elements = graphics
        yaml_target = MagicMock()
        yaml_target.name = "New"
        importer.resolve_classifier = MagicMock(return_value=yaml_target)  # type: ignore[assignment]
        importer._apply_diagram_extras(diagram, {"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::New", "geometry": {"x": 5, "y": 6, "width": 7, "height": 8}}]})
        diagram.add_new_node_for_element.assert_called_once()
        args = diagram.add_new_node_for_element.call_args.args
        assert args[0] is yaml_target
        assert args[1:] == (5, 6, 7, 8)

    def test_merge_skips_graphics_for_live_nodes(self) -> None:
        importer = self._merge_importer()
        diagram = MagicMock()
        diagram.name = "D"

        def node(name: str) -> MagicMock:
            node_item = MagicMock()
            node_item.model_object.name = name
            return node_item

        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.side_effect = [node("Live")]
        diagram.graphical_elements = graphics
        yaml_target = MagicMock()
        yaml_target.name = "Live"
        importer.resolve_classifier = MagicMock(return_value=yaml_target)  # type: ignore[assignment]
        importer._apply_diagram_extras(diagram, {"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::Live"}]})
        diagram.add_new_node_for_element.assert_not_called()

    def test_merge_populates_only_elements_missing_from_live(self) -> None:
        importer = self._merge_importer()
        diagram = MagicMock()
        diagram.name = "D"

        def node(name: str) -> MagicMock:
            node_item = MagicMock()
            node_item.model_object.name = name
            return node_item

        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.side_effect = [node("Live")]
        diagram.graphical_elements = graphics
        live_element = MagicMock()
        live_element.name = "Live"
        new_element = MagicMock()
        new_element.name = "New"
        importer.resolve_classifier = MagicMock(side_effect=lambda name: live_element if name.endswith("Live") else new_element)  # type: ignore[assignment]
        importer.app.create_new_collection.side_effect = lambda: MagicMock()
        importer._apply_diagram_extras(diagram, {"name": "D", "type": "ObjectModelDiagram", "elements": ["P::Live", "P::New"]})
        populate_args = diagram.populate_diagram.call_args.args
        added = list(populate_args[0])
        assert [item.name for item in added] == ["New"]
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_importer.py::TestMergeDiagrams -q`
Expected: FAIL — `_flush_diagrams` deletes the existing diagram unconditionally; `_apply_diagram_extras` has no merge branch and no `_live_node_names`.

- [ ] **Step 3: Implement**

`src/rhapsody_cli/exchange/importer.py`:

1. Imports gain `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement` and `Set` in the typing import.

2. `_flush_diagrams` — merge branch before the delete:

```python
    def _flush_diagrams(self, diagrams: List[_DiagramTask], triples: "List[_Triple]") -> None:
        """Last import pass: merge or replace diagrams, then create and wire new ones."""
        while diagrams:
            parent, spec = diagrams.pop(0)
            element_type = cast(str, spec[ExchangeSchema.TYPE_KEY])
            name = cast(str, spec[ExchangeSchema.NAME_KEY])
            try:
                existing = self.find_child_by_name(parent, element_type, name)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._skip(parent, spec, exc)
                continue
            if existing is not None and self.import_mode == "merge":
                # Merge mode: the live diagram stays; wiring fills missing nodes.
                self._record(False)
                triples.append((parent, spec, existing, False))
                self._wire_element(parent, spec, existing, False)
                continue
            if existing is not None:
                try:
                    existing.delete_from_project()
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._skip(parent, spec, exc)
                    continue
            try:
                element = self._create_element(parent, spec)
            except RhapsodyRuntimeException as exc:
                self._skip(parent, spec, exc)
                triples.append((parent, spec, None, False))
                continue
            start = len(triples)
            triples.append((parent, spec, element, True))
            for child_spec in cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, [])):
                self._create_tree(element, child_spec, triples, diagrams)
            for triple in triples[start:]:
                self._wire_element(*triple)
```

> Note: the original code wrapped find+delete in one `try`; the merge branch splits them so a find failure still skips while a delete failure stays apply-mode-only.

3. `_live_node_names` and the `_apply_diagram_extras` merge branches:

```python
    def _live_node_names(self, typed_diagram: IRPDiagram) -> Set[str]:
        """Collect the element names that already have nodes in a live diagram.

        Compared by leaf name (conservative): an unresolved path or a name
        collision skips the YAML graphic instead of duplicating a node.
        """
        names: Set[str] = set()
        graphics = self._read_current(lambda: typed_diagram.graphical_elements)
        if graphics is None:
            return names
        try:
            count = int(graphics.count)
        except (AttributeError, TypeError, RhapsodyRuntimeException):
            return names
        for index in range(1, count + 1):
            try:
                node = cast(IRPGraphElement, graphics.get_item(index))
                model = node.model_object
                names.add(cast(str, model.name))
            except (AttributeError, TypeError, RhapsodyRuntimeException):
                continue
        return names

    def _apply_diagram_extras(self, diagram: IRPModelElement, spec: Dict[str, object]) -> None:
        """Populate a diagram with resolved elements and restore graphics.

        Merge mode on an existing diagram (any live nodes): live geometry wins,
        YAML graphics add nodes only for elements the diagram does not show,
        and ``populate_diagram`` fills elements that have neither a live node
        nor a YAML graphic. A diagram without live nodes takes today's path.
        """
        typed_diagram = cast(IRPDiagram, diagram)
        existing_nodes: Set[str] = set()
        if self.import_mode == "merge":
            existing_nodes = self._live_node_names(typed_diagram)
        merging = self.import_mode == "merge" and bool(existing_nodes)
        resolved: List[IRPModelElement] = []
        for name in cast(List[str], spec.get("elements", [])):
            resolved_element = self.resolve_classifier(name)
            if resolved_element is None:
                self._warn("Cannot resolve diagram element '%s' for diagram '%s'; skipped", name, typed_diagram.name)
                continue
            resolved.append(resolved_element)
        graphics = cast(List[Dict[str, object]], spec.get(ExchangeSchema.GRAPHICS_KEY, []))
        graphic_names = {str(graphic.get("model_element")).split("::")[-1] for graphic in graphics if graphic.get("model_element")}
        has_geometry = any(isinstance(g, dict) and g.get(ExchangeSchema.GEOMETRY_KEY) is not None for g in graphics)
        if merging:
            missing = [resolved_element for resolved_element in resolved if resolved_element.name not in existing_nodes and resolved_element.name not in graphic_names]
            if missing:
                self._populate(typed_diagram, missing)
        elif resolved and not has_geometry:
            self._populate(typed_diagram, resolved)
        for graphic in graphics:
            if graphic.get("type") == "IRPGraphEdge":
                # Edges are relations between restored nodes; Rhapsody rejects
                # adding their model element as a standalone graph node.
                continue
            graphic_name = graphic.get("model_element")
            if not graphic_name:
                continue
            name = str(graphic_name)
            model_element = self.resolve_classifier(name)
            if model_element is None:
                self._warn("Cannot resolve graphic model element '%s' for diagram '%s'; skipped", name, typed_diagram.name)
                continue
            if merging and model_element.name in existing_nodes:
                continue  # live geometry wins (spec §5)
            x, y, width, height = self._geometry_tuple(graphic, name, typed_diagram.name)
            self._try_call(
                f"restore graphic for '{name}'",
                partial(typed_diagram.add_new_node_for_element, model_element, x, y, width, height),
            )

    def _populate(self, typed_diagram: IRPDiagram, elements: List[IRPModelElement]) -> None:
        """Add ``elements`` to a diagram via populate_diagram (guarded)."""
        if not elements:
            return
        try:
            element_collection = self.app.create_new_collection()
            relations = self.app.create_new_collection()
            for resolved_element in elements:
                element_collection.add_item(resolved_element)
            self._try_call(
                f"populate diagram '{typed_diagram.name}'",
                partial(typed_diagram.populate_diagram, element_collection, relations, "among"),
            )
        except Exception as exc:
            self._warn("Cannot populate diagram '%s' (%s); skipped", typed_diagram.name, exc)
```

- [ ] **Step 4: Run the exchange suite**

Run: `.venv/bin/pytest tests/unit/exchange/ -q`
Expected: PASS — existing diagram tests (delete/recreate) run in apply mode.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "feat(exchange): merge mode keeps live diagrams and adds only missing nodes"
```

---

### Task 8: Import progress logging

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py` (per-top-level lines), `src/rhapsody_cli/actions/transfer/importer.py` (start/completion lines)
- Test: `tests/unit/exchange/test_importer.py`, `tests/unit/actions/test_transfer.py`

- [ ] **Step 1: Write the failing tests**

```python
class TestImportProgress:
    """Progress counters: per-top-level INFO lines with cumulative element counts."""

    def test_top_level_progress_lines(self, caplog: pytest.LogCaptureFixture) -> None:
        importer = _make_importer(MagicMock())
        importer.import_mode = "apply"
        packages: Dict[str, object] = {}

        def fake_create_package(parent: object, name: str) -> object:
            importer._record(True)  # creation paths record exactly once
            return packages.setdefault(name, MagicMock(name=name))

        importer.find_or_create_package = fake_create_package  # type: ignore[assignment]
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._progress_total = 2
        importer._progress_top_total = 2
        importer._progress_top_done = 0
        with caplog.at_level("INFO", logger="rhapsody_cli.exchange.core"):
            importer._create_tree(MagicMock(), {"name": "A", "type": "Package"}, [], [], top_level=True)
        assert "Processing 1/2 top-level (1/2 elements): Package A" in caplog.text
```

And in `tests/unit/actions/test_transfer.py` `TestMultiFileImport`:

```python
    def test_start_and_completion_lines(self, tmp_path: Any, caplog: pytest.LogCaptureFixture) -> None:
        action = ImportAction()
        self._write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class}\n")
        with caplog.at_level("INFO", logger="ImportAction"):
            with patch.object(action, "_connect_app", return_value=MagicMock()):
                with patch.object(action, "_get_active_root", return_value=MagicMock()):
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                        mock_importer_cls.return_value.import_template.return_value = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                        with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                            action.execute(self._args(tmp_path, ["a.yaml"]))
        assert "Importing 1 elements into '(project root)' (mode: merge)" in caplog.text
        assert "created 1, found 0, filled 0, skipped 0" in caplog.text
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_importer.py::TestImportProgress tests/unit/actions/test_transfer.py::TestMultiFileImport::test_start_and_completion_lines -q`
Expected: FAIL — no progress counters/lines yet.

- [ ] **Step 3: Implement**

`src/rhapsody_cli/exchange/importer.py`:

1. `import_template` sets the counters before the loop:

```python
        top_specs = cast(List[Dict[str, object]], data.get(ExchangeSchema.RHAPSODY_MODEL_KEY, []))
        self._progress_total = sum(ExchangeDocumentValidator.count_elements(spec) for spec in top_specs)
        self._progress_top_total = len(top_specs)
        self._progress_top_done = 0
        for spec in top_specs:
            self._create_tree(root_element, spec, triples, diagrams, top_level=True)
```

(replacing the existing `for spec in cast(List[Dict[str, object]], data.get(...)):` loop; add the three class attributes ` _progress_total: int = 0`, `_progress_top_total: int = 0`, `_progress_top_done: int = 0` near `exchange_stats`).

2. `_create_tree` gains `top_level: bool = False` and emits the line after a successful create:

```python
    def _create_tree(self, parent: IRPModelElement, spec: Dict[str, object], triples: "List[_Triple]", diagrams: "Optional[List[_DiagramTask]]" = None, top_level: bool = False) -> None:
```

```python
        created = not (self.exchange_stats is not None and self.exchange_stats["found"] > found_before and self.exchange_stats["created"] == created_before)
        triples.append((parent, spec, element, created))
        if top_level:
            self._progress_top_done += 1
            done_elements = 0
            if self.exchange_stats is not None:
                done_elements = self.exchange_stats["created"] + self.exchange_stats["found"]
            self.logger.info(
                "Processing %d/%d top-level (%d/%d elements): %s %s",
                self._progress_top_done,
                self._progress_top_total,
                done_elements,
                self._progress_total,
                spec.get(ExchangeSchema.TYPE_KEY),
                spec.get(ExchangeSchema.NAME_KEY),
            )
        for child_spec in cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, [])):
            self._create_tree(element, child_spec, triples, diagrams)
```

(The recursive call stays `top_level=False` by default.)

`src/rhapsody_cli/actions/transfer/importer.py`:

3. After `elements_by_type = ExchangeDocumentValidator.validate_document(data)`:

```python
            self.logger.info(
                "Importing %d elements into '%s' (mode: %s)",
                sum(elements_by_type.values()),
                target_path,
                args.mode,
            )
```

4. After the payload print, before the strict check:

```python
            self.logger.info(
                "Imported %s: created %d, found %d, filled %d, skipped %d",
                files_label,
                stats["created"],
                stats["found"],
                stats["filled"],
                stats["skipped"],
            )
```

- [ ] **Step 4: Verify**

Run: `.venv/bin/pytest tests/unit/exchange/ tests/unit/actions/ -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py src/rhapsody_cli/actions/transfer/importer.py tests/unit/exchange/test_importer.py tests/unit/actions/test_transfer.py
git commit -m "feat(import): progress lines — start, per-top-level, completion"
```

---

### Task 9: Export progress logging

**Files:**
- Modify: `src/rhapsody_cli/exchange/exporter.py` (per-child lines), `src/rhapsody_cli/actions/transfer/export.py` (completion line)
- Test: `tests/unit/exchange/test_exporter.py`, `tests/unit/actions/test_transfer_export.py`

- [ ] **Step 1: Write the failing tests**

In `tests/unit/exchange/test_exporter.py`:

```python
class TestExportProgress:
    """Export logs one progress line per top-level child."""

    def test_progress_lines_per_child(self, caplog: pytest.LogCaptureFixture) -> None:
        exporter = _make_exporter()
        child = MagicMock()
        child.name = "Sensors"
        child.meta_class = "Class"
        with patch.object(exporter, "_collect_children", return_value=[child]):
            with patch.object(exporter, "_get_project_name", return_value="P"):
                with patch.object(exporter, "_export_element", return_value={"name": "Sensors", "type": "Class"}):
                    with caplog.at_level("INFO", logger="rhapsody_cli.exchange.core"):
                        exporter.export(child)
        assert "Exporting package '" in caplog.text
        assert "Exporting 1/1: Class Sensors" in caplog.text
```

In `tests/unit/actions/test_transfer_export.py`:

```python
class TestExportCompletionLine:
    """The export action logs a completion summary."""

    def test_completion_line(self, caplog: pytest.LogCaptureFixture) -> None:
        action = ExportAction()
        args = MagicMock()
        args.path = "Sensors"
        args.force = False
        args.format = "table"
        args.file = "sensors.yaml"
        args.file_format = None
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_resolve_and_validate_package", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                    mock_exporter.return_value.export.return_value = {"version": 3, "project": "P", "rhapsody-model": []}
                    mock_exporter.return_value.exchange_stats = {"elements": 7, "skipped": []}
                    with caplog.at_level("INFO", logger="ExportAction"):
                        action.execute(args)
        assert "Exported 7 elements to sensors.yaml (0 skipped)" in caplog.text
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/exchange/test_exporter.py::TestExportProgress tests/unit/actions/test_transfer_export.py::TestExportCompletionLine -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

`src/rhapsody_cli/exchange/exporter.py` — `export()` loop:

```python
        children = self._collect_children(wrapped)
        self.logger.info("Exporting package '%s'", self._root_path or "(unnamed)")
        model_list: List[Dict[str, object]] = []
        total = len(children)
        for index, child in enumerate(children, start=1):
            spec = self._export_element(child)
            if spec is not None:
                self.exchange_stats["elements"] += 1
                model_list.append(spec)
            child_wrapper = self._wrap_if_needed(child)
            child_meta = self._safe_read(lambda: child_wrapper.meta_class)
            self.logger.info(
                "Exporting %d/%d: %s %s",
                index,
                total,
                child_meta or "?",
                self._safe_name(child_wrapper) or "?",
            )
```

> B023 note: `child_wrapper` is read *after* `_export_element` returns, inside the same iteration, and the lambda runs immediately via `_safe_read` — ruff accepts this pattern (loop-local immediate use), as in `_export_graphics`. If ruff flags B023, bind it: `meta_value = child_meta` and log `meta_value or "?"`.

`src/rhapsody_cli/actions/transfer/export.py` — after the payload print:

```python
            stats = exporter.exchange_stats
            ...
            self.logger.info(
                "Exported %d elements to %s (%d skipped)",
                stats["elements"],
                "stdout" if to_stdout else args.file,
                len(stats["skipped"]),
            )
```

(the `stats is None` guard above stays; move the log line after it).

- [ ] **Step 4: Verify**

Run: `.venv/bin/pytest tests/unit/exchange/ tests/unit/actions/ -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/exporter.py src/rhapsody_cli/actions/transfer/export.py tests/unit/exchange/test_exporter.py tests/unit/actions/test_transfer_export.py
git commit -m "feat(export): progress lines per top-level child and a completion summary"
```

---

### Task 10: Readable grouped result (default text formats; json/csv unchanged)

**Files:**
- Modify: `src/rhapsody_cli/actions/transfer/importer.py`, `src/rhapsody_cli/actions/transfer/export.py`
- Test: `tests/unit/actions/test_transfer.py`, `tests/unit/actions/test_transfer_export.py`

- [ ] **Step 1: Write the failing tests**

In `tests/unit/actions/test_transfer.py`:

```python
class TestReadableResult:
    """Default text output renders grouped sections; json stays a payload."""

    def test_grouped_import_result(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        action = ImportAction()
        self._write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class}\n")
        args = self._args(tmp_path, ["a.yaml"])
        args.format = "table"
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.return_value = {
                        "created": 1,
                        "found": 2,
                        "skipped": 0,
                        "warnings": ["Cannot apply stereotype 'Nope'"],
                        "unresolved": [{"name": "Missing"}],
                        "filled": 1,
                    }
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(args)
        out = capsys.readouterr().out
        assert "created" in out and "1" in out
        assert "kept" in out
        assert "Warnings:" in out and "Cannot apply stereotype 'Nope'" in out
        assert "Unresolved references:" in out and "Missing" in out

    def test_json_result_stays_structured(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        import json as _json

        action = ImportAction()
        self._write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model: []\n")
        args = self._args(tmp_path, ["a.yaml"])
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(args)
        payload = _json.loads(capsys.readouterr().out)
        assert payload["mode"] == "merge"
```

In `tests/unit/actions/test_transfer_export.py`:

```python
class TestReadableExportResult:
    """Default table output shows the element/skipped counts."""

    def test_grouped_export_result(self, capsys: pytest.CaptureFixture) -> None:
        action = ExportAction()
        args = MagicMock()
        args.path = "Sensors"
        args.force = False
        args.format = "table"
        args.file = "sensors.yaml"
        args.file_format = None
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_resolve_and_validate_package", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                    mock_exporter.return_value.export.return_value = {"version": 3, "project": "P", "rhapsody-model": []}
                    mock_exporter.return_value.exchange_stats = {"elements": 7, "skipped": [{"name": "Broken", "meta_class": "Comment", "error": "boom"}]}
                    action.execute(args)
        out = capsys.readouterr().out
        assert "elements" in out and "7" in out
        assert "skipped" in out and "Broken" in out
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/unit/actions/test_transfer.py::TestReadableResult tests/unit/actions/test_transfer_export.py::TestReadableExportResult -q`
Expected: FAIL — today's plain dump / Field-Value table lacks the grouped sections.

- [ ] **Step 3: Implement the grouped renderers**

`src/rhapsody_cli/actions/transfer/importer.py` — replace the result payload print with:

```python
            payload = {
                **source_payload,
                "target_path": target_path,
                "created": stats["created"],
                "found": stats["found"],
                "filled": stats["filled"],
                "skipped": stats["skipped"],
                "warnings": stats["warnings"],
                "unresolved": stats.get("unresolved", []),
                "saved": saved,
            }
            self._print_import_result(payload, stats)
```

and add the method:

```python
    def _print_import_result(self, payload: Dict[str, object], stats: Dict[str, object]) -> None:
        """Readable grouped result for text formats; json/csv keep the payload.

        Counts table first (``kept = found - filled``, rendered only), then the
        Warnings and Unresolved blocks — each only when non-empty.
        """
        if self.output_format in ("json", "csv"):
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            return
        counts: Dict[str, int] = {
            "created": int(stats["created"]),
            "found": int(stats["found"]),
            "filled": int(stats["filled"]),
            "kept": int(stats["found"]) - int(stats["filled"]),
            "skipped": int(stats["skipped"]),
        }
        self._print_formatted_output(counts, ["Count", "Value"], [[key, str(value)] for key, value in counts.items()])
        warnings = cast(List[str], stats["warnings"])
        if warnings:
            print("Warnings:")
            for warning in warnings:
                print(f"  - {warning}")
        unresolved = cast(List[Dict[str, object]], stats.get("unresolved", []))
        if unresolved:
            print("Unresolved references:")
            for item in unresolved:
                print(f"  - {item.get('name')}")
```

Delete the old `self._print_formatted_output(payload, ["Field", "Value"], ...)` line (json/csv path moved into `_print_import_result`).

`src/rhapsody_cli/actions/transfer/export.py` — keep the existing `payload` construction (with `file`/`scope_path`/`elements`/`skipped`), then replace the result print with:

```python
            self._print_export_result(payload, stats)
```

and add the method:

```python
    def _print_export_result(self, payload: Dict[str, object], stats: Dict[str, object]) -> None:
        """Readable grouped export result for text formats; json/csv keep the payload."""
        if self.output_format in ("json", "csv"):
            self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
            return
        skipped = cast(List[Dict[str, object]], stats["skipped"])
        counts = {"elements": int(stats["elements"]), "skipped": len(skipped)}
        self._print_formatted_output(counts, ["Count", "Value"], [[key, str(value)] for key, value in counts.items()])
        if skipped:
            print("Skipped elements:")
            for entry in skipped:
                print(f"  - {entry.get('meta_class')} '{entry.get('name')}': {entry.get('error')}")
```

(The old `self._print_formatted_output(payload, ["Field", "Value"], ...)` line is deleted — json/csv rendering moved into `_print_export_result`.)

- [ ] **Step 4: Verify**

Run: `.venv/bin/pytest tests/unit/actions/ -q`
Expected: PASS — update `test_import_output_is_plain_text_by_default` if its `"created: 1"` assertions now match the grouped counts (`created` appears as a table/plain line; adapt the assertions to the new rendering, keeping their intent: no table borders, values visible).

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/actions/transfer/importer.py src/rhapsody_cli/actions/transfer/export.py tests/unit/actions/test_transfer.py tests/unit/actions/test_transfer_export.py
git commit -m "feat(cli): readable grouped results for import and export text output"
```

---

### Task 11: Release notes, dry-run payload check, full gate

**Files:**
- Modify: `README.md`
- Test: full gate only

- [ ] **Step 1: Update the README release notes**

In `README.md`, add above `### v0.3.1` (or the current newest section):

```markdown
### Unreleased

- **Breaking**: `import` now defaults to `--mode merge` — live values win and the YAML only fills empty fields; matching diagrams are merged additively instead of deleted and recreated. Scripts that rely on overwrite/replace behavior must pass `--mode apply`.
- **Added**: `import --file` accepts several documents at once (`--file a.yaml --file b.json`); they are validated per file, unioned (same elements merged, conflicting field values reported and the command aborted before anything is created), and imported in one pass.
- **Added**: progress logging on import and export (start, per-top-level, completion) via the logger (stderr + logfile; stdout stays pipe-safe).
- **Added**: readable grouped results — a counts table (`created/found/filled/kept/skipped`) plus Warnings/Unresolved (import) and Skipped (export) sections; `--format json/csv` payloads are unchanged apart from the additive `mode`/`filled`/`files` keys.
```

- [ ] **Step 2: Verify the dry-run payload carries mode**

Run: `.venv/bin/pytest tests/unit/actions/test_transfer.py::TestImportDryRun tests/unit/actions/test_transfer.py::TestMultiFileImport -q`
Expected: PASS (`--dry-run` payload includes `"mode"`; multi-file dry-run unions before printing counts).

If the dry-run payload lost its `file`/`files` key in Task 2, fix it there (the `source_payload` merge covers both payloads).

- [ ] **Step 3: Run the full CI gate**

Run: `scripts/ci-local.sh`
Expected: ruff clean, black clean, full-tree mypy clean, unit tests pass, integration collect-only passes.

If mypy flags `cast(IRPArgument, arg)`-style narrowing or the `_T` TypeVar, follow the existing patterns in `exchange/exporter.py` (`_safe_read`) — do not introduce `Any`.

- [ ] **Step 4: Commit and push**

```bash
git add README.md
git commit -m "docs: release notes for import merge mode, multi-file union, progress and readable results"
git push -u origin feature/import-merge-mode
```

---

## Windows-live verification (same pattern as other COM-behavior points)

Recorded as blockers-with-evidence if a live run disagrees; do not weaken assertions to pass:

1. **`populate_diagram` on an existing diagram with a missing-elements-only collection** adds only the missing nodes without re-laying-out existing ones (Task 7's merge branch relies on this).
2. **Bool `False`-as-unset** for `is_virtual` / `is_navigable` / `is_behavioral` / `is_reversed` on live elements created outside the CLI (Task 4's `_should_fill_bool`).
3. **`add_new_node_for_element` on an existing diagram** for an element that already has a node — rejection/duplicate behavior (Task 7 skips such graphics; confirm the skip is needed rather than harmless).

## Behavior changes shipped by this plan (intentional)

1. **`import` defaults to merge** — live values win, YAML fills gaps, diagrams merge additively. `--mode apply` preserves legacy. Breaking; documented in README.
2. **Union conflicts abort before any COM work** — conflicting field values across input files are a hard validation error with file attribution.
3. **`filled` stat** — counts gate-opened writes on pre-existing elements (merge mode). Approximation: a gate-opened write that the server then rejects still counts; nested argument/literal wiring inside an applier attributes to the owning element's created-flag.
4. **`Type.kind` fills on found types** (merge mode only) — closes the creation-only gap.
5. **Diagrams found in merge mode count as `found`** (not recreated as `created`).
6. **Table-view scope unions** live and YAML scope entries in merge mode.
7. **Progress and grouped-result log/print additions** — stderr/logfile only; stdout contracts preserved (`--file -`, `--format json/csv`).
8. **Spec §6 deviation:** `--dry-run` does not project the `created`/`filled` split — it is not determinable without touching live COM; dry-run reports validated counts plus `mode`.

## Explicitly out of scope (unchanged behavior)

- `--prune` / deletion of live-only elements.
- Interactive conflict resolution (union conflicts abort).
- Schema v3 changes; the document format is frozen.
- `_process_element` semantics (kept as the single-spec convenience path; gains `created=True` default).
- The pending exchange-review-followups plan tasks (dispatch tables, `_create_tree` required-diagrams param) — this plan works against current code; reconcile before landing both.
