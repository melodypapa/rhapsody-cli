# Action Parent-Class Dedup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. (Per Ray's standing instruction, execution is inline in-session — no sub-agent fan-out.)

**Goal:** Consolidate the four project-wide parent-class candidates found by the 2026-12-16 audit — `_resolve_classifier` ×3, the classifier typed-path validators, `_report` ×5, and the draw-pair skeleton — onto the shared parents (`ElementManagementAction`, `AbstractAction`, new `PlanDrawAction`), deleting every duplicated copy.

**Architecture:** Three behavior-preserving lifts (validators onto `ElementManagementAction`, report formatting onto `AbstractAction`, classifier resolution onto `ElementManagementAction`) followed by one template-method extraction (new `PlanDrawAction` in `actions/abstract_action.py` owning the draw-command argument surface and flow, with per-subclass hooks). Every task keeps observable behavior byte-identical; the existing suites are the net (the #291 precedent: no new tests for behavior-preserving refactors).

**Tech Stack:** Python 3.8+ stdlib argparse, pywin32 wrappers (runtime only), pytest + MagicMock action-test pattern.

**Audit evidence (2026-12-16):** `_resolve_classifier` ×3 byte-identical (`attribute/base.py:18`, `operation/base.py:18`, `port/base.py:18`); `_report` ×5 byte-identical one-liners + 1 deliberate variant (`session/connect.py`); element-management CRUD suites only 47–64% normalized-similar across domains (generic CRUD parent rejected — hooks would outweigh duplication); draw pair shares `init_arguments` (5/7 lines), execute skeleton, `_preflight` error-aggregation contract, and `_report`.

**Merge-order note:** PR #305 (`refactor/draw-plan-static-validators`, touches `exchange/draw_plan.py`) and PR #304 (`feature/draw-coverage-lift`, touches the three draw test files) are open. Tasks 1–3 conflict with nothing; **Task 4 edits the same two draw test files as #304** — land #304 and #305 first, then rebase this branch before executing Task 4 (re-run Task 4's test steps after the rebase).

**Branch:** `refactor/shared-action-bases`, cut from `origin/main` **after** #304 and #305 merge.

---

## File structure

| File | Change |
|---|---|
| Modify `src/rhapsody_cli/actions/abstract_action.py` | Task 1: `resolve_classifier`; Task 2: `resolve_and_validate_meta_classes` (generalized) + delegate; Task 3: `_report`; Task 4: `PlanDrawAction` |
| Modify `src/rhapsody_cli/actions/attribute/base.py` | Task 1: delete `_resolve_classifier` copy |
| Modify `src/rhapsody_cli/actions/operation/base.py` | Task 1: delete `_resolve_classifier` copy |
| Modify `src/rhapsody_cli/actions/port/base.py` | Task 1: delete `_resolve_classifier` copy |
| Modify `src/rhapsody_cli/actions/package/base.py` | Task 2: `_resolve_and_validate_package` delegates to the generalized parent method |
| Modify `src/rhapsody_cli/actions/classifier/base.py` | Task 2: both validators delegate |
| Modify `src/rhapsody_cli/actions/sequence_diagram/draw.py` | Task 3: delete `_report`; Task 4: slim to `PlanDrawAction` subclass |
| Modify `src/rhapsody_cli/actions/block_diagram/draw.py` | Task 3: delete `_report`; Task 4: slim to `PlanDrawAction` subclass |
| Modify `src/rhapsody_cli/actions/diagram/export.py` | Task 3: delete `_report` copy |
| Modify `src/rhapsody_cli/actions/report/generate.py` | Task 3: delete `_report` copy |
| Modify `src/rhapsody_cli/actions/codegen/base.py` | Task 3: delete `_report` copy (inherits from `AbstractAction`) |
| Modify `tests/unit/actions/test_sequence_diagram_draw.py` | Task 4: patch target moves to the base module |
| Modify `tests/unit/actions/test_block_diagram_draw.py` | Task 4: patch target moves to the base module |
| Test `tests/unit/test_command_structure_rules.py` | unchanged — its `"_report" not in action.__dict__` guard still passes (the method moves to the parent) |

---

### Task 1: `ElementManagementAction._resolve_classifier` — one parent method, three copies deleted

The three byte-identical bodies are:

```python
    def _resolve_classifier(self, path: str) -> IRPModelElement:
        """Resolve a parent classifier path.

        Args:
            path: Classifier path to resolve.

        Returns:
            Classifier COM object.

        Raises:
            CliExecutionError: If path not found.
        """
        root = self._get_active_root()
        return self._resolve_container_or_element(root, path, resolve_element=True, operation=f"resolve classifier path '{path}'")
```

(Identical in `attribute/base.py:18-32`, `operation/base.py:18-32`, `port/base.py:18-32`.) The private name is kept on the parent so all existing call sites (`self._resolve_classifier(...)` inside the subclasses and their tests' `patch.object` usage) resolve unchanged.

**Files:**
- Modify: `src/rhapsody_cli/actions/abstract_action.py` (add the method directly after `resolve_and_validate_meta_class`, which currently ends at line 311)
- Modify: `src/rhapsody_cli/actions/attribute/base.py` (delete lines 18-32)
- Modify: `src/rhapsody_cli/actions/operation/base.py` (delete lines 18-32)
- Modify: `src/rhapsody_cli/actions/port/base.py` (delete lines 18-32)

- [ ] **Step 1: Add the method to the parent**

In `src/rhapsody_cli/actions/abstract_action.py`, immediately after `resolve_and_validate_meta_class`'s `return container` (line 311), add:

```python
    def _resolve_classifier(self, path: str) -> IRPModelElement:
        """Resolve a parent classifier path.

        Shared by the element-management domains (attribute, operation,
        port), whose parent classifiers are classifiers.

        Args:
            path: Classifier path to resolve.

        Returns:
            Classifier COM object.

        Raises:
            CliExecutionError: If path not found.
        """
        root = self._get_active_root()
        return self._resolve_container_or_element(root, path, resolve_element=True, operation=f"resolve classifier path '{path}'")
```

- [ ] **Step 2: Delete the three copies**

Remove the identical method (lines 18-32, including its docstring) from each of:

- `src/rhapsody_cli/actions/attribute/base.py`
- `src/rhapsody_cli/actions/operation/base.py`
- `src/rhapsody_cli/actions/port/base.py`

After deletion, run a quick sanity grep — the name must appear nowhere in those three files:

Run: `grep -rn "_resolve_classifier" src/rhapsody_cli/actions/attribute/base.py src/rhapsody_cli/actions/operation/base.py src/rhapsody_cli/actions/port/base.py`
Expected: no output.

- [ ] **Step 3: Run the affected suites — existing tests are the net**

Run: `.venv/bin/python -m pytest tests/unit/actions/test_attribute_action.py tests/unit/actions/test_class_action.py tests/unit/actions/test_operation_action.py tests/unit/actions/test_port_action.py tests/unit/actions/test_package_action.py -q`
Expected: all PASS (the method now resolves through the parent; `patch.object(action, "_resolve_classifier", ...)` in tests still shadows it).

If a test name above doesn't exist under exactly that filename, locate the per-domain suites with `ls tests/unit/actions/` and run every `test_*_action.py` — the attribute/operation/port suites are the net for this task.

- [ ] **Step 4: Commit**

```bash
git add src/rhapsody_cli/actions/abstract_action.py src/rhapsody_cli/actions/attribute/base.py src/rhapsody_cli/actions/operation/base.py src/rhapsody_cli/actions/port/base.py
git commit -m "refactor(actions): lift _resolve_classifier onto ElementManagementAction"
```

---

### Task 2: Generalize the parent typed-path validator; classifier/package validators delegate

Current parent method (`abstract_action.py:287-311`) hardcodes single-metaclass equality and `resolve_element=False`. Two validator copies duplicate its shape with different checks:

- `classifier/base.py:35-56` `_resolve_and_validate_package`: membership in `self._PACKAGE_META_CLASSES` (`{"Package", "Project"}`), `resolve_element=False`, message label `"Package or Project"`.
- `classifier/base.py:59-78` `_resolve_and_validate_class`: equality on `"Class"`, `resolve_element=True`, message label `"Class"`.

Test-locked error messages (must survive byte-identically):
- `tests/unit/actions/test_package_action.py:57,605`: `"does not resolve to a Package"`
- `tests/unit/actions/test_class_action.py:63`: `"does not resolve to a Package or Project"`

**Files:**
- Modify: `src/rhapsody_cli/actions/abstract_action.py:287-311`
- Modify: `src/rhapsody_cli/actions/classifier/base.py:35-78`
- Modify: `src/rhapsody_cli/actions/package/base.py:14-30` (the delegating body added in #300)

- [ ] **Step 1: Add the generalized method and delegate the single-meta one**

Replace `resolve_and_validate_meta_class` (lines 287-311) with both methods:

```python
    def resolve_and_validate_meta_class(self, root: IRPModelElement, path: str, meta_class: str, *, operation: str) -> IRPModelElement:
        """Resolve ``path`` and require the target to carry ``meta_class``.

        Command-neutral container validation: any command that addresses a
        typed path uses this instead of reaching into another command's
        package (one command, one package rule).

        Args:
            root: The project root element.
            path: Container path using ``/`` separators.
            meta_class: The required metaclass of the resolved element.
            operation: Human-readable operation label for error context.

        Returns:
            The resolved element when its metaclass matches.

        Raises:
            CliExecutionError: If the path cannot be resolved or resolves to
                a different metaclass.
        """
        return self.resolve_and_validate_meta_classes(root, path, {meta_class}, label=meta_class, operation=operation, resolve_element=False)

    def resolve_and_validate_meta_classes(self, root: IRPModelElement, path: str, meta_classes: set[str], *, label: str, operation: str, resolve_element: bool = False) -> IRPModelElement:
        """Resolve ``path`` and require the target's metaclass to be in ``meta_classes``.

        Generalized form of :meth:`resolve_and_validate_meta_class` for
        paths that accept several metaclasses (e.g. Package or Project at
        the model root).

        Args:
            root: The project root element.
            path: Container path using ``/`` separators.
            meta_classes: The acceptable metaclasses of the resolved element.
            label: Human-readable metaclass wording for the error message.
            operation: Human-readable operation label for error context.
            resolve_element: ``True`` to require a strict element path
                (empty path is an error); ``False`` to let an empty path
                resolve to ``root``.

        Returns:
            The resolved element when its metaclass is allowed.

        Raises:
            CliExecutionError: If the path cannot be resolved or resolves to
                a disallowed metaclass.
        """
        container = self._resolve_container_or_element(root, path, resolve_element=resolve_element, operation=operation)
        found = container.meta_class
        if found not in meta_classes:
            raise CliExecutionError(f"Path '{path}' does not resolve to a {label} (found {found})")
        return container
```

Note: `set[str]` in the annotation is safe — the file carries `from __future__ import annotations`, and `set[str]` also never appears inside a runtime `cast(...)` here.

- [ ] **Step 2: Delegate `classifier/base.py`'s two validators**

Replace the body of `_resolve_and_validate_package` (lines 35-56) with:

```python
    def _resolve_and_validate_package(self, path: str) -> IRPModelElement:
        """Resolve path and validate it's a Package or Project element.

        Used by create and list. IRPProject inherits addClass/getClasses from
        IRPPackage, so the project root is a valid parent.

        Args:
            path: Package path to resolve.

        Returns:
            Package or Project COM object.

        Raises:
            CliExecutionError: If path not found or not a Package/Project.
        """
        root = self._get_active_root()
        return self.resolve_and_validate_meta_classes(root, path, self._PACKAGE_META_CLASSES, label="Package or Project", operation=f"resolve package path '{path}'")
```

Replace the body of `_resolve_and_validate_class` (lines 59-78) with:

```python
    def _resolve_and_validate_class(self, path: str) -> IRPModelElement:
        """Resolve path and validate it's a Class element.

        Used by delete, view, and link.

        Args:
            path: Class path to resolve.

        Returns:
            Class COM object.

        Raises:
            CliExecutionError: If path not found or not a Class.
        """
        root = self._get_active_root()
        return self.resolve_and_validate_meta_classes(root, path, {"Class"}, label="Class", operation=f"resolve class path '{path}'", resolve_element=True)
```

Keep each validator's name and signature — the ~20 `patch.object(action, "_resolve_and_validate_package", ...)` sites in `test_class_action.py` keep working.

- [ ] **Step 3: Delegate `package/base.py`'s validator**

Replace the body of `_resolve_and_validate_package` (currently the `resolve_and_validate_meta_class` delegation added in #300) with the generalized form so both delegations are uniform:

```python
        root = self._get_active_root()
        return self.resolve_and_validate_meta_classes(root, path, {"Package"}, label="Package", operation=f"resolve package path '{path}'")
```

- [ ] **Step 4: Run the affected suites — error-message assertions are the net**

Run: `.venv/bin/python -m pytest tests/unit/actions/test_package_action.py tests/unit/actions/test_class_action.py tests/unit/actions/test_attribute_action.py tests/unit/actions/test_operation_action.py tests/unit/actions/test_port_action.py -q`
Expected: all PASS — in particular the three message assertions listed above (`"does not resolve to a Package"`, `"does not resolve to a Package or Project"`) stay green because the `label` parameter reproduces them byte-identically.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/actions/abstract_action.py src/rhapsody_cli/actions/classifier/base.py src/rhapsody_cli/actions/package/base.py
git commit -m "refactor(actions): generalize typed-path validation onto ElementManagementAction"
```

---

### Task 3: `AbstractAction._report` — one parent method, five copies deleted

Five byte-identical copies of:

```python
    def _report(self, payload: dict[str, object]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
```

in `sequence_diagram/draw.py`, `block_diagram/draw.py`, `diagram/export.py`, `report/generate.py`, `codegen/base.py`. (`session/connect.py` has a deliberately different `_report(message, payload)` legacy-log variant — **leave it**; its definition shadows the parent.)

Note the codegen copies use the exact same body but the file's local typing style differs (`Dict[str, Any]` in `codegen/base.py`, `dict[str, object]` in the draw files) — the parent's single definition uses `dict[str, object]` (the file carries `from __future__ import annotations`; call sites passing `Dict[str, Any]` remain compatible).

**Files:**
- Modify: `src/rhapsody_cli/actions/abstract_action.py` (add the method to `AbstractAction`, directly before `class RhapsodyContextAction` at line 111)
- Modify: the five files above (delete the copies)

- [ ] **Step 1: Add the concrete method to `AbstractAction`**

Insert immediately before `class RhapsodyContextAction(AbstractAction):` (line 111):

```python
    def _report(self, payload: dict[str, object]) -> None:
        """Print a flat payload as the shared Field/Value table (or JSON/csv).

        Shared by every action that reports a flat result dictionary;
        subclasses with a different output contract (session/connect)
        shadow it.
        """
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
```

- [ ] **Step 2: Delete the five copies**

Remove the identical method (definition + one body line) from:

- `src/rhapsody_cli/actions/sequence_diagram/draw.py` (last method of the class)
- `src/rhapsody_cli/actions/block_diagram/draw.py` (last method of the class)
- `src/rhapsody_cli/actions/diagram/export.py`
- `src/rhapsody_cli/actions/report/generate.py`
- `src/rhapsody_cli/actions/codegen/base.py`

If deleting leaves an unused `typing` import in any of the five (ruff F401 names it), drop that import in the same step.

- [ ] **Step 3: Run the suites — output assertions are the net**

Run: `.venv/bin/python -m pytest tests/unit/actions/ tests/unit/test_command_structure_rules.py -q`
Expected: all PASS. Every existing test asserts payload output through `capsys`, not the method name; `tests/unit/test_command_structure_rules.py::test_codegen_actions_inherit_their_base` still passes because `"_report"` is on `AbstractAction`, not in the subclasses' `__dict__`.

- [ ] **Step 4: Commit**

```bash
git add src/rhapsody_cli/actions/abstract_action.py src/rhapsody_cli/actions/sequence_diagram/draw.py src/rhapsody_cli/actions/block_diagram/draw.py src/rhapsody_cli/actions/diagram/export.py src/rhapsody_cli/actions/report/generate.py src/rhapsody_cli/actions/codegen/base.py
git commit -m "refactor(actions): lift the shared Field/Value _report onto AbstractAction"
```

---

### Task 4: `PlanDrawAction` template-method base; both draw actions slim down

Extracts the shared draw-command skeleton into a new intermediate base in `actions/abstract_action.py` (the rule-1-sanctioned home for command-neutral COM-touching bases). Each draw action keeps: `__init__`, class-level contract constants, the validator hook, the dry-run count hook, `_draw`, and its domain helpers. Base owns: `init_arguments`, the print-schema/dry-run/confirm order, offline validation + aggregated error, package resolution, and the `_draw` dispatch.

**Test churn (deliberate):** the draw tests patch the class `DrawPlanDocument` **in the action module's namespace** — after the lift, the name lives in `abstract_action`, so both `patch("rhapsody_cli.actions.<...>.draw.DrawPlanDocument", ...)` targets become `patch("rhapsody_cli.actions.abstract_action.DrawPlanDocument", ...)`. Six occurrences in `test_sequence_diagram_draw.py` (`_patched`, `test_invalid_plan_fails_before_com`, `test_dry_run_reports_plan_without_com`) and five in `test_block_diagram_draw.py` (`_patched`, `test_invalid_plan_fails_before_com`, `test_dry_run_reports_plan_without_com`).

**Files:**
- Modify: `src/rhapsody_cli/actions/abstract_action.py`
- Modify: `src/rhapsody_cli/actions/sequence_diagram/draw.py`
- Modify: `src/rhapsody_cli/actions/block_diagram/draw.py`
- Modify: `tests/unit/actions/test_sequence_diagram_draw.py`
- Modify: `tests/unit/actions/test_block_diagram_draw.py`

- [ ] **Step 1: Add `PlanDrawAction` to `abstract_action.py`**

Add to the module imports at the top of `abstract_action.py`:

```python
import json
```

add `cast` to the existing `typing` import, and add:

```python
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exchange.draw_plan import DrawPlanDocument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
```

(no import cycles: `actions/support` imports only `rhapsody_cli.exceptions`; `exchange/draw_plan` imports `yaml_utils` + `exceptions`; the `irp_package` wrapper imports are the same pattern as the existing `irp_model_element` import.)

Append the class at the end of the file:

```python
class PlanDrawAction(SessionAwareAction, ElementManagementAction):
    """Shared skeleton for actions that draw a whole diagram from a plan document.

    Owns the ``--plan/--path/--dry-run/--yes/--print-schema`` argument
    surface, the print-schema / offline-validate / dry-run / confirm order,
    and the owning-package resolution. Subclasses supply the plan schema,
    the validator and dry-run-count hooks, and :meth:`_draw`.
    """

    #: The plan JSON schema printed by ``--print-schema``.
    PLAN_SCHEMA: Dict[str, object]
    #: Subcommand grammar used in hints, e.g. ``sequence-diagram``.
    COMMAND_NAME: str
    #: The ``planned`` key of the dry-run payload, e.g. ``draw_sequence``.
    PLANNED: str
    #: Human diagram label for the confirmation prompt, e.g. ``sequence diagram``.
    DRAW_LABEL: str
    #: Example package used in the missing-``--path`` hint, e.g. ``Pkg``.
    PACKAGE_EXAMPLE: str

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the shared 'draw' subcommand arguments."""
        parser = sub_parser.add_parser(self.command_id, help=f"Draw a {self.DRAW_LABEL} from a plan document (JSON/YAML)")
        parser.add_argument("--plan", default=None, help="Path to the plan document (.json or .yaml)")
        parser.add_argument("--path", default=None, help="Path to the owning package")
        parser.add_argument("--dry-run", action="store_true", help="Validate the plan and print what would be drawn, without COM")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")
        parser.add_argument("--print-schema", action="store_true", help="Print the plan JSON schema and exit (no session)")

    def execute(self, args: argparse.Namespace) -> None:
        """Draw the diagram, validate offline under --dry-run, or print the schema."""
        if args.print_schema:
            print(json.dumps(self.PLAN_SCHEMA, indent=2))
            return
        super().execute(args)  # session gate
        self.output_format = args.format
        if not args.path:
            raise CliExecutionError("A package path is required", exit_code=2, category="validation", hint=f"Select the owning package with --path, e.g. --path {self.PACKAGE_EXAMPLE}")
        if not args.plan:
            raise CliExecutionError("A plan document is required", exit_code=2, category="validation", hint="Pass --plan <file> (.json or .yaml), or run with --print-schema to inspect the contract")
        plan = DrawPlanDocument()
        document = plan.load(args.plan)
        errors = self._validate_plan(plan, document)
        if errors:
            raise CliExecutionError("; ".join(errors), exit_code=2, category="validation", hint=f"Fix the plan document; see '{self.COMMAND_NAME} draw --print-schema'")
        if args.dry_run:
            self._report({"planned": self.PLANNED, "plan": args.plan, "path": args.path, **self._plan_counts(document)})
            return
        ActionSupport.confirm_or_dry_run(args, f"draw {self.DRAW_LABEL} from {args.plan} in {args.path}")
        root = self._get_active_root()
        package = cast(IRPPackage, self._resolve_container_or_element(root, args.path, resolve_element=True, operation="resolve package"))
        self._draw(root, package, document)

    def _validate_plan(self, plan: DrawPlanDocument, document: Dict[str, object]) -> List[str]:
        """Hook: run the plan kind's offline structural validation."""
        raise NotImplementedError("Subclasses must implement the _validate_plan hook.")

    def _plan_counts(self, document: Dict[str, object]) -> Dict[str, object]:
        """Hook: the per-kind item counts of the dry-run payload."""
        raise NotImplementedError("Subclasses must implement the _plan_counts hook.")

    def _draw(self, root: IRPModelElement, package: IRPPackage, document: Dict[str, object]) -> None:
        """Hook: pre-flight, draw, and report. Runs only after full validation."""
        raise NotImplementedError("Subclasses must implement the _draw hook.")
```

- [ ] **Step 2: Slim `sequence_diagram/draw.py`**

Rewrite `src/rhapsody_cli/actions/sequence_diagram/draw.py` to:

```python
"""`sequence-diagram draw` — build a whole sequence diagram from one plan document.

Sequence content lives on the diagram's logical collaboration:
``IRPSequenceDiagram`` owns almost nothing, so ``get_logical_collaboration()``
returns the ``IRPCollaboration`` whose ``add_classifier_role`` and
``add_message`` family create lifelines and ordered messages. Plan order is
message order, which makes the sequence numbering deterministic.
"""

from __future__ import annotations

from typing import Dict, List, Optional, cast

from rhapsody_cli.actions.abstract_action import PlanDrawAction
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.draw_plan import SEQUENCE_PLAN_SCHEMA, DrawPlanDocument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram


class SequenceDiagramDrawAction(PlanDrawAction):
    """Action for ``rhapsody-cli sequence-diagram draw``."""

    COMMAND_NAME = "sequence-diagram"
    PLANNED = "draw_sequence"
    DRAW_LABEL = "sequence diagram"
    PACKAGE_EXAMPLE = "Pkg"
    PLAN_SCHEMA = SEQUENCE_PLAN_SCHEMA

    def _validate_plan(self, plan: DrawPlanDocument, document: Dict[str, object]) -> List[str]:
        """Run the sequence plan's offline structural validation."""
        return plan.validate_sequence(document)

    def _plan_counts(self, document: Dict[str, object]) -> Dict[str, object]:
        """Return the lifeline and message counts of the dry-run payload."""
        lifelines = cast(List[Dict[str, object]], document["lifelines"])
        messages = cast(List[Dict[str, object]], document["messages"])
        return {"lifelines": len(lifelines), "messages": len(messages)}

    def _draw(self, root: IRPModelElement, package: IRPPackage, document: Dict[str, object]) -> None:
        """Pre-flight, then create the diagram, lifelines, and ordered messages."""
        lifelines = cast(List[Dict[str, object]], document["lifelines"])
        messages = cast(List[Dict[str, object]], document["messages"])
        resolved = self._preflight(root, package, lifelines, messages)
        diagram, diagram_status = self._find_or_create_diagram(package, str(cast(Dict[str, object], document["diagram"])["name"]))
        collaboration = diagram.get_logical_collaboration()
        roles: dict[str, IRPClassifierRole] = {}
        classifiers: dict[str, IRPClassifier] = {}
        results: list[dict[str, object]] = []
        for index, spec in enumerate(lifelines):
            classifier = self._find_or_create_classifier(root, package, spec, resolved)
            name = str(spec["name"])
            roles[name] = collaboration.add_classifier_role(name, classifier)
            classifiers[name] = classifier
            results.append({"item": f"lifelines[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": classifier.get_full_path_name()})
        for index, message in enumerate(messages, start=1):
            self._add_message(collaboration, roles, classifiers, message, index)
            results.append({"item": f"messages[{index}]:{message.get('kind')}", "status": "created", "path": ""})
        payload: dict[str, object] = {
            "diagram": {"name": diagram.name, "path": diagram.get_full_path_name(), "status": diagram_status},
            "results": results,
            "summary": {"lifelines": len(roles), "messages": len(messages)},
        }
        self._report(payload)
```

then keep — unchanged, below `_draw` — these five existing methods: `_preflight`, `_resolve_classifier`, `_find_or_create_diagram`, `_find_or_create_classifier`, `_resolve_operation`, `_add_message`. Delete from the file: `__init__`, `init_arguments`, the old `execute`, and `_report` (now inherited). Remove the now-unused imports (`argparse`, `json`, `ElementManagementAction`, `SessionAwareAction`, `ActionSupport`).

- [ ] **Step 3: Slim `block_diagram/draw.py`**

Rewrite `src/rhapsody_cli/actions/block_diagram/draw.py` the same way:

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

from typing import Dict, List, Optional, cast

from rhapsody_cli.actions.abstract_action import PlanDrawAction
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.draw_plan import BLOCK_PLAN_SCHEMA, DrawPlanDocument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram import IRPObjectModelDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage

#: relation kind -> (link_type for the end near ``to``, link_type for the end near ``from``).
RELATION_LINK_TYPES: dict[str, tuple[str, str]] = {
    "association": ("Association", "Association"),
    "composition": ("Association", "Composition"),
    "aggregation": ("Association", "Aggregation"),
}


class BlockDiagramDrawAction(PlanDrawAction):
    """Action for ``rhapsody-cli block-diagram draw``."""

    COMMAND_NAME = "block-diagram"
    PLANNED = "draw_block"
    DRAW_LABEL = "block diagram"
    PACKAGE_EXAMPLE = "Blocks"
    PLAN_SCHEMA = BLOCK_PLAN_SCHEMA

    def _validate_plan(self, plan: DrawPlanDocument, document: Dict[str, object]) -> List[str]:
        """Run the block plan's offline structural validation."""
        return plan.validate_block(document)

    def _plan_counts(self, document: Dict[str, object]) -> Dict[str, object]:
        """Return the block and relation counts of the dry-run payload."""
        blocks = cast(List[Dict[str, object]], document["blocks"])
        relations = cast(List[Dict[str, object]], document.get("relations", []))
        return {"blocks": len(blocks), "relations": len(relations)}

    def _draw(self, root: IRPModelElement, package: IRPPackage, document: Dict[str, object]) -> None:
        """Pre-flight, then create the diagram, blocks, relations, and layout."""
        blocks = cast(List[Dict[str, object]], document["blocks"])
        relations = cast(List[Dict[str, object]], document.get("relations", []))
        layout = document.get("layout")
        resolved = self._preflight(root, package, blocks)
        diagram, diagram_status = self._find_or_create_diagram(package, str(cast(Dict[str, object], document["diagram"])["name"]))
        results: list[dict[str, object]] = []
        block_classes: dict[str, IRPClass] = {}
        for index, spec in enumerate(blocks):
            block = self._find_or_create_block(root, package, spec, resolved)
            name = str(spec["name"])
            block_classes[name] = block
            results.append({"item": f"blocks[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": block.get_full_path_name()})
            self._add_block_members(block, spec)
        for index, relation in enumerate(relations, start=1):
            self._add_relation(block_classes, relation, index)
            results.append({"item": f"relations[{index}]:{relation.get('kind')}", "status": "created", "path": ""})
        if layout is not None:
            self._populate(diagram, list(block_classes.values()), cast(Dict[str, object], layout))
        payload: dict[str, object] = {
            "diagram": {"name": diagram.name, "path": diagram.get_full_path_name(), "status": diagram_status},
            "results": results,
            "summary": {"blocks": len(block_classes), "relations": len(relations), "populated": layout is not None},
        }
        self._report(payload)
```

then keep — unchanged, below `_draw` — these existing methods: `_preflight`, `_resolve_block`, `_find_or_create_diagram`, `_find_or_create_block`, `_add_block_members`, `_add_relation`, `_populate`. Delete: `__init__`, `init_arguments`, the old `execute`, `_report`. Remove now-unused imports (`argparse`, `json`, `ElementManagementAction`, `SessionAwareAction`, `ActionSupport`).

- [ ] **Step 4: Update the test patch targets**

In `tests/unit/actions/test_sequence_diagram_draw.py` and `tests/unit/actions/test_block_diagram_draw.py`, replace every occurrence of:

```
rhapsody_cli.actions.sequence_diagram.draw.DrawPlanDocument
rhapsody_cli.actions.block_diagram.draw.DrawPlanDocument
```

with:

```
rhapsody_cli.actions.abstract_action.DrawPlanDocument
```

(The base's `execute` resolves the name from its own module namespace; the instance-level `patch.object(action, "_get_active_root"/"_resolve_container_or_element"/...)` usages are unaffected.)

Run: `.venv/bin/python -m pytest tests/unit/actions/test_sequence_diagram_draw.py tests/unit/actions/test_block_diagram_draw.py -q`
Expected: all PASS (37 tests).

- [ ] **Step 5: Run the full gate**

Run: `scripts/ci-local.sh`
Expected: ruff, black, full-tree mypy, unit tests, integration collect-only — all green. If ruff flags leftover unused imports in the two slimmed files, drop them in the same commit.

- [ ] **Step 6: Confirm coverage stayed above 95% per touched file**

Run: `.venv/bin/python -m pytest tests/unit -q --cov=rhapsody_cli --cov-report=term 2>&1 | grep -E "sequence_diagram/draw|block_diagram/draw|abstract_action|TOTAL"`
Expected: both draw files ≥ 95%, `abstract_action` ≥ 97%, TOTAL ≥ 97.5%. If a slimmed file drops below 95% (inherited-method lines now counted against a smaller denominator), note the number in the PR — do not chase inherited-line coverage.

- [ ] **Step 7: Commit**

```bash
git add src/rhapsody_cli/actions/abstract_action.py src/rhapsody_cli/actions/sequence_diagram/draw.py src/rhapsody_cli/actions/block_diagram/draw.py tests/unit/actions/test_sequence_diagram_draw.py tests/unit/actions/test_block_diagram_draw.py
git commit -m "refactor(actions): PlanDrawAction template-method base for draw commands"
```

---

### Task 5: Full gate, PR, and merge-order notes

- [ ] **Step 1: Full gate** — `scripts/ci-local.sh` → all green.

- [ ] **Step 2: Push and open the PR**

```bash
git push -u origin refactor/shared-action-bases
gh pr create --title "refactor(actions): consolidate duplicated helpers onto the shared action parents" --body "...(audit table from the 2026-12-16 verdict: _resolve_classifier x3 -> ElementManagementAction; typed-path validation generalized; _report x5 -> AbstractAction; PlanDrawAction template-method base for the draw pair; element-management CRUD suites deliberately NOT generalized, 47-64% similarity; behavior-preserving, existing suites are the net; merge after #304/#305)..."
```

- [ ] **Step 3: Confirm CI 6/6 green**, then merge per the normal review flow.

---

## Deliberately NOT in this plan

- **Generic element-management CRUD parent** across `attribute`/`classifier`/`operation`/`port`/`package`: normalized similarity 47–64%; the hook surface would exceed the duplication.
- **`session/connect.py._report`**: different contract (legacy byte-identical log line), shadows the parent intentionally.
- **Exporter/importer/demo no-self instance methods**: standing 2026-12-10 verdict — purity markers, left alone.
- **Protocol/abstract methods** (`CliEntry.register/run`, `AbstractAction.init_arguments/execute`, `get_actions`): instance contracts by design.

## Self-review

- Spec coverage: audit findings 1–4 → Tasks 1–4; the "deliberately left" list is recorded above so a future pass doesn't re-litigate it.
- Type consistency: `resolve_and_validate_meta_classes(root, path, meta_classes, *, label, operation, resolve_element)` is defined in Task 2 and delegated from package/classifier with matching keyword names; `PlanDrawAction` hooks (`_validate_plan`/`_plan_counts`/`_draw`) match the subclass implementations' signatures; `_report` name kept (not renamed to `report_field_value`) so the structure-rules guard test and the 13 existing `self._report(...)` call sites stay untouched.
- No placeholders: every changed file shows its complete new code.
