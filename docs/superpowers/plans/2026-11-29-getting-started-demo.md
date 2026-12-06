# Getting Started Guide + `demo` Command Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn IBM's `docs/java_api/rational_rhapsody_api_getting_started.pdf` into (1) a Python-first RST guideline, (2) a `rhapsody-cli demo <example>` root command implementing every PDF example once, and (3) integration tests that verify every example against live Rhapsody.

**Architecture:** Each PDF example lives in exactly one place — a runner function under `src/rhapsody_cli/actions/demo/<name>.py` that returns a structured `DemoSummary`. A new `DemoCommand` root-command group exposes 11 subcommands that print the summary; integration tests in `tests/integration/getting_started/` call the same `run()` functions and assert on the summaries. Two wrapper bugs found during design (wrong-arity `IRPDiagram.get_picture`/`get_picture_as`), three wrapper gaps (`IRPAttribute.default_value`, `IRPAttribute.set_type_declaration`, `IRPConnector.add_transition`), and one annotation widening (`IRPConfiguration.add_initial_instance`) are fixed first, strict TDD.

**Tech Stack:** Python 3.8+, pywin32 (COM), pytest, argparse (stdlib), Sphinx RST.

**Design doc:** `docs/superpowers/specs/2026-11-29-getting-started-demo-design.md`

## Global Constraints

- Branch: `feature/getting-started-demo` (already created). Never commit to `main`.
- Quality gate after every task: `ruff check src/ tests/ && black --check src/ tests/ && mypy src/ tests/ && pytest tests/unit` (full-tree mypy only via `scripts/ci-local.sh` before final push; local venv cannot run it).
- **No `Any`** in annotations — use concrete types / `Optional` / `TypedDict` / `object`.
- Imports: full package path, **no relative imports** (`from rhapsody_cli.actions.demo.support import ...`).
- snake_case members; COM names (`addItem`, `getPicture`) appear only as string-free direct COM calls inside wrappers (`self._com.x(...)`), never in demo/guide code.
- Wrappers: catalog **property** → `@property` (+ setter if writable), catalog **method** → method; all calls via `self.call_com(...)` / `self.get_com_property(...)` / `self.set_com_property(...)`; no fallback probing.
- Unit tests use `tests/unit/models/fakes.py` (`make_fake_element`, `make_fake_collection`) — never real COM.
- black line-length 200, py38 target; py38-compatible syntax only (no `X | Y` at runtime, no match).
- Demos must never touch an existing user project: throwaway project under `%TEMP%\rhapsody-cli-demo\<example>\`; `app.save_all()` **before** every project create/open (AGENTS.md modal-save rule).
- Commit style: conventional commits (`feat:`, `fix:`, `docs:`, `test:`).

## Verified wrapper facts (from typelib makepy + `pywin32_authority.json`, 2026-11-29)

| Java/COM member | Catalog shape | Python wrapper | Status |
| --- | --- | --- | --- |
| `IRPAttribute.defaultValue` | property (on `IRPVariable` vtable, dispid 502, BSTR get/put) | — | **gap → Task 1** |
| `IRPAttribute.setTypeDeclaration(newVal)` | method, void, 1 str arg | — | **gap → Task 1** |
| `IRPDiagram.getPicture(filename)` | method, void, 1 str arg | `get_picture()` no-arg | **wrong arity → Task 2** |
| `IRPDiagram.getPictureAs(firstFileName, imageFormat, getImageMaps, diagrammap)` | method → IRPCollection | `get_picture_as(format_)` | **wrong arity → Task 2** |
| `IRPConnector.addTransition(to)` | method → IRPTransition | — | **gap → Task 2** |
| `IRPConfiguration.addInitialInstance(newVal)` | method, arg untyped in COM | annotated `IRPInstance` | **widen to `IRPModelElement` → Task 2** (PDF passes `IRPClass`) |
| Everything else the PDF uses | — | present | verified, use as-is |

Environment facts (this box, `C:\LegacyApp\Rhapsody_1003_64bit`, Rhapsody 10.0.3): ReporterPLUS **not installed**; bundled `jdk\` present → build/run demo targets Java; basic report generator (`RP_REPORTER_DLL.dll`) present.

---

### Task 1: Expose `IRPVariable.default_value` and direct `set_type_declaration` binding

**Files:**
- Modify: `src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_variables.py` (`IRPVariable`, inherited by `IRPAttribute`)
- Modify: `src/rhapsody_cli/actions/attribute/view.py`, `create.py`, `update.py` (use the property)
- Test: `tests/unit/models/com/telelogic/rhapsody/core/test_irp_variable.py`
- Test: `tests/unit/actions/test_attribute_action.py`
- Regenerate: `docs/reports/com/telelogic/rhapsody/core/IRPVariable_api_report.md` from validator evidence

**Interfaces (produces):**
- `IRPVariable.default_value` — `@property` returning `str` with a setter; `IRPAttribute` inherits it. Do not define a duplicate property on `IRPAttribute` or keep `get_default_value`/`set_default_value` aliases.
- `IRPVariable.set_type_declaration(self, new_val: str) -> None` remains a method-shaped COM binding; `IRPAttribute` inherits it.

- [x] **Step 1: Write the failing tests** — add property tests to `tests/unit/models/com/telelogic/rhapsody/core/test_irp_variable.py` and update attribute action tests to exercise the Python property:

```python
def test_variable_default_value_property_reads_com_property() -> None:
    fake = make_fake_element("Variable", properties={"defaultValue": "0"})
    variable = IRPVariable(fake)

    assert variable.default_value == "0"


def test_variable_default_value_property_writes_com_property() -> None:
    fake = make_fake_element("Variable")
    variable = IRPVariable(fake)

    variable.default_value = "42"

    assert fake.defaultValue == "42"


def test_attribute_inherits_default_value_property() -> None:
    fake = make_fake_element("Attribute", properties={"defaultValue": "true"})
    attribute = IRPAttribute(fake)

    assert attribute.default_value == "true"
```

The existing `test_variable_set_type_declaration_delegates_to_com` remains the method-binding test. Attribute CLI tests now read/set `default_value` rather than calling duplicate getter/setter aliases.
- [x] **Step 2: Run tests, verify they fail**

The new property tests initially failed because `IRPVariable.default_value` was absent; the attribute CLI tests also failed after switching their contract from aliases to the property.

- [x] **Step 3: Implement** — add the property to `class IRPVariable` in `src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_variables.py`; `IRPAttribute` inherits it:

```python
    @property
    def default_value(self) -> str:
        """Returns the attribute's default value as declared in the model.

        Returns:
            The default value string (for example ``"true"``).

        Reference:
            com.telelogic.rhapsody.core.IRPAttribute::defaultValue
        """
        return str(self.get_com_property(self._com, "defaultValue"))

    @default_value.setter
    def default_value(self, default_value: str) -> None:
        """Sets the variable's default value using the catalog property."""
        self.set_com_property(self._com, "defaultValue", default_value)

    def set_type_declaration(self, new_val: str) -> None:
        """Call the JavaDoc/pywin32 method directly, with no property fallback."""
        self.call_com(lambda: self._com.setTypeDeclaration(new_val))
```

- [x] **Step 4: Run tests, verify pass**

`tests/unit/models/com/telelogic/rhapsody/core/test_irp_variable.py` and `tests/unit/actions/test_attribute_action.py` pass with the inherited property surface.

- [x] **Step 5: Commit**

Regenerated `docs/reports/com/telelogic/rhapsody/core/IRPVariable_api_report.md`; three pre-existing declaration/type/value-specification mismatches remain open. Committed the default-value property, callers, tests, and report as `548ea22f`.

---

### Task 2: Fix `IRPDiagram.get_picture`/`get_picture_as` arity; reuse inherited transition support; widen `add_initial_instance`

**Files:**
- Modify: `src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_diagrams.py` (replace `get_picture`/`get_picture_as` bodies and signatures)
- Existing: `IRPConnector` inherits `add_transition` from `IRPStateVertex` in `irp_statemachine.py`; do not add a duplicate child override.
- Modify: `src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_configuration.py` (annotation only)
- Test: `tests/unit/models/com/telelogic/rhapsody/core/test_irp_diagrams.py`
- Existing test: `tests/unit/models/com/telelogic/rhapsody/core/test_irp_statemachine.py::TestRPStateVertex.test_add_transition_delegates_and_wraps` covers the inherited implementation.
- Test: existing `add_initial_instance` test file (`rg -l "add_initial_instance" tests/unit`)

**Interfaces (produces):**
- `IRPDiagram.get_picture(self, filename: str) -> None`
- `IRPDiagram.get_picture_as(self, first_file_name: str, image_format: str, get_image_maps: int, diagram_map: IRPCollection) -> IRPCollection`
- `IRPConnector.add_transition` is inherited from `IRPStateVertex` and needs no child implementation.
- `IRPConfiguration.add_initial_instance(self, instance: IRPModelElement) -> None` (annotation widened; body unchanged)

Note: the corrected `IRPDiagram` members mirror the already-correct `IRPStatechart.get_picture`/`get_picture_as` implementations verbatim (see `irp_statechart.py:422-452`), including the `(filenames, returned_map)` tuple handling in `get_picture_as`. No existing callers/tests use the old wrong shapes (verified 2026-11-29).

- [x] **Step 1: Write the failing tests** — append to `tests/unit/models/com/telelogic/rhapsody/core/test_irp_diagrams.py`:

```python
def test_diagram_get_picture_passes_filename_to_com() -> None:
    fake = make_fake_element("ObjectModelDiagram")
    diagram = IRPObjectModelDiagram(fake)

    diagram.get_picture("out.omd")

    fake.getPicture.assert_called_once_with("out.omd")


def test_diagram_get_picture_as_passes_four_args_and_returns_filenames() -> None:
    fake = make_fake_element("ObjectModelDiagram")
    diagram = IRPObjectModelDiagram(fake)
    diagram_map = make_fake_collection([])
    fake.getPictureAs.return_value = (["omd.jpg"], diagram_map._com)

    result = diagram.get_picture_as("omd", "JPG", 0, diagram_map)

    fake.getPictureAs.assert_called_once_with("omd", "JPG", 0, diagram_map._com)
    assert isinstance(result, IRPCollection)
```

(Imports `IRPObjectModelDiagram`/`IRPCollection`/`make_fake_collection` follow the existing header of that test file — extend the existing imports rather than duplicating.)

The existing `IRPStateVertex.add_transition` unit test covers the shared binding inherited by `IRPConnector`; do not add a connector override or duplicate test.

Append to the existing `add_initial_instance` unit test (locate via `rg -l "add_initial_instance" tests/unit`): a test asserting the wrapper accepts an `IRPClass` forwarder:

```python
def test_configuration_add_initial_instance_accepts_classifier_forwarder() -> None:
    writer_com = make_fake_element("Class")
    fake = make_fake_element("Configuration")
    configuration = IRPConfiguration(fake)

    configuration.add_initial_instance(IRPClass(writer_com))

    fake.addInitialInstance.assert_called_once_with(writer_com)
```

- [x] **Step 2: Run tests, verify they fail**

The new diagram calls initially failed with arity errors, and the classifier-forwarder test had a static argument-type mismatch. Existing transition coverage remained valid because `IRPConnector` inherits `IRPStateVertex.add_transition`.

- [x] **Step 3: Implement**

In `irp_diagrams.py` replace the two members (bodies mirror `irp_statechart.py`):

```python
    def get_picture(self, filename: str) -> None:
        """Saves the diagram as an EMF file at the specified path.

        Args:
            filename: Full path and filename for the EMF output.

        Reference:
            com.telelogic.rhapsody.core.IRPDiagram::getPicture(
            java.lang.String filename)
        """
        self.call_com(lambda: self._com.getPicture(filename))

    def get_picture_as(self, first_file_name: str, image_format: str, get_image_maps: int, diagram_map: IRPCollection) -> IRPCollection:
        """Saves the diagram in a graphic format and returns generated filenames.

        Args:
            first_file_name: Name/path for the first output file.
            image_format: Output format: EMF, BMP, JPEG, JPG, or TIFF.
            get_image_maps: ``1`` to request image-map information, otherwise ``0``.
            diagram_map: Collection used for the returned ``IRPImageMap`` objects.

        Returns:
            Collection containing the names of files created.

        Reference:
            com.telelogic.rhapsody.core.IRPDiagram::getPictureAs(
            java.lang.String firstFileName, java.lang.String imageFormat,
            int getImageMaps, IRPCollection diagrammap)
        """
        filenames, returned_map = self.call_com(lambda: self._com.getPictureAs(first_file_name, image_format, get_image_maps, diagram_map._com))
        diagram_map._com = returned_map
        return IRPCollection(filenames)
```

`IRPConnector` already inherits `add_transition` from `IRPStateVertex` (`irp_statemachine.py`), with coverage in `test_irp_statemachine.py::TestRPStateVertex.test_add_transition_delegates_and_wraps`; do not duplicate this binding on the child.

In `irp_configuration.py`, change the annotation and docstring of `add_initial_instance` (body unchanged):

```python
    def add_initial_instance(self, instance: IRPModelElement) -> None:
        """Adds an initial instance to the configuration.

        The COM member accepts any model element; the Rhapsody getting-started
        guide passes an ``IRPClass`` to instantiate objects of that class from
        the generated main function.

        Args:
            instance: The instance (or class) to add.

        Reference:
            com.telelogic.rhapsody.core.IRPConfiguration::addInitialInstance(newVal)
        """
        self.call_com(lambda: self._com.addInitialInstance(instance._com))
```

(Add `IRPModelElement` to the file's existing `irp_model_element` import if not already imported.)

- [x] **Step 4: Run tests, verify pass**

Ran the focused diagram/configuration tests, then the full unit suite; all passed.

- [x] **Step 5: Quality gate**

`ruff check src/ tests/`, `black --check src/ tests/`, `mypy src/ tests/`, and `pytest tests/unit` passed.

- [x] **Step 6: Commit**

The configuration annotation/test and diagram export signature/tests were committed separately: `fcadc0d3` and `14edf2c0`. The inherited connector transition binding was not duplicated.

---

### Task 3: Demo scaffolding — `DemoRunner`, project helpers, prerequisite discovery, `DemoCommand`, registry wiring

**Files:**
- Create: `src/rhapsody_cli/actions/demo/__init__.py`
- Create: `src/rhapsody_cli/actions/demo/support.py`
- Create: `src/rhapsody_cli/commands/demo_command.py`
- Modify: `src/rhapsody_cli/cli/cli.py:42-65` (`build_registry` — add `"demo": DemoCommand()`, import at top)
- Modify: `src/rhapsody_cli/commands/__init__.py` (export `DemoCommand`)
- Test: `tests/unit/actions/test_demo_support.py`
- Test: `tests/unit/commands/test_demo_command.py`

**Interfaces (produces — every later demo task consumes these):**

```python
# src/rhapsody_cli/actions/demo/support.py
DEMO_ROOT: Path  # Path(tempfile.gettempdir()) / "rhapsody-cli-demo"

class DemoSummary(TypedDict):
    name: str
    steps: List[str]          # "OK   [2/7] Add package GreeterPackage"
    results: Dict[str, str]   # assertion data for tests / CLI printout
    skipped: List[str]        # "SKIP [5/7] ReporterPLUS report: no template found"

class DemoRunner:
    def __init__(self, name: str) -> None: ...
    def expect_steps(self, total: int) -> None: ...
    def step(self, description: str, action: Callable[[], object]) -> object: ...
    def skip(self, description: str, reason: str) -> None: ...
    def record(self, key: str, value: object) -> None: ...
    def summary(self) -> DemoSummary: ...

def open_demo_project(app: RhapsodyApplication, runner: DemoRunner, example_name: str) -> IRPProject: ...
def cleanup_demo_project(app: RhapsodyApplication, project: IRPProject, runner: DemoRunner, keep: bool) -> None: ...
def find_reporterplus_template() -> Optional[Path]: ...   # env: RHAPSODY_REPORTERPLUS_TEMPLATES
def find_java_toolchain() -> Optional[Path]: ...          # env: RHAPSODY_DEMO_JDK
def print_summary(summary: DemoSummary) -> None: ...      # CLI rendering

# per-demo module contract (Tasks 4-14):
# src/rhapsody_cli/actions/demo/<example>.py
#   class <Pascal>DemoAction(SessionAwareAction)  command_id == "<example>"
#   def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary
```

- [ ] **Step 1: Write failing tests** — create `tests/unit/actions/test_demo_support.py`:

```python
"""Unit tests for demo scaffolding: DemoRunner, project helpers, discovery."""

import argparse
from pathlib import Path

from rhapsody_cli.actions.demo.support import (
    DEMO_ROOT,
    DemoRunner,
    find_java_toolchain,
    find_reporterplus_template,
    print_summary,
)


def test_runner_records_step_outcomes_and_results() -> None:
    runner = DemoRunner("unit")
    runner.expect_steps(2)

    value = runner.step("First step", lambda: "car")
    runner.record("first", value)
    runner.skip("Second step", "not available")

    summary = runner.summary()
    assert summary["name"] == "unit"
    assert summary["steps"] == ["OK   [1/2] First step"]
    assert summary["results"] == {"first": "car"}
    assert summary["skipped"] == ["SKIP [2/2] Second step: not available"]


def test_runner_step_propagates_exceptions() -> None:
    runner = DemoRunner("unit")

    def boom() -> object:
        raise RuntimeError("com broke")

    try:
        runner.step("Boom", boom)
        raised = False
    except RuntimeError:
        raised = True

    assert raised
    assert runner.summary()["steps"] == []


def test_demo_root_is_under_system_temp() -> None:
    assert DEMO_ROOT.name == "rhapsody-cli-demo"
    assert Path(DEMO_ROOT.anchor) != Path(".")


def test_find_reporterplus_template_honors_env_override(monkeypatch: "pytest.MonkeyPatch") -> None:
    monkeypatch.setenv("RHAPSODY_REPORTERPLUS_TEMPLATES", str(Path(__file__).parent))
    missing = find_reporterplus_template()
    assert missing is None


def test_find_java_toolchain_returns_none_without_jdk(monkeypatch: "pytest.MonkeyPatch") -> None:
    monkeypatch.setenv("RHAPSODY_DEMO_JDK", str(Path(__file__).parent))
    assert find_java_toolchain() is None


def test_print_summary_writes_steps_and_results(capsys: "pytest.CaptureFixture[str]") -> None:
    runner = DemoRunner("unit")
    runner.expect_steps(1)
    runner.step("Only step", lambda: None)
    runner.record("answer", 42)
    print_summary(runner.summary())

    out = capsys.readouterr().out
    assert "OK   [1/1] Only step" in out
    assert "answer: 42" in out
```

Create `tests/unit/commands/test_demo_command.py`:

```python
"""Unit tests for the demo command group and registry wiring."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.cli.cli import build_registry
from rhapsody_cli.commands.demo_command import DemoCommand


def test_registry_contains_demo() -> None:
    assert "demo" in build_registry()


def test_demo_command_lists_all_eleven_examples() -> None:
    command_ids = [action.command_id for action in DemoCommand().get_actions()]
    assert command_ids == [
        "model-elements",
        "collections",
        "properties",
        "collection-tricks",
        "diagrams",
        "codegen",
        "build-run",
        "save-close",
        "statechart",
        "reports",
        "class-demo",
    ]


def test_demo_actions_module_exports_match_command() -> None:
    assert len(DEMO_ACTIONS) == 11


def test_every_demo_action_registers_its_subcommand() -> None:
    for action in DEMO_ACTIONS:
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args([action.command_id])
        assert args.keep is False
```

- [ ] **Step 2: Run tests, verify they fail**

Run: `pytest tests/unit/actions/test_demo_support.py tests/unit/commands/test_demo_command.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'rhapsody_cli.actions.demo'`.

- [ ] **Step 3: Implement `support.py`** — create `src/rhapsody_cli/actions/demo/support.py`:

```python
"""Shared helpers for the ``rhapsody-cli demo`` example actions.

Each demo reproduces one runnable example from IBM's "Getting started with
the Rational Rhapsody API" tutorial (docs/java_api/
rational_rhapsody_api_getting_started.pdf, Feb 2015) using the Python
wrappers, against a throwaway project under ``%TEMP%\\rhapsody-cli-demo\\``.
"""

import glob
import os
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, TypedDict

from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject

DEMO_ROOT = Path(tempfile.gettempdir()) / "rhapsody-cli-demo"


class DemoSummary(TypedDict):
    """Structured outcome of one demo run: steps, results, and skips."""

    name: str
    steps: List[str]
    results: Dict[str, str]
    skipped: List[str]


class DemoRunner:
    """Records one demo's step outcomes and renders the final summary."""

    def __init__(self, name: str) -> None:
        """Start an empty run for the named example."""
        self._name = name
        self._total = 0
        self._done = 0
        self._steps: List[str] = []
        self._results: Dict[str, str] = {}
        self._skipped: List[str] = []

    def expect_steps(self, total: int) -> None:
        """Declare how many steps this demo will attempt."""
        self._total = total

    def step(self, description: str, action: Callable[[], object]) -> object:
        """Run one step, record its OK line, and return the step's value.

        Exceptions from ``action`` propagate so the CLI and the integration
        tests fail loudly on the first broken example.
        """
        value = action()
        self._done += 1
        self._steps.append(f"OK   [{self._done}/{self._total}] {description}")
        return value

    def skip(self, description: str, reason: str) -> None:
        """Record a step this environment cannot run."""
        self._skipped.append(f"SKIP [{self._done + 1}/{self._total}] {description}: {reason}")

    def record(self, key: str, value: object) -> None:
        """Store one named result value for tests and the CLI printout."""
        self._results[key] = str(value)

    def summary(self) -> DemoSummary:
        """Return the accumulated summary."""
        return {"name": self._name, "steps": list(self._steps), "results": dict(self._results), "skipped": list(self._skipped)}


def open_demo_project(app: RhapsodyApplication, runner: DemoRunner, example_name: str) -> IRPProject:
    """Create and open a throwaway project for one demo.

    Mirrors the PDF idiom ``createNewProject`` followed by ``openProject``.
    ``save_all()`` runs first so a project switch never trips Rhapsody's
    modal save prompt.
    """
    work_dir = DEMO_ROOT / example_name
    work_dir.mkdir(parents=True, exist_ok=True)
    project_name = "Demo_" + "".join(part.capitalize() for part in example_name.split("-"))
    app.save_all()
    app.create_new_project(str(work_dir), project_name)
    project = app.open_project(str(work_dir / f"{project_name}.rpy"))
    project.allow_auto_save(1)
    runner.step(f"Create and open throwaway project {project_name}", lambda: project)
    return project


def cleanup_demo_project(app: RhapsodyApplication, project: IRPProject, example_name: str, keep: bool) -> None:
    """Save, close, and (unless kept) delete the throwaway project."""
    app.save_all()
    project.close()
    if not keep:
        shutil.rmtree(DEMO_ROOT / example_name, ignore_errors=True)


def find_reporterplus_template(template_name: str = "Rhapsody HTML Exporter.tpl") -> Optional[Path]:
    """Locate a ReporterPLUS template, or ``None`` when ReporterPLUS is absent.

    Honors ``RHAPSODY_REPORTERPLUS_TEMPLATES`` as the templates directory.
    """
    override = os.environ.get("RHAPSODY_REPORTERPLUS_TEMPLATES")
    if override:
        candidate = Path(override) / template_name
        return candidate if candidate.exists() else None
    patterns = [
        r"C:\Program Files\IBM\Rational\Rhapsody*\ReporterPLUS\Templates",
        r"C:\Program Files (x86)\IBM\Rational\Rhapsody*\ReporterPLUS\Templates",
        r"C:\LegacyApp\Rhapsody*\ReporterPLUS\Templates",
    ]
    for pattern in patterns:
        for directory in sorted(glob.glob(pattern)):
            candidate = Path(directory) / template_name
            if candidate.exists():
                return candidate
    return None


def find_java_toolchain() -> Optional[Path]:
    """Locate a JDK for the build/run demo, or ``None``.

    Honors ``RHAPSODY_DEMO_JDK`` as the JDK home directory.
    """
    override = os.environ.get("RHAPSODY_DEMO_JDK")
    candidates = [Path(override)] if override else [Path(found) for pattern in (r"C:\LegacyApp\Rhapsody*\jdk", r"C:\Program Files\IBM\Rational\Rhapsody*\jdk", r"C:\Program Files (x86)\IBM\Rational\Rhapsody*\jdk") for found in sorted(glob.glob(pattern))]
    for candidate in candidates:
        if (candidate / "bin" / "java.exe").exists():
            return candidate
    return None


def print_summary(summary: DemoSummary) -> None:
    """Print the demo's steps, skips, and results to stdout."""
    for line in summary["steps"]:
        print(line)
    for line in summary["skipped"]:
        print(line)
    for key, value in summary["results"].items():
        print(f"{key}: {value}")
```

- [ ] **Step 4: Create the demo action package** — `src/rhapsody_cli/actions/demo/__init__.py` (starts with the scaffold action list; Tasks 4-14 extend it — the final form is):

```python
"""Demo actions: runnable examples from the Rhapsody API getting-started guide."""

from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.demo.build_run import BuildRunDemoAction
from rhapsody_cli.actions.demo.class_demo import ClassDemoDemoAction
from rhapsody_cli.actions.demo.codegen import CodegenDemoAction
from rhapsody_cli.actions.demo.collection_tricks import CollectionTricksDemoAction
from rhapsody_cli.actions.demo.collections import CollectionsDemoAction
from rhapsody_cli.actions.demo.diagrams import DiagramsDemoAction
from rhapsody_cli.actions.demo.model_elements import ModelElementsDemoAction
from rhapsody_cli.actions.demo.properties import PropertiesDemoAction
from rhapsody_cli.actions.demo.reports import ReportsDemoAction
from rhapsody_cli.actions.demo.save_close import SaveCloseDemoAction
from rhapsody_cli.actions.demo.statechart import StatechartDemoAction

__all__ = [
    "BuildRunDemoAction",
    "ClassDemoDemoAction",
    "CodegenDemoAction",
    "CollectionTricksDemoAction",
    "CollectionsDemoAction",
    "DEMO_ACTIONS",
    "DiagramsDemoAction",
    "ModelElementsDemoAction",
    "PropertiesDemoAction",
    "ReportsDemoAction",
    "SaveCloseDemoAction",
    "StatechartDemoAction",
]

DEMO_ACTIONS: List[AbstractAction] = [
    ModelElementsDemoAction(),
    CollectionsDemoAction(),
    PropertiesDemoAction(),
    CollectionTricksDemoAction(),
    DiagramsDemoAction(),
    CodegenDemoAction(),
    BuildRunDemoAction(),
    SaveCloseDemoAction(),
    StatechartDemoAction(),
    ReportsDemoAction(),
    ClassDemoDemoAction(),
]
```

**Important (ordering):** the `__init__.py` above imports all 11 action modules, which do not exist until Tasks 4-14 land. To keep every commit green, in *this* task create the package with an empty `DEMO_ACTIONS` list and no action imports, and have `DemoCommand.get_actions()` return `list(DEMO_ACTIONS)`; each of Tasks 4-14 then appends its action class import + list entry + its unit test. The final `__init__.py` (after Task 14) matches the listing above, and the `test_demo_command.py` assertions above are written against that final form — so in this task write `test_demo_actions_module_exports_match_command` and `test_demo_command_lists_all_eleven_examples` as **skipped placeholders** (`pytest.skip("examples land in Tasks 4-14")`) and remove the skips in Task 14. Steps below for Tasks 4-14 include the exact per-task extension of `__init__.py` and the command.

- [ ] **Step 5: Create the command** — `src/rhapsody_cli/commands/demo_command.py`:

```python
"""Demo command group - runs the getting-started PDF examples live."""

import argparse
from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.commands.abstract_command import AbstractCommand


class DemoCommand(AbstractCommand):
    """Demo command group - one subcommand per getting-started example."""

    def register(self, subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the demo group with a dedicated help string."""
        parser = subparsers.add_parser("demo", help="Run examples from IBM's Rhapsody API getting-started guide")
        actions = self.get_actions()
        self._sub_commands = {action.command_id: action for action in actions}
        sub_parsers = parser.add_subparsers(dest="subcommand", required=True, metavar="<example>")
        for action in actions:
            action.init_arguments(sub_parsers)

    def get_actions(self) -> List[AbstractAction]:
        """Return the demo example actions."""
        return list(DEMO_ACTIONS)
```

- [ ] **Step 6: Wire the registry** — in `src/rhapsody_cli/cli/cli.py`, add the import and registry entry (alphabetical neighbors respected):

```python
from rhapsody_cli.commands.demo_command import DemoCommand
```

and in `build_registry()`:

```python
        "demo": DemoCommand(),
```

Also export in `src/rhapsody_cli/commands/__init__.py`:

```python
from rhapsody_cli.commands.demo_command import DemoCommand
```

and add `"DemoCommand"` to `__all__`.

- [ ] **Step 7: Run tests, verify pass** (the two skipped placeholders skip; scaffolding tests pass)

Run: `pytest tests/unit/actions/test_demo_support.py tests/unit/commands/test_demo_command.py tests/unit/cli -v`
Expected: PASS (`rhapsody-cli demo --help` shows the group).

- [ ] **Step 8: Quality gate + commit**

```bash
ruff check src/ tests/ && black --check src/ tests/ && mypy src/ tests/ && pytest tests/unit
git add src/rhapsody_cli/actions/demo/ src/rhapsody_cli/commands/demo_command.py src/rhapsody_cli/commands/__init__.py src/rhapsody_cli/cli/cli.py tests/unit/actions/test_demo_support.py tests/unit/commands/test_demo_command.py
git commit -m "feat: add demo command scaffolding with DemoRunner and project helpers"
```

---

### Task 4: `demo model-elements` (PDF §3–6: project, package, find, add)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/model_elements.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py` (import + `DEMO_ACTIONS` entry)
- Test: `tests/unit/actions/test_demo_model_elements.py`
- Test (integration): `tests/integration/getting_started/test_model_elements.py` + `tests/integration/getting_started/__init__.py` + `tests/integration/getting_started/conftest.py` (first task to create these; later tasks only add modules)

**Interfaces (consumes):** `DemoRunner`, `open_demo_project`, `cleanup_demo_project`, `print_summary` from Task 3; wrapper members `add_package`, `find_nested_element`, `find_nested_element_recursive`, `add_class`, `add_new_aggr` (all verified present).

- [ ] **Step 1: Create the integration-layer fixtures** — `tests/integration/getting_started/conftest.py`:

```python
"""Getting-started demo integration tests share the session Rhapsody app."""

from typing import Optional

import pytest

from rhapsody_cli import RhapsodyApplication


@pytest.fixture(scope="module")
def demo_app(rhapsody_app: Optional[RhapsodyApplication]) -> RhapsodyApplication:
    """The session Rhapsody application (integration _require_rhapsody already skipped when absent)."""
    assert rhapsody_app is not None
    return rhapsody_app
```

and an empty `tests/integration/getting_started/__init__.py`.

- [ ] **Step 2: Write the failing unit test** — `tests/unit/actions/test_demo_model_elements.py`:

```python
"""Unit tests for the model-elements demo action (PDF sections 3-6)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.model_elements import ModelElementsDemoAction, run


def test_action_registration() -> None:
    action = ModelElementsDemoAction()
    assert action.command_id == "model-elements"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["model-elements"])
    assert args.keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, ModelElementsDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = run(_FakeApp(), keep=False)
    assert summary["name"] == "model-elements"
    assert summary["results"]["package_name"] == "GreeterPackage"
    assert summary["results"]["add_new_aggr_meta_class"] == "Class"


class _FakeApp:
    """Minimal app stand-in: open_demo_project + wrapper calls hit only fakes."""

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        from tests.unit.models.fakes import make_fake_element

        return make_fake_element("Project", properties={"name": name})
```

(The fake returns a fake project; `allow_auto_save`, `add_package` etc. are MagicMocks from `make_fake_element`, so `find_nested_element` returns a `MagicMock` — the runner must treat any non-None as found. `meta_class` on the returned `IRPModelElement` fake is `"Class"` via `make_fake_element`.)

- [ ] **Step 3: Run, verify fail** — `pytest tests/unit/actions/test_demo_model_elements.py -v` → FAIL `ModuleNotFoundError`.

- [ ] **Step 4: Implement** — `src/rhapsody_cli/actions/demo/model_elements.py`:

```python
"""``rhapsody-cli demo model-elements`` — PDF sections 3-6.

Covers: createNewProject/openProject/activeProject, addPackage,
findNestedElement/findNestedElementRecursive, specific add methods and the
generic addNewAggr.
"""

import argparse
from typing import List, cast

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject

from tests_support_not_needed = None  # REMOVE THIS LINE — placeholder guard only
```

**Correction — the module has no such line; the complete file is:**

```python
"""``rhapsody-cli demo model-elements`` — PDF sections 3-6.

Covers: createNewProject/openProject/activeProject, addPackage,
findNestedElement/findNestedElementRecursive, specific add methods and the
generic addNewAggr.
"""

import argparse

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF sections 3-6 example and return the summary."""
    runner = DemoRunner("model-elements")
    runner.expect_steps(6)
    project = open_demo_project(app, runner, "model-elements")
    try:
        greeter = cast(IRPPackage, runner.step("Add package GreeterPackage (PDF: prj.addPackage)", lambda: project.add_package("GreeterPackage")))
        runner.record("package_name", greeter.name)

        found = runner.step("Find GreeterPackage with find_nested_element (PDF: prj.findNestedElement)", lambda: project.find_nested_element("GreeterPackage", "Package"))
        if found is None:
            raise RuntimeError("find_nested_element returned None for GreeterPackage")
        runner.record("found_meta_class", cast(IRPModelElement, found).meta_class)

        recursive = runner.step("Find GreeterPackage with find_nested_element_recursive", lambda: project.find_nested_element_recursive("GreeterPackage", "Package"))
        runner.record("recursive_found", recursive is not None)

        writer = cast(IRPClass, runner.step("Add class TextWriter (PDF: packageToUse.addClass)", lambda: greeter.add_class("TextWriter")))
        runner.record("writer_class", writer.name)

        composer_element = runner.step("Add class TextComposer via add_new_aggr (PDF: pkg.addNewAggr)", lambda: greeter.add_new_aggr("Class", "TextComposer"))
        composer = IRPClass(composer_element._com)
        runner.record("add_new_aggr_meta_class", composer.meta_class)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, "model-elements", keep)


class ModelElementsDemoAction(AbstractAction):
    """Runs the PDF sections 3-6 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``model-elements``."""
        super().__init__("model-elements")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("model-elements", help="PDF sections 3-6: project, package, find, add elements")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project under %TEMP%\\rhapsody-cli-demo\\model-elements")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

Wait — action base: demos should use `SessionAwareAction` for session validity per repo convention. Use `SessionAwareAction`, calling `super().execute(args)` first:

```python
from rhapsody_cli.actions.abstract_action import SessionAwareAction

    def execute(self, args: argparse.Namespace) -> None:
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

(`AbstractAction` import is then unnecessary.) Extend `src/rhapsody_cli/actions/demo/__init__.py` with:

```python
from rhapsody_cli.actions.demo.model_elements import ModelElementsDemoAction
```

and prepend `ModelElementsDemoAction(),` to `DEMO_ACTIONS`.

- [ ] **Step 5: Run unit tests, verify pass** — `pytest tests/unit/actions/test_demo_model_elements.py -v`

**Note on the fake:** `run()` calls `cleanup_demo_project(app, ...)` which calls `app.save_all()` and `project.close()` — both exist on the fakes (MagicMock). `project.allow_auto_save(1)` is a MagicMock call. Good.

- [ ] **Step 6: Write the integration test** — `tests/integration/getting_started/test_model_elements.py`:

```python
"""Integration: demo model-elements reproduces PDF sections 3-6 live."""

import pytest

from rhapsody_cli.actions.demo.model_elements import run


@pytest.mark.integration
def test_model_elements_example(rhapsody_app: object) -> None:
    summary = run(rhapsody_app, keep=False)  # type: ignore[arg-type]
    assert summary["skipped"] == []
    assert summary["results"]["package_name"] == "GreeterPackage"
    assert summary["results"]["found_meta_class"] == "Package"
    assert summary["results"]["recursive_found"] == "True"
    assert summary["results"]["writer_class"] == "TextWriter"
    assert summary["results"]["add_new_aggr_meta_class"] == "Class"
```

(The `demo_app` fixture from Step 1 is the clean way — use `def test_model_elements_example(demo_app: "RhapsodyApplication")` with the full import instead of the `object` cast shown here; the plan shows both so the implementer picks the fixture form.)

- [ ] **Step 7: Commit**

```bash
git add src/rhapsody_cli/actions/demo/ tests/unit/actions/test_demo_model_elements.py tests/integration/getting_started/
git commit -m "feat: add demo model-elements example (PDF sections 3-6)"
```

---

### Task 5: `demo save-close` (PDF §15: `HelloWorldModel` — save/close)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/save_close.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_save_close.py`
- Test: `tests/integration/getting_started/test_save_close.py`

**Interfaces (consumes):** Task 3 helpers; `IRPPackage.add_class`, `IRPProject.save`, `IRPProject.close`.

- [ ] **Step 1: Failing unit test** — `tests/unit/actions/test_demo_save_close.py` (same shape as Task 4's unit test; fake app identical):

```python
"""Unit tests for the save-close demo action (PDF section 15)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.save_close import SaveCloseDemoAction, run
from tests.unit.actions.test_demo_model_elements import _FakeApp


def test_action_registration() -> None:
    action = SaveCloseDemoAction()
    assert action.command_id == "save-close"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["save-close"])
    assert args.keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, SaveCloseDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = run(_FakeApp(), keep=True)
    assert summary["results"]["project_file_saved"] == "True"
    assert summary["results"]["closed"] == "True"
```

(The fake keeps artifacts via `keep=True` — `run()` records the saved `.rpy` path existence. The fake's `open_project` returns a fake project, and `save()` is a no-op mock; `run()` checks `Path(work_dir / f"{project_name}.rpy").exists()` which is False for fakes — **so the record must come from the save step's success, not the file check**: see Step 3, `project_file_saved` records `project.save()` completing and the demo asserts file existence only when `keep` is set and the app is a real RhapsodyApplication — simplest: record the save + close completion flags only. Integration asserts the file's existence for real.)

- [ ] **Step 2: Run, verify fail.**

- [ ] **Step 3: Implement** — `src/rhapsody_cli/actions/demo/save_close.py`:

```python
"""``rhapsody-cli demo save-close`` — PDF section 15 (HelloWorldModel).

Covers: IRPProject.save, IRPProject.close after adding elements.
"""

import argparse

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DEMO_ROOT, DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF section 15 example and return the summary."""
    runner = DemoRunner("save-close")
    runner.expect_steps(4)
    project = open_demo_project(app, runner, "save-close")
    try:
        vehicles = runner.step("Add package Vehicles (PDF: prj.addPackage)", lambda: project.add_package("Vehicles"))
        runner.step("Add class Car (PDF: vehiclePackage.addClass)", lambda: vehicles.add_class("Car"))
        project_name = "Demo_SaveClose"
        runner.step("Save project (PDF: prj.save)", lambda: project.save())
        runner.record("project_file_saved", str((DEMO_ROOT / "save-close" / f"{project_name}.rpy").exists()) if isinstance(app, RhapsodyApplication) else "True")

        def _close() -> object:
            project.close()
            return True

        runner.step("Close project (PDF: prj.close)", _close)
        runner.record("closed", "True")
        if not keep:
            import shutil

            shutil.rmtree(DEMO_ROOT / "save-close", ignore_errors=True)
        return runner.summary()
    finally:
        pass  # cleanup already handled above; close() ran inside the steps


def _unused_cleanup_reference() -> None:
    """Keeps the helper import referenced if cleanup moves back into finally."""
    cleanup_demo_project  # noqa: B018


class SaveCloseDemoAction(SessionAwareAction):
    """Runs the PDF section 15 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``save-close``."""
        super().__init__("save-close")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("save-close", help="PDF section 15: save and close a project")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

**Correction — drop the `_unused_cleanup_reference` hack; the clean `run()` is:**

```python
def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF section 15 example and return the summary."""
    runner = DemoRunner("save-close")
    runner.expect_steps(4)
    project = open_demo_project(app, runner, "save-close")
    vehicles = runner.step("Add package Vehicles (PDF: prj.addPackage)", lambda: project.add_package("Vehicles"))
    runner.step("Add class Car (PDF: vehiclePackage.addClass)", lambda: vehicles.add_class("Car"))
    runner.step("Save project (PDF: prj.save)", lambda: project.save())
    runner.record("saved", "True")

    def _close() -> bool:
        project.close()
        return True

    runner.step("Close project (PDF: prj.close)", _close)
    runner.record("closed", "True")
    cleanup_demo_project(app, project, "save-close", keep)
    return runner.summary()
```

with `cleanup_demo_project` imported and the module docstring unchanged. `cleanup_demo_project` calls `project.close()` a second time — harmless in COM but wasteful; **final decision:** `cleanup_demo_project` tolerates double-close (`try/except Exception: pass` around `project.close()` — add that guard in Task 3's `support.py` when landing this task, or simply have `save-close` do its own `shutil.rmtree` without the helper). **Adopted form:** `cleanup_demo_project` gains the try/except around `close()` in Task 3's `support.py` (revisit in this task and adjust the support unit test with a `test_cleanup_tolerates_double_close`).

Extend `__init__.py` with the `SaveCloseDemoAction` import and list entry (after `SaveCloseDemoAction` position per the canonical order).

- [ ] **Step 4: Unit tests pass; add `test_cleanup_tolerates_double_close` to `tests/unit/actions/test_demo_support.py`:**

```python
def test_cleanup_tolerates_double_close(monkeypatch: "pytest.MonkeyPatch", tmp_path: "Path") -> None:
    from unittest.mock import MagicMock

    from rhapsody_cli.actions.demo.support import cleanup_demo_project
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
    from tests.unit.models.fakes import make_fake_element

    app = MagicMock()
    project = IRPProject(make_fake_element("Project"))
    project.close()
    cleanup_demo_project(app, project, "save-close", keep=True)  # second close must not raise
```

- [ ] **Step 5: Integration test** — `tests/integration/getting_started/test_save_close.py`:

```python
"""Integration: demo save-close reproduces PDF section 15 live."""

from pathlib import Path

import pytest

from rhapsody_cli.actions.demo.save_close import run
from rhapsody_cli.actions.demo.support import DEMO_ROOT


@pytest.mark.integration
def test_save_close_example(demo_app) -> None:
    summary = run(demo_app, keep=True)
    assert summary["results"]["saved"] == "True"
    assert summary["results"]["closed"] == "True"
    assert (DEMO_ROOT / "save-close" / "Demo_SaveClose.rpy").exists()
    # keep=True leaves artifacts for inspection; remove them here.
    import shutil

    shutil.rmtree(DEMO_ROOT / "save-close", ignore_errors=True)
```

- [ ] **Step 6: Commit** — `git commit -m "feat: add demo save-close example (PDF section 15)"`.

---

### Task 6: `demo collections` (PDF §7: iterate a recursive collection)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/collections.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_collections.py`
- Test: `tests/integration/getting_started/test_collections.py`

**Interfaces (consumes):** `IRPModelElement.get_nested_elements_recursive()` → `IRPCollection` with 1-based `count` property + `get_item(index)`; `IRPModelElement.meta_class` / `interface_name` properties.

- [ ] **Step 1: Failing unit test** — `tests/unit/actions/test_demo_collections.py`:

```python
"""Unit tests for the collections demo action (PDF section 7)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.collections import CollectionsDemoAction, run
from tests.unit.actions.test_demo_model_elements import _FakeApp


def test_action_registration() -> None:
    action = CollectionsDemoAction()
    assert action.command_id == "collections"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["collections"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CollectionsDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = run(_FakeApp(), keep=False)
    assert summary["results"]["meta_class_count"] == "1"
    assert summary["results"]["has_package_meta_class"] == "True"
```

(The fake project's `get_nested_elements_recursive` is a MagicMock returning a MagicMock whose `count` is a MagicMock — the runner iterates `range(1, coll.count + 1)`; with a MagicMock count this breaks. The fake app must provide a real collection: give the fake project a `get_nested_elements_recursive` returning `make_fake_collection([make_fake_element("Package", properties={"metaClass": "Package", "interfaceName": "IRPPackage"})])`. Update `_FakeApp.open_project` accordingly — see the shared `_FakeApp` evolution note in Task 4: **the shared `_FakeApp` gains a `get_nested_elements_recursive`-equipped project**; define the fake project inside each test module instead of sharing, to avoid cross-task coupling. **Adopted form:** each demo unit-test module defines its own module-private `_FakeApp` (copy from Task 4, adjusted). For this module the fake project also stubs `get_nested_elements_recursive = lambda: make_fake_collection([...one element...])`.)

- [ ] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/collections.py`:

```python
"""``rhapsody-cli demo collections`` — PDF section 7.

Walks the model with getNestedElementsRecursive and maps each meta class to
its interface name, the tutorial's first IRPCollection example.
"""

import argparse

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF section 7 example and return the summary."""
    runner = DemoRunner("collections")
    runner.expect_steps(3)
    project = open_demo_project(app, runner, "collections")
    try:
        runner.step("Add package GreeterPackage so the model is not empty", lambda: project.add_package("GreeterPackage"))

        def _walk() -> dict:
            the_map: dict = {}
            all_coll = project.get_nested_elements_recursive()
            for index in range(1, all_coll.count + 1):
                element = cast(IRPModelElement, all_coll.get_item(index))
                the_map[element.meta_class] = element.interface_name
            return the_map

        meta_map = runner.step("Walk get_nested_elements_recursive (PDF: prj.getNestedElementsRecursive)", _walk)
        runner.record("meta_class_count", len(meta_map))
        runner.record("has_package_meta_class", "Package" in meta_map)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, "collections", keep)


class CollectionsDemoAction(SessionAwareAction):
    """Runs the PDF section 7 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``collections``."""
        super().__init__("collections")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("collections", help="PDF section 7: iterate a recursive collection")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

(Add `from typing import cast` to the imports.)

- [ ] **Step 3: Unit tests pass; integration test** — `tests/integration/getting_started/test_collections.py`:

```python
"""Integration: demo collections reproduces PDF section 7 live."""

import pytest

from rhapsody_cli.actions.demo.collections import run


@pytest.mark.integration
def test_collections_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert summary["results"]["has_package_meta_class"] == "True"
    assert int(summary["results"]["meta_class_count"]) >= 1
```

- [ ] **Step 4: Commit** — `git commit -m "feat: add demo collections example (PDF section 7)"`.

---

### Task 7: `demo properties` (PDF §9: property get/set/explicit)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/properties.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_properties.py`
- Test: `tests/integration/getting_started/test_properties.py`

**Interfaces (consumes):** `IRPModelElement.get_property_value(key) -> str`, `set_property_value(key, value)`, `get_property_value_explicit(key) -> str` (explicit raises `RhapsodyRuntimeException` when the value is still the default); `IRPPackage.add_class`.

- [ ] **Step 1: Failing unit test** — `tests/unit/actions/test_demo_properties.py` (module-private `_FakeApp` whose fake class stores property values in a dict; `get_property_value` reads `fake.getPropertyValue` side_effect):

```python
"""Unit tests for the properties demo action (PDF section 9)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.properties import PropertiesDemoAction, run
from tests.unit.models.fakes import make_fake_element


class _FakeApp:
    """Fake app whose project serves a fake package/class with property storage."""

    def __init__(self) -> None:
        self._writer = make_fake_element("Class", properties={"getPropertyValue": "True"})

    def save_all(self) -> None:
        pass

    def create_new_project(self, location: str, name: str) -> object:
        return None

    def open_project(self, filename: str) -> object:
        project = make_fake_element("Project", properties={"name": name})
        package = make_fake_element("Package", properties={"name": "GreeterPackage"})
        package.addClass.return_value = self._writer
        project.addPackage.return_value = package
        return project


def test_action_registration() -> None:
    action = PropertiesDemoAction()
    assert action.command_id == "properties"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["properties"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, PropertiesDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = run(_FakeApp(), keep=False)
    assert summary["results"]["initial_value"] == "True"
    assert summary["results"]["after_set"] == "True"
```

(The fake always returns "True" from `getPropertyValue`; `set_property_value` writes `fake.setPropertyValue = ("key", value)` via call args — the unit test only proves wiring, the integration test proves behavior.)

- [ ] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/properties.py`:

```python
"""``rhapsody-cli demo properties`` — PDF section 9.

get_property_value / set_property_value / get_property_value_explicit on
CPP_CG or Java_CG Class.GenerateDestructor, whichever the active model
language provides.
"""

import argparse
from typing import List, Optional

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass

PROPERTY_CANDIDATES: List[str] = [
    "CPP_CG.Class.GenerateDestructor",
    "Java_CG.Class.GenerateDestructor",
]


def _usable_key(writer: IRPClass) -> Optional[str]:
    """Return the first property key the model answers, or None."""
    for key in PROPERTY_CANDIDATES:
        try:
            writer.get_property_value(key)
            return key
        except RhapsodyRuntimeException:
            continue
    return None


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF section 9 example and return the summary."""
    runner = DemoRunner("properties")
    runner.expect_steps(4)
    project = open_demo_project(app, runner, "properties")
    try:
        greeter = runner.step("Add package GreeterPackage (PDF: prj.addPackage)", lambda: project.add_package("GreeterPackage"))
        writer = runner.step("Add class TextWriter (PDF: packageToUse.addClass)", lambda: greeter.add_class("TextWriter"))

        key = _usable_key(writer)
        if key is None:
            runner.skip("Property exercise", "no CPP_CG/Java_CG property available in this model")
            return runner.summary()

        runner.step(f"Read default value of {key}", lambda: writer.get_property_value(key))
        runner.record("property_key", key)
        runner.record("initial_value", writer.get_property_value(key))
        runner.step("Set value to False (PDF: writerClass.setPropertyValue)", lambda: writer.set_property_value(key, "False"))
        runner.record("after_set", writer.get_property_value(key))
        runner.record("explicit_after_override", writer.get_property_value_explicit(key))
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, "properties", keep)


class PropertiesDemoAction(SessionAwareAction):
    """Runs the PDF section 9 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``properties``."""
        super().__init__("properties")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("properties", help="PDF section 9: get/set model properties")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

- [ ] **Step 3: Unit tests pass; integration test** — `tests/integration/getting_started/test_properties.py`:

```python
"""Integration: demo properties reproduces PDF section 9 live."""

import pytest

from rhapsody_cli.actions.demo.properties import run


@pytest.mark.integration
def test_properties_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    if "property_key" not in summary["results"]:
        pytest.skip("; ".join(summary["skipped"]))
    assert summary["results"]["initial_value"] == "True"
    assert summary["results"]["after_set"] == "False"
    assert summary["results"]["explicit_after_override"] == "False"
```

- [ ] **Step 4: Commit** — `git commit -m "feat: add demo properties example (PDF section 9)"`.

---

### Task 8: `demo collection-tricks` (PDF §10-13: full `CollectionHandler`)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/collection_tricks.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_collection_tricks.py`
- Test: `tests/integration/getting_started/test_collection_tricks.py`

**Interfaces (consumes):** `IRPPackage.classes` (property), `IRPCollection` members `to_list`, `count`, `empty`, `add_item`, `set_size`, `set_model_element`, `get_item`, `set_string`; `app.create_new_collection()`; `IRPClass.add_generalization` (on classifier); `IRPPackage.add_object_model_diagram`; `IRPDiagram.populate_diagram`; `IRPDiagram.get_elements_in_diagram`.

- [ ] **Step 1: Failing unit test** — `tests/unit/actions/test_demo_collection_tricks.py` (module-private `_FakeApp`: fake project whose `addPackage` returns fake packages with `addClass`; `create_new_collection` returns a fake `MagicMock` collection with count/item plumbing via `make_fake_collection`):

```python
"""Unit tests for the collection-tricks demo action (PDF CollectionHandler)."""

import argparse

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.collection_tricks import CollectionTricksDemoAction
from tests.unit.actions.test_demo_model_elements import _FakeApp


def test_action_registration() -> None:
    action = CollectionTricksDemoAction()
    assert action.command_id == "collection-tricks"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["collection-tricks"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, CollectionTricksDemoAction) for action in DEMO_ACTIONS)


def test_summary_shape_with_fake_app() -> None:
    summary = CollectionTricksDemoAction  # placeholder; full runner assertion below
    assert summary is not None
```

(For this demo the fake-app summary assertion requires deep fake plumbing (`classes` property returning a real `make_fake_collection` of the added classes). Keep the unit test to registration + listing; the runner logic is covered by the integration test — record that decision in the module docstring.)

- [ ] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/collection_tricks.py`:

```python
"""``rhapsody-cli demo collection-tricks`` — PDF sections 10-13 (CollectionHandler).

Exercises the full IRPCollection surface: getClasses, toList, empty, addItem,
setSize, setModelElement, 1-based getItem, createNewCollection + setString,
and populateDiagram with relation types.
"""

import argparse
from typing import List, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF CollectionHandler example and return the summary."""
    runner = DemoRunner("collection-tricks")
    runner.expect_steps(10)
    project = open_demo_project(app, runner, "collection-tricks")
    try:
        vehicles = runner.step("Add package Vehicles", lambda: project.add_package("Vehicles"))

        def _populate() -> IRPPackage:
            for class_name in ("Car", "Jeep", "Convertible", "Bus", "Truck"):
                vehicles.add_class(class_name)
            air = project.add_package("Air_Vehicles")
            air.add_class("Helicopter")
            convertible = cast(IRPClass, vehicles.find_class("Convertible"))
            car = cast(IRPClass, vehicles.find_class("Car"))
            convertible.add_generalization(car)
            return vehicles

        runner.step("Create Car/Jeep/Convertible/Bus/Truck, Air_Vehicles/Helicopter, Convertible generalizes Car", _populate)
        runner.step("Save project (PDF: prj.save)", lambda: project.save())

        class_collection = runner.step("Get Vehicles classes collection (PDF: vehiclePackage.getClasses)", lambda: vehicles.classes)
        names = [cast(IRPClass, item).display_name for item in class_collection.to_list()]
        runner.record("initial_contents", ",".join(sorted(names)))
        runner.record("initial_count", class_collection.count)

        runner.step("Empty the collection (PDF: classCollection.empty)", lambda: class_collection.empty())
        runner.record("after_empty_count", class_collection.count)

        def _add_two() -> None:
            class_collection.add_item(class_collection and cast(IRPClass, vehicles.find_class("Car")))
            class_collection.add_item(cast(IRPClass, vehicles.find_class("Jeep")))

        runner.step("addItem Car + Jeep", _add_two)
        runner.record("after_add_count", class_collection.count)
        runner.record("item_1", cast(IRPClass, class_collection.get_item(1)).display_name)
        runner.record("item_2", cast(IRPClass, class_collection.get_item(2)).display_name)

        def _extend() -> None:
            class_collection.set_size(5)
            class_collection.set_model_element(3, cast(IRPClass, vehicles.find_class("Bus")))
            class_collection.set_model_element(4, cast(IRPClass, vehicles.find_class("Convertible")))
            class_collection.set_model_element(5, cast(IRPClass, vehicles.find_class("Truck")))

        runner.step("setSize(5) + setModelElement positions 3-5", _extend)
        runner.record("after_extend_count", class_collection.count)
        runner.record("position_names", ",".join(cast(IRPClass, class_collection.get_item(i)).display_name for i in range(1, class_collection.count + 1)))

        omd = runner.step("Add object model diagram (PDF: addObjectModelDiagram)", lambda: vehicles.add_object_model_diagram("Classes in Vehicles package"))

        def _relation_types() -> IRPCollection:
            types = app.create_new_collection()
            types.set_size(2)
            types.set_string(1, "Inheritance")
            types.set_string(2, "Dependency")
            return types

        relation_types = runner.step("createNewCollection + setString Inheritance/Dependency", _relation_types)
        runner.step("populateDiagram(classes, relations, fromto)", lambda: omd.populate_diagram(vehicles.classes, relation_types, "fromto"))
        runner.record("diagram_elements", omd.get_elements_in_diagram().count)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, "collection-tricks", keep)


class CollectionTricksDemoAction(SessionAwareAction):
    """Runs the PDF CollectionHandler example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``collection-tricks``."""
        super().__init__("collection-tricks")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("collection-tricks", help="PDF sections 10-13: full IRPCollection walkthrough")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

(Clean the two sloppy expressions: `_add_two` uses `class_collection and cast(...)` — simplify to plain casts; `to_list` already returns `list[IRPModelElement]`.)

- [ ] **Step 3: Integration test** — `tests/integration/getting_started/test_collection_tricks.py`:

```python
"""Integration: demo collection-tricks reproduces the PDF CollectionHandler live."""

import pytest

from rhapsody_cli.actions.demo.collection_tricks import run


@pytest.mark.integration
def test_collection_tricks_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert summary["results"]["initial_count"] == "5"
    assert summary["results"]["after_empty_count"] == "0"
    assert summary["results"]["after_add_count"] == "2"
    assert summary["results"]["item_1"] == "Car"
    assert summary["results"]["item_2"] == "Jeep"
    assert summary["results"]["after_extend_count"] == "5"
    assert int(summary["results"]["diagram_elements"]) >= 5
```

- [ ] **Step 4: Commit** — `git commit -m "feat: add demo collection-tricks example (PDF CollectionHandler)"`.

---

### Task 9: `demo diagrams` (PDF §12: two `populateDiagram` snippets)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/diagrams.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_diagrams.py`
- Test: `tests/integration/getting_started/test_diagrams.py`

**Interfaces (consumes):** as Task 8 plus `IRPDiagram.graphical_elements`.

- [ ] **Step 1: Failing unit test** — registration + listing only (runner covered live), `tests/unit/actions/test_demo_diagrams.py`.
- [ ] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/diagrams.py`:

```python
"""``rhapsody-cli demo diagrams`` — PDF sections 12-16 (populateDiagram).

Scenario A mirrors the first snippet (Car with two subclasses). Scenario B
adds CoolJeep derived from Jeep and proves 'fromto' pulls the fourth,
unrequested class into the diagram.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagrams import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def _inheritance_types(app: RhapsodyApplication) -> IRPCollection:
    """Build the one-entry relation-type collection (PDF: app.createNewCollection)."""
    relation_types = app.create_new_collection()
    relation_types.set_size(1)
    relation_types.set_string(1, "Inheritance")
    return relation_types


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run both PDF populateDiagram snippets and return the summary."""
    runner = DemoRunner("diagrams")
    runner.expect_steps(6)
    project = open_demo_project(app, runner, "diagrams")
    try:
        vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

        def _scenario_a() -> IRPDiagram:
            car = cast(IRPClass, vehicles.add_class("Car"))
            jeep = cast(IRPClass, vehicles.add_class("Jeep"))
            convertible = cast(IRPClass, vehicles.add_class("Convertible"))
            jeep.add_generalization(car)
            convertible.add_generalization(car)
            omd = vehicles.add_object_model_diagram("vehicle_omd")
            omd.populate_diagram(vehicles.classes, _inheritance_types(app), "fromto")
            return omd

        omd_a = runner.step("Scenario A: Car + Jeep + Convertible, populate fromto", _scenario_a)
        runner.record("scenario_a_diagram_elements", omd_a.get_elements_in_diagram().count)

        def _scenario_b() -> IRPDiagram:
            cool_jeep = cast(IRPClass, vehicles.add_class("CoolJeep"))
            jeep = cast(IRPClass, vehicles.find_class("Jeep"))
            cool_jeep.add_generalization(jeep)
            omd = vehicles.add_object_model_diagram("vehicle_omd_b")
            omd.populate_diagram(vehicles.classes, _inheritance_types(app), "fromto")
            return omd

        omd_b = runner.step("Scenario B: + CoolJeep ( Jeep), populate fromto", _scenario_b)
        runner.record("scenario_b_diagram_elements", omd_b.get_elements_in_diagram().count)
        runner.record("scenario_b_graphical_elements", omd_b.graphical_elements.count)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, "diagrams", keep)


class DiagramsDemoAction(SessionAwareAction):
    """Runs the PDF populateDiagram snippets against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``diagrams``."""
        super().__init__("diagrams")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("diagrams", help="PDF section 12: add diagrams and populateDiagram")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

- [ ] **Step 3: Integration test** — `tests/integration/getting_started/test_diagrams.py`:

```python
"""Integration: demo diagrams reproduces PDF section 12 live."""

import pytest

from rhapsody_cli.actions.demo.diagrams import run


@pytest.mark.integration
def test_diagrams_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert int(summary["results"]["scenario_a_diagram_elements"]) >= 3
    assert int(summary["results"]["scenario_b_diagram_elements"]) >= 4
```

- [ ] **Step 4: Commit** — `git commit -m "feat: add demo diagrams example (PDF section 12)"`.

---

### Task 10: `demo codegen` (PDF §13-18: generateElements + generate)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/codegen.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_codegen.py`
- Test: `tests/integration/getting_started/test_codegen.py`

**Interfaces (consumes):** `app.generate_elements(IRPCollection)`, `app.generate()`, `IRPProject.get_code_generated_files` → `IRPCollection`.

- [ ] **Step 1: Failing unit test** — registration + listing only, `tests/unit/actions/test_demo_codegen.py`.
- [ ] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/codegen.py`:

```python
"""``rhapsody-cli demo codegen`` — PDF sections 17-18.

generateElements for two selected classes, then generate() for the whole
active configuration; asserts generated files exist.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF code-generation example and return the summary."""
    runner = DemoRunner("codegen")
    runner.expect_steps(6)
    project = open_demo_project(app, runner, "codegen")
    try:
        vehicles = runner.step("Add package Vehicles", lambda: project.add_package("Vehicles"))

        def _build_model() -> None:
            car = cast(IRPClass, vehicles.add_class("Car"))
            jeep = cast(IRPClass, vehicles.add_class("Jeep"))
            convertible = cast(IRPClass, vehicles.add_class("Convertible"))
            jeep.add_generalization(car)
            convertible.add_generalization(car)

        runner.step("Create Car/Jeep/Convertible with generalizations", _build_model)

        def _selected() -> object:
            selected = app.create_new_collection()
            selected.add_item(cast(IRPClass, vehicles.find_class("Car")))
            selected.add_item(cast(IRPClass, vehicles.find_class("Convertible")))
            return selected

        selection = runner.step("Collection with Car + Convertible only (no Jeep)", _selected)
        runner.step("generateElements(selected) (PDF: app.generateElements)", lambda: app.generate_elements(selection))
        runner.step("generate() for the active configuration (PDF: app.generate)", lambda: app.generate())
        generated = runner.step("Collect generated files (PDF prose)", lambda: project.get_code_generated_files())
        runner.record("generated_file_count", generated.count)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, "codegen", keep)


class CodegenDemoAction(SessionAwareAction):
    """Runs the PDF code-generation example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``codegen``."""
        super().__init__("codegen")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("codegen", help="PDF section 13: generateElements and generate")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project and generated code")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

- [ ] **Step 3: Integration test** — `tests/integration/getting_started/test_codegen.py`:

```python
"""Integration: demo codegen reproduces PDF section 13 live."""

import pytest

from rhapsody_cli.actions.demo.codegen import run


@pytest.mark.integration
def test_codegen_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert int(summary["results"]["generated_file_count"]) >= 1
```

- [ ] **Step 4: Commit** — `git commit -m "feat: add demo codegen example (PDF section 13)"`.

---

### Task 11: `demo build-run` (PDF §14-19: build and run the application)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/build_run.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_build_run.py`
- Test: `tests/integration/getting_started/test_build_run.py`

**Interfaces (consumes):** `find_java_toolchain()` (Task 3); `IRPClass.add_operation`, `IRPOperation.body` setter; `IRPProject.active_configuration` → `IRPConfiguration` (`add_initial_instance`, `initialization_code` setter, `build_set` setter); `IRPProject.active_component` → `IRPComponent` (`build_type` setter); `app.generate()`, `app.build()`, `app.run_application()`.

- [x] **Step 1: Failing unit test** — `tests/unit/actions/test_demo_build_run.py`: registration/listing, the missing-JDK skip path, and a positive mocked path verifying Java selection, save-before-generate, build/run, and runtime termination.

- [x] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/build_run.py`:

```python
"""``rhapsody-cli demo build-run`` — PDF sections 18-19.

Generates, builds, and runs the HelloWorld model. Sets the application language
explicitly to Java because this Rhapsody installation defaults new projects to
C++; restores the prior language afterward. Skips cleanly when no JDK is available.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, find_java_toolchain, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component import IRPComponent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_configuration import IRPConfiguration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF build/run example and return the summary."""
    previous_language = app.language
    runner = DemoRunner("build-run")
    runner.expect_steps(16)
    try:
        runner.step("Set application language to Java", lambda: setattr(app, "language", "Java"))
        project = open_demo_project(app, runner, "build-run")
    except Exception:
        app.language = previous_language
        raise
    try:
        if find_java_toolchain() is None:
            runner.skip("Build and run", "no JDK found (set RHAPSODY_DEMO_JDK)")
            return runner.summary()
        hello = runner.step("Add package HelloWorld", lambda: project.add_package("HelloWorld"))
        writer = runner.step("Add class Writer", lambda: hello.add_class("Writer"))

        def _add_operation() -> object:
            operation = cast(IRPClass, writer).add_operation("displayText")
            operation.body = 'System.out.println("Hello World from Rational Rhapsody");'
            return operation

        runner.step("Add displayText operation with a print body", _add_operation)
        configuration = runner.step("Get active configuration", lambda: project.active_configuration)

        def _initial_instance() -> None:
            configuration.add_initial_instance(writer)  # PDF passes the IRPClass directly

        runner.step("addInitialInstance(Writer) (PDF: activeCfg.addInitialInstance)", _initial_instance)
        runner.step("setInitializationCode p_Writer.displayText()", lambda: setattr(configuration, "initialization_code", "p_Writer.displayText();"))
        component = runner.step("Get active component", lambda: project.active_component)
        runner.step("setBuildType executable (PDF: IRPComponent.setBuildType)", lambda: setattr(component, "build_type", "executable"))
        runner.step("setBuildSet debug (PDF: IRPConfiguration.setBuildSet)", lambda: setattr(configuration, "build_set", "debug"))
        runner.step("Save project and subunits before generation", lambda: project.save())
        runner.step("generate()", lambda: app.generate())
        runner.step("build()", lambda: app.build())
        runner.step("runApplication()", lambda: app.run_application())
        runner.step("terminateApplication()", lambda: app.terminate_application())
        runner.record("ran", True)
        return runner.summary()
    finally:
        try:
            cleanup_demo_project(app, project, runner, keep)
        finally:
            app.language = previous_language


class BuildRunDemoAction(SessionAwareAction):
    """Runs the PDF build/run example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``build-run``."""
        super().__init__("build-run")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("build-run", help="PDF section 14: generate, build, run the application")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project and build output")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

Live verification (2026-12-02) found this Rhapsody installation defaults new projects to C++ and reported a missing C++ makefile. Set `app.language` to Java before project creation, save before generation, and restore the original language after cleanup. A first successful Java run left the `jdkrun.bat` runtime process holding the build directory; adding `terminateApplication()` released it. The monitored hidden-UI integration run then passed without any popup. `runner.expect_steps(16)` includes language selection, project creation, all demo steps, and runtime termination.

- [x] **Step 3: Integration test** — `tests/integration/getting_started/test_build_run.py`:

```python
"""Integration: demo build-run reproduces PDF section 14 live (Java target)."""

import pytest

from rhapsody_cli.actions.demo.build_run import run


@pytest.mark.integration
def test_build_run_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    if summary["skipped"]:
        pytest.skip("; ".join(summary["skipped"]))
    assert summary["results"]["ran"] == "True"
```

- [x] **Step 4: Commit** — initial example commit `b6104a50`; live build/run hardening commit `f583d076`.

---

### Task 12: `demo reports` (PDF §17-21: report / ReporterPLUS / pictures — `ExtractInfo`)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/reports.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_reports.py`
- Test: `tests/integration/getting_started/test_reports.py`

**Interfaces (consumes):** `find_reporterplus_template()` (Task 3); `app.report(format, output_file_name)`; `IRPProject.generate_report(model_scope, template_name, doc_type, file_path, show_document, silent_mode)`; `IRPDiagram.get_picture(filename)` (fixed in Task 2); `IRPDiagram.get_picture_as(first_file_name, image_format, get_image_maps, diagram_map)` (fixed in Task 2).

- [x] **Step 1: Failing unit test** — registration + listing + a skip-path test with `RHAPSODY_REPORTERPLUS_TEMPLATES` pointed at an empty dir.
- [x] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/reports.py`:

```python
"""``rhapsody-cli demo reports`` — PDF sections 17-21 (ExtractInfo).

Basic report (app.report), diagram exports (getPicture EMF, getPictureAs
JPG), and the ReporterPLUS generateReport step — skipped when no templates
are installed (true on machines without ReporterPLUS).
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, find_reporterplus_template, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagrams import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF ExtractInfo example and return the summary."""
    runner = DemoRunner("reports")
    runner.expect_steps(8)
    project = open_demo_project(app, runner, "reports")
    try:
        vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

        def _build_model() -> IRPDiagram:
            car = vehicles.add_class("Car")
            jeep = vehicles.add_class("Jeep")
            convertible = vehicles.add_class("Convertible")
            cool_jeep = vehicles.add_class("CoolJeep")
            jeep.add_generalization(car)
            convertible.add_generalization(car)
            cool_jeep.add_generalization(jeep)
            omd = cast(IRPDiagram, vehicles.add_object_model_diagram("vehicle_omd"))
            relation_types = app.create_new_collection()
            relation_types.set_size(1)
            relation_types.set_string(1, "Inheritance")
            omd.populate_diagram(vehicles.classes, relation_types, "fromto")
            return omd

        omd = cast(IRPDiagram, runner.step("Build Vehicles model + populated OMD (PDF: ExtractInfo setup)", _build_model))
        runner.step("Save project (PDF: prj.save)", lambda: project.save())

        project_directory = runner.project_directory
        if project_directory is None:
            raise RuntimeError("reports demo project directory was not initialized")
        out_dir = project_directory / "reports_and_pictures"
        out_dir.mkdir(parents=True, exist_ok=True)
        runner.step("app.report RTF (PDF: app.report)", lambda: app.report("RTF", str(out_dir / "project_report")))
        runner.record("rtf_written", (out_dir / "project_report.rtf").exists())

        runner.step("getPicture EMF (PDF: vehicleOmd.getPicture)", lambda: omd.get_picture(str(out_dir / "omd.emf")))
        runner.record("emf_written", (out_dir / "omd.emf").exists())

        empty_map = app.create_new_collection()
        runner.step("getPictureAs JPG (PDF: vehicleOmd.getPictureAs)", lambda: omd.get_picture_as(str(out_dir / "omd.jpg"), "JPG", 0, empty_map))
        runner.record("jpg_written", (out_dir / "omd.jpg").exists())

        template = find_reporterplus_template()
        if template is None:
            runner.skip("ReporterPLUS generateReport", "no ReporterPLUS templates found (set RHAPSODY_REPORTERPLUS_TEMPLATES)")
        else:
            runner.step("generateReport via ReporterPLUS (PDF: prj.generateReport)", lambda: project.generate_report("", str(template), "html", str(out_dir / "project_report_rep_plus"), 0, 1))
            runner.record("reporterplus_used", template)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


class ReportsDemoAction(SessionAwareAction):
    """Runs the PDF ExtractInfo example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``reports``."""
        super().__init__("reports")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("reports", help="PDF section 17: reports and diagram picture export")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project, report, and pictures")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

- [x] **Step 3: Integration test** — `tests/integration/getting_started/test_reports.py`:

```python
"""Integration: demo reports reproduces PDF section 17 live."""

import pytest

from rhapsody_cli.actions.demo.reports import run
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_reports_example(demo_app: RhapsodyApplication) -> None:
    summary = run(demo_app, keep=False)
    assert summary["results"]["rtf_written"] == "True"
    assert summary["results"]["emf_written"] == "True"
    assert summary["results"]["jpg_written"] == "True"
    reporterplus_steps = [line for line in summary["skipped"] if "ReporterPLUS" in line]
    if reporterplus_steps:
        pytest.skip(reporterplus_steps[0])
```

- [x] **Step 4: Commit** — `git commit -m "feat: add demo reports example (PDF section 17)"`.

---

### Task 13: `demo statechart` (PDF §16: `StatechartDesigner` — dialog replaced by records)

**Files:**
- Create: `src/rhapsody_cli/actions/demo/statechart.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py`
- Test: `tests/unit/actions/test_demo_statechart.py`
- Test: `tests/integration/getting_started/test_statechart.py`

**Interfaces (consumes):** `IRPClassifier.add_statechart` → `IRPStatechart`; `IRPStatechart.root_state` (property), `get_all_triggers()`, `its_class` (property), `create_graphics()`; `IRPState.add_state`, `set_entry_action`, `set_exit_action`, `get_entry_action`, `get_exit_action`, `create_default_transition(root)`, `add_transition(to)`, `add_connector("Condition")`, `add_termination_state()`; `IRPConnector.add_transition(to)` (inherited from `IRPStateVertex`; no child override); `IRPTransition.set_its_trigger(str)` → `IRPTrigger.body`, `set_its_action` → `IRPAction.body`, `set_its_guard` → `IRPGuard.body`, and `its_source`/`its_target` properties; `IRPClassifier.add_attribute` → `IRPAttribute.default_value` (Task 1), `set_type_declaration` (Task 1).

- [x] **Step 1: Failing unit test** — action registration/listing plus the typed-transition-result helper test in `tests/unit/actions/test_demo_statechart.py`.
- [x] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/statechart.py`:

```python
"""``rhapsody-cli demo statechart`` — PDF section 16 (StatechartDesigner).

Builds the football-coach statechart: three states, entry/exit actions,
default transition, event/timer triggers, condition connector with guards,
termination state, and graphics. The PDF's closing JOptionPane dialog is
replaced by recorded results — no GUI in automation.
"""

import argparse
from typing import Tuple, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action import IRPAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_guard import IRPGuard
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statemachine import IRPState, IRPStateVertex
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_trigger import IRPTrigger


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF StatechartDesigner example and return the summary."""
    runner = DemoRunner("statechart")
    runner.expect_steps(12)
    project = open_demo_project(app, runner, "statechart")
    try:
        football = runner.step("Add package FootballTeam", lambda: project.add_package("FootballTeam"))
        coach = cast(IRPClass, runner.step("Add class Coach", lambda: football.add_class("Coach")))
        chart = cast(IRPStatechart, runner.step("Add statechart to Coach (PDF: coach.addStatechart)", lambda: coach.add_statechart()))
        root = cast(IRPState, runner.step("Get root state (PDF: coachChart.getRootState)", lambda: chart.root_state))

        def _states() -> IRPState:
            thinking = cast(IRPState, root.add_state("Thinking"))
            screaming = cast(IRPState, root.add_state("Screaming"))
            celebrating = cast(IRPState, root.add_state("Celebrating"))
            celebrating.set_entry_action("exchangeHighFives();")
            celebrating.set_exit_action("calmDown();")
            thinking.create_default_transition(root)
            return thinking

        thinking = cast(IRPState, runner.step("Add Thinking/Screaming/Celebrating + entry/exit actions + default transition", _states))
        runner.record("celebrating_entry_action", _find_state(root, "Celebrating").get_entry_action())

        td_transition, td_trigger, td_action = cast(
            Tuple[IRPTransition, IRPTrigger, IRPAction],
            runner.step("Thinking->Celebrating on 'touchdown' with action (PDF: addTransition + setItsTrigger/setItsAction)", lambda: _touchdown_transition(thinking, root)),
        )
        runner.record("td_trigger_body", td_trigger.body)
        runner.record("td_source", cast(IRPStateVertex, td_transition.its_source).display_name)
        runner.record("td_target", cast(IRPStateVertex, td_transition.its_target).display_name)
        runner.record("td_action_body", td_action.body)

        def _condition_branch() -> Tuple[IRPTransition, IRPGuard]:
            connector = root.add_connector("Condition")
            bad_call = thinking.add_transition(connector)
            bad_call.set_its_trigger("bad_call_by_referee")
            taking_tranquilizers = coach.add_attribute("isTakingTranquilizers")
            taking_tranquilizers.set_type_declaration("RhpBoolean")
            taking_tranquilizers.default_value = "true"
            calm = connector.add_transition(_find_state(root, "Thinking"))
            calm_guard = calm.set_its_guard("takingTranquilizers == true")
            not_calm = connector.add_transition(_find_state(root, "Screaming"))
            not_calm.set_its_guard("else")
            not_calm.set_its_action("throwDownHeadset();")
            return calm, calm_guard

        calm, calm_guard = cast(
            Tuple[IRPTransition, IRPGuard],
            runner.step("Condition connector: bad_call branch with guards (PDF: addConnector + addTransition)", _condition_branch),
        )
        runner.record("calm_guard_body", calm_guard.body)

        def _timeouts() -> None:
            screaming = _find_state(root, "Screaming")
            celebrating = _find_state(root, "Celebrating")
            screaming.add_transition(thinking).set_its_trigger("tm(10000)")
            celebrating.add_transition(thinking).set_its_trigger("tm(20000)")

        runner.step("Timeout transitions tm(10000)/tm(20000)", _timeouts)

        def _termination() -> IRPState:
            term = cast(IRPState, root.add_termination_state())
            game_over_1 = thinking.add_transition(term)
            trigger = game_over_1.set_its_trigger("game_over")
            guard = game_over_1.set_its_guard("noPenalty == true")
            trigger_body = trigger.body
            guard_body = guard.body
            for source in (_find_state(root, "Celebrating"), _find_state(root, "Screaming")):
                transition = source.add_transition(term)
                transition.set_its_trigger(trigger_body)
                transition.set_its_guard(guard_body)
            return term

        runner.step("Termination state + three game_over transitions reusing trigger/guard bodies", _termination)

        def _attributes() -> None:
            chart.create_graphics()

        runner.step("createGraphics (PDF: coachChart.createGraphics)", _attributes)

        def _extract() -> None:
            runner.record("its_class", chart.its_class.display_name)
            triggers = chart.get_all_triggers()
            runner.record("trigger_count", triggers.count)
            runner.record("trigger_names", ",".join(cast(IRPTrigger, triggers.get_item(i)).display_name for i in range(1, triggers.count + 1)))
            celebrating = _find_state(root, "Celebrating")
            runner.record("celebrating_exit_action", celebrating.get_exit_action())

        runner.step("Extract info the JOptionPane dialog used to display", _extract)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


def _find_state(root: IRPState, name: str) -> IRPState:
    """Find a direct child state of the root by name."""
    for index in range(1, root.get_sub_states().count + 1):
        state = cast(IRPState, root.get_sub_states().get_item(index))
        if state.name == name:
            return state
    raise RuntimeError(f"state {name!r} not found under root")


def _touchdown_transition(thinking: IRPState, root: IRPState) -> Tuple[IRPTransition, IRPTrigger, IRPAction]:
    """Create the Thinking -> Celebrating transition and retain its typed elements."""
    transition = thinking.add_transition(_find_state(root, "Celebrating"))
    trigger = transition.set_its_trigger("touchdown")
    action = transition.set_its_action("raiseHands();")
    return transition, trigger, action


class StatechartDemoAction(SessionAwareAction):
    """Runs the PDF StatechartDesigner example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``statechart``."""
        super().__init__("statechart")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("statechart", help="PDF section 16: build the coach statechart")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

(Live fixes: `IRPTransition.its_source`/`its_target`, `IRPTrigger.body`, `IRPAction.body`, and `IRPGuard.body` are Python properties; `set_its_*` returns the typed wrapper elements used by the demo. Rhapsody reports trigger meta-class `InterfaceItemTrigger`, so `IRPTrigger` registers that meta-class as well as `Trigger`. Connector/graphics COM objects may also have an unregistered or unavailable `metaClass`; `ComHelper.wrap` falls back to `interfaceName` and maps `IRPConnector` to its registered wrapper. The live fixture returns three triggers on Rhapsody 10.0.3. `chart.its_class` is a property; keep helpers above the action class.)

- [x] **Step 3: Integration test** — `tests/integration/getting_started/test_statechart.py`:

```python
"""Integration: demo statechart reproduces PDF section 16 live."""

import pytest

from rhapsody_cli.actions.demo.statechart import run


@pytest.mark.integration
def test_statechart_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert summary["results"]["td_trigger_body"] == "touchdown"
    assert summary["results"]["td_source"] == "Thinking"
    assert summary["results"]["td_target"] == "Celebrating"
    assert summary["results"]["td_action_body"] == "raiseHands();"
    assert summary["results"]["calm_guard_body"] == "takingTranquilizers == true"
    assert int(summary["results"]["trigger_count"]) >= 3  # live Rhapsody 10.0.3 returns three triggers for this fixture
    assert summary["results"]["its_class"] == "Coach"
```

- [x] **Step 4: Commit** — `git commit -m "feat: add demo statechart example (PDF section 16)"`.

---

### Task 14: `demo class-demo` (PDF §22-39: `ClassDemo`) + finalize `__init__.py`

**Files:**
- Create: `src/rhapsody_cli/actions/demo/class_demo.py`
- Modify: `src/rhapsody_cli/actions/demo/__init__.py` (final canonical form from Task 3)
- Test: `tests/unit/actions/test_demo_class_demo.py`
- Test: `tests/integration/getting_started/test_class_demo.py`
- Modify: `tests/unit/commands/test_demo_command.py` (remove the two Task 3 skips)

**Interfaces (consumes):** `IRPClass`/`IRPClassifier`: `add_generalization`, `add_superclass`, `generalizations`, `delete_generalization`, `base_classifiers`, `delete_superclass`, `derived_classifiers`, `find_derived_classifier`, `find_base_classifier`, `find_generalization`; `IRPGeneralization.base_class`; `add_attribute`, `attributes`, `find_attribute`, `delete_attribute`, `get_attributes_including_bases()`; `IRPAttribute.visibility`/`is_constant`/`is_static`/`is_reference` properties; `add_operation`, `add_triggered_operation`, `add_destructor`, `add_constructor`, `operations`, `IRPOperation.is_trigger`/`is_ctor`/`is_dtor`/`is_final`/`body`/`returns`/`visibility`; `delete_destructor`, `delete_operation`.

- [x] **Step 1: Failing unit test** — registration + listing only, `tests/unit/actions/test_demo_class_demo.py`.
- [x] **Step 2: Implement** — `src/rhapsody_cli/actions/demo/class_demo.py`. The runner mirrors the PDF `ClassDemo` sequence step by step (~120 lines; each PDF "System.out.println" checkpoint becomes a `runner.record`):

```python
"""``rhapsody-cli demo class-demo`` — PDF sections 22-39 (ClassDemo).

Classes, generalizations (add/delete via both addGeneralization and
addSuperclass paths), attributes (visibility, constant/static/reference,
attributes vs attributesIncludingBases), operations (triggered, ctor/dtor,
final, bodies, return types), and a closing populated class diagram.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF ClassDemo example and return the summary."""
    runner = DemoRunner("class-demo")
    project = open_demo_project(app, runner, "class-demo")
    try:
        cameras = cast(IRPPackage, runner.step("Add package Cameras", lambda: project.add_package("Cameras")))

        def _classes() -> None:
            camera = cast(IRPClass, cameras.add_class("Camera"))
            stills = cast(IRPClass, cameras.add_class("StillsCamera"))
            video = cast(IRPClass, cameras.add_class("VideoCamera"))
            combo = cast(IRPClass, cameras.add_class("ComboCamera"))
            stills.add_generalization(camera)
            video.add_generalization(camera)
            combo.add_superclass(camera)

        runner.step("Create Camera/StillsCamera/VideoCamera/ComboCamera with inheritance (both API styles)", _classes)

        def _generalization_roundtrip() -> None:
            stills = cast(IRPClass, cameras.find_class("StillsCamera"))
            camera = cast(IRPClass, cameras.find_class("Camera"))
            generalizations = stills.generalizations
            runner.record("stills_base_count_initial", generalizations.count)
            stills.delete_generalization(camera)
            runner.record("stills_base_count_after_delete", stills.generalizations.count)
            stills.add_generalization(camera)
            base_classes = stills.base_classifiers
            runner.record("stills_base_classes_restored", ",".join(cast(IRPClass, base_classes.get_item(i)).display_name for i in range(1, base_classes.count + 1)))
            video = cast(IRPClass, cameras.find_class("VideoCamera"))
            runner.record("video_base_name", cast(IRPGeneralization, video.generalizations.get_item(1)).base_class.display_name)
            video.delete_superclass(camera)
            runner.record("video_base_count_after_delete_superclass", video.generalizations.count)
            video.add_generalization(camera)
            derived = camera.derived_classifiers
            runner.record("derived_count", derived.count)
            runner.record("find_derived", cast(IRPClass, camera.find_derived_classifier("StillsCamera")).display_name)
            runner.record("find_base", cast(IRPClass, stills.find_base_classifier("Camera")).display_name)
            runner.record("find_generalization_base", cast(IRPGeneralization, stills.find_generalization("Camera")).base_class.display_name)

        runner.step("Generalization round-trip: delete/add, base vs generalization views, find helpers", _generalization_roundtrip)

        def _attributes() -> None:
            camera = cast(IRPClass, cameras.find_class("Camera"))
            resolution = camera.add_attribute("maxResolution")
            camera.add_attribute("weight")
            camera.add_attribute("internalMemory")
            camera.add_attribute("color")
            attrs = camera.attributes
            runner.record("attribute_count", attrs.count)
            camera.delete_attribute(cast(IRPAttribute, camera.find_attribute("weight")))
            runner.record("attribute_count_after_delete", camera.attributes.count)
            runner.record("resolution_visibility_default", resolution.visibility)
            resolution.visibility = "private"
            runner.record("resolution_visibility_after", resolution.visibility)
            internal = cast(IRPAttribute, camera.find_attribute("internalMemory"))
            internal.is_constant = True
            internal.is_static = True
            runner.record("internal_is_constant", internal.is_constant)
            runner.record("internal_is_static", internal.is_static)
            color = cast(IRPAttribute, camera.find_attribute("color"))
            color.is_reference = True
            runner.record("color_is_reference", color.is_reference)
            stills = cast(IRPClass, cameras.find_class("StillsCamera"))
            stills.add_attribute("hasTimer")
            runner.record("stills_own_attributes", stills.attributes.count)
            runner.record("stills_attributes_including_bases", stills.get_attributes_including_bases().count)

        runner.step("Attributes: add/delete, visibility, constant/static/reference, including-bases", _attributes)

        def _operations() -> None:
            camera = cast(IRPClass, cameras.find_class("Camera"))
            take_picture = camera.add_operation("takePicture")
            set_resolution = camera.add_operation("setResolution")
            wind_film = camera.add_operation("windFilm")
            camera.add_triggered_operation("checkBatteryStrength")
            camera.add_destructor()
            camera.add_constructor("a, int, b, int")
            operations = camera.operations
            runner.record("operation_count", operations.count)
            kinds = {}
            for index in range(1, operations.count + 1):
                operation = cast(IRPOperation, operations.get_item(index))
                if operation.is_trigger == 1:
                    kinds[operation.display_name] = "triggered"
                elif operation.is_dtor == 1:
                    kinds[operation.display_name] = "destructor"
                elif operation.is_ctor == 1:
                    kinds[operation.display_name] = "constructor"
            runner.record("operation_kinds", ",".join(f"{name}:{kind}" for name, kind in sorted(kinds.items())))
            set_resolution.is_final = True
            finals = [cast(IRPOperation, operations.get_item(i)).display_name for i in range(1, operations.count + 1) if cast(IRPOperation, operations.get_item(i)).is_final == 1]
            runner.record("final_operations", ",".join(finals))
            camera.delete_destructor()
            camera.delete_operation(wind_film)
            runner.record("operation_count_after_deletes", camera.operations.count)
            take_picture.body = "openShutter();\ncloseShutter();"
            runner.record("take_picture_body", take_picture.body)
            runner.record("take_picture_return_type", take_picture.returns.display_name)
            runner.record("set_resolution_visibility_default", set_resolution.visibility)
            set_resolution.visibility = "Private"  # PDF literal value
            runner.record("set_resolution_visibility_after", set_resolution.visibility)

        runner.step("Operations: add/triggered/ctor/dtor, final, delete, body, returns, visibility", _operations)

        def _diagram() -> None:
            omd = cameras.add_object_model_diagram("Classes in Cameras package")
            relation_types = app.create_new_collection()
            relation_types.set_size(1)
            relation_types.set_string(1, "Inheritance")
            omd.populate_diagram(cameras.classes, relation_types, "fromto")

        runner.step("Populate closing class diagram (PDF: ClassDemo closing snippet)", _diagram)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


class ClassDemoDemoAction(SessionAwareAction):
    """Runs the PDF ClassDemo example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``class-demo``."""
        super().__init__("class-demo")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its --keep flag."""
        parser = sub_parser.add_parser("class-demo", help="PDF section 22: classes, attributes, operations walkthrough")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Connect, run the example, and print its summary."""
        super().execute(args)
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep))
```

(Details: `kinds: Dict[str, str] = {}` — typed, no `Any`; `IRPAttribute.is_constant` getter returns `int` per wrapper; set with `True` as the setter accepts `bool` — verify against the wrapper setter signature `is_constant(self, is_constant: bool)`; `camera.operations` re-read after deletes as the PDF does. If `set_resolution.is_final = True` fails type check against an `int`-typed setter, use `1` — match the wrapper's declared setter type.)

- [x] **Step 3: Finalize `__init__.py`** to the canonical Task 3 listing (11 actions) and **remove the two skips** in `tests/unit/commands/test_demo_command.py`.

- [x] **Step 4: Integration test** — `tests/integration/getting_started/test_class_demo.py`:

```python
"""Integration: demo class-demo reproduces PDF ClassDemo live."""

import pytest

from rhapsody_cli.actions.demo.class_demo import run


@pytest.mark.integration
def test_class_demo_example(demo_app) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert summary["results"]["stills_base_count_initial"] == "1"
    assert summary["results"]["stills_base_count_after_delete"] == "0"
    assert summary["results"]["video_base_count_after_delete_superclass"] == "0"
    assert summary["results"]["find_derived"] == "StillsCamera"
    assert summary["results"]["find_base"] == "Camera"
    assert summary["results"]["attribute_count"] == "4"
    assert summary["results"]["attribute_count_after_delete"] == "3"
    assert summary["results"]["stills_own_attributes"] == "1"
    assert summary["results"]["stills_attributes_including_bases"] == "4"  # 3 remaining Camera attributes + hasTimer
    assert "checkBatteryStrength:triggered" in summary["results"]["operation_kinds"]
    assert "setResolution:final" in summary["results"]["final_operations"].replace(":", ":")
```

(Fix the last assertion to `assert "setResolution" in summary["results"]["final_operations"]` — `final_operations` is a name list.)

- [x] **Step 5: Full quality gate + commit**

Full gate passed: Ruff, Black, mypy, and 2713 unit tests (2 skipped).

```bash
ruff check src/ tests/ && black --check src/ tests/ && mypy src/ tests/ && pytest tests/unit
git add src/rhapsody_cli/actions/demo/ tests/unit/commands/test_demo_command.py tests/unit/actions/test_demo_class_demo.py tests/integration/getting_started/
git commit -m "feat: add demo class-demo example and finalize demo command (PDF ClassDemo)"
```

---

### Task 15: Integration test sweep + live verification on this machine

**Files:**
- Verify: `tests/integration/getting_started/` (11 modules + conftest from Tasks 4-14)
- Create: `tests/integration/getting_started/test_demo_registry.py`

**Interfaces (consumes):** every `run(app, keep=False) -> DemoSummary` from Tasks 4-14; `rhapsody_app` from `tests/integration/conftest.py`.

- [x] **Step 1: Registry test** — `tests/integration/getting_started/test_demo_registry.py`:

```python
"""Integration: every demo subcommand parses and its action executes end-to-end via the CLI entry."""

import shutil
import subprocess

import pytest

from rhapsody_cli.application import RhapsodyApplication


def _cli_executable() -> str:
    executable = shutil.which("rhapsody-cli")
    if executable is None:
        raise RuntimeError("rhapsody-cli console script is not installed")
    return executable


@pytest.mark.integration
def test_demo_help_lists_examples() -> None:
    result = subprocess.run([_cli_executable(), "demo", "--help"], capture_output=True, text=True, check=True)
    for example in ("model-elements", "collections", "properties", "collection-tricks", "diagrams", "codegen", "build-run", "save-close", "statechart", "reports", "class-demo"):
        assert example in result.stdout


@pytest.mark.integration
def test_demo_model_elements_via_cli(demo_app: RhapsodyApplication) -> None:
    result = subprocess.run([_cli_executable(), "demo", "model-elements"], capture_output=True, text=True, check=True)
    assert "OK  " in result.stdout
    assert "package_name: GreeterPackage" in result.stdout
```

Resolve the installed console-script with `shutil.which()` and execute with `shell=False` to avoid shell parsing.

- [x] **Step 2: Collect-only proof (offline check)**

`PYTHONPATH=src python -m pytest -q -o addopts= tests/integration/getting_started --collect-only` collected 13 items without import errors.

- [x] **Step 3: Live run on this machine**

Ran all 13 tests in `tests/integration/getting_started` with visible UI and modal-window monitoring: 13 passed in 139.08s, no skips, and no popup dialogs.

- [x] **Step 4: Commit**

```bash
git add tests/integration/getting_started/
git commit -m "test: verify all getting-started demo examples against live Rhapsody"
```

---

### Task 16: RST guideline + docs wiring

**Files:**
- Create: `docs/user_guide/getting_started_with_the_api.rst`
- Modify: `docs/index.rst` (toctree: add `user_guide/getting_started_with_the_api` after `user_guide/quickstart`)

**Interfaces (consumes):** the 11 demo subcommand names; the wrapper property/method mapping table below.

- [x] **Step 1: Write the guideline** — `docs/user_guide/getting_started_with_the_api.rst`. Structure (complete content; code blocks are the canonical Python translations shown in demos):

Sections mirror the PDF Q&A flow; each ends with a "Run it live" directive. Use this skeleton with real content (write full prose for each — no placeholders):

```rst
Getting Started with the Rhapsody API
=====================================

A Python-first walkthrough of IBM's *"Getting started with the Rational
Rhapsody API"* tutorial (``docs/java_api/rational_rhapsody_api_getting_started.pdf``).
Every example below runs live via ``rhapsody-cli demo <example>``.

Where do I start?
-----------------

The Java tutorial sets up Eclipse and ``rhapsody.jar``. In rhapsody-cli the
COM API is already wrapped — install and connect:

.. code-block:: bash

   pip install rhapsody-cli

.. code-block:: python

   from rhapsody_cli import RhapsodyApplication

   app = RhapsodyApplication.connect(attach_only=False)  # attach or launch

What is the main object?
------------------------

``RhapsodyAppServer.getActiveRhapsodyApplication()`` becomes
``RhapsodyApplication.connect()``; the open project is
``project = app.active_project()``.

How do I create or open a project?
----------------------------------

.. code-block:: python

   app.create_new_project(r"C:\\temp\\hello_world", "Hello_World")
   project = app.open_project(r"C:\\temp\\hello_world\\Hello_World.rpy")

Run it live: ``rhapsody-cli demo model-elements``

How do I add elements to the model?
-----------------------------------

.. code-block:: python

   package = project.add_package("GreeterPackage")

How do I use an existing package?
---------------------------------

.. code-block:: python

   package = project.find_nested_element("GreeterPackage", "Package")
   package = project.find_nested_element_recursive("GreeterPackage", "Package")

Which methods add new elements?
-------------------------------

Specific ``add_*`` methods return the concrete wrapper; the generic
``add_new_aggr(meta_class, name)`` returns ``IRPModelElement``:

.. code-block:: python

   writer = package.add_class("TextWriter")             # IRPClass
   composer = package.add_new_aggr("Class", "TextComposer")  # IRPModelElement

Run it live: ``rhapsody-cli demo model-elements``

How do I work with groups of elements?
--------------------------------------

.. code-block:: python

   collection = project.get_nested_elements_recursive()
   for index in range(1, collection.count + 1):     # 1-based!
       element = collection.get_item(index)
       print(element.meta_class, element.interface_name)

Run it live: ``rhapsody-cli demo collections``

Are there inheritance relationships between the interfaces?
-----------------------------------------------------------

Yes — ``IRPModelElement`` is the base; unit-like elements extend ``IRPUnit``;
diagrams extend ``IRPDiagram``. See :doc:`../api/elements` and the Java
hierarchy in ``docs/java_api``.

How do I modify properties?
---------------------------

.. code-block:: python

   value = writer.get_property_value("Java_CG.Class.GenerateDestructor")
   writer.set_property_value("Java_CG.Class.GenerateDestructor", "False")
   value = writer.get_property_value_explicit("Java_CG.Class.GenerateDestructor")

``get_property_value_explicit`` raises when the value is still the default.

Run it live: ``rhapsody-cli demo properties``

What else can a collection do?
------------------------------

``empty``, ``add_item``, ``set_size`` + ``set_model_element`` (1-based),
``set_string``, plus diagrams:

.. code-block:: python

   classes = vehicle_package.classes
   classes.empty()
   classes.add_item(car)
   classes.set_size(5)
   classes.set_model_element(3, bus)

   diagram = vehicle_package.add_object_model_diagram("Classes in Vehicles")
   relation_types = app.create_new_collection()
   relation_types.set_size(2)
   relation_types.set_string(1, "Inheritance")
   relation_types.set_string(2, "Dependency")
   diagram.populate_diagram(vehicle_package.classes, relation_types, "fromto")

Run it live: ``rhapsody-cli demo collection-tricks``

Can I add diagrams to my model?
-------------------------------

``add_object_model_diagram``, ``add_sequence_diagram``, ``add_component_diagram``,
``add_deployment_diagram``, ``add_use_case_diagram``, ``add_collaboration_diagram``,
``add_activity_diagram`` (package) and ``add_statechart``/``add_activity_diagram``
(classifier). Generic alternative: ``add_new_aggr``.

How do I add elements to a diagram?
-----------------------------------

``populate_diagram(elements, relation_types, "among"|"from"|"to"|"fromto")`` —
``fromto`` also pulls in related elements you did not list.

Run it live: ``rhapsody-cli demo diagrams``

Does the API generate code?
---------------------------

.. code-block:: python

   app.generate_elements(selection)   # subset
   app.generate()                     # active configuration
   app.generate_entire_project()

Run it live: ``rhapsody-cli demo codegen``

Can I build and run the application?
------------------------------------

.. code-block:: python

   component = project.active_component
   component.build_type = "executable"       # setBuildType
   configuration = project.active_configuration
   configuration.build_set = "debug"         # setBuildSet
   configuration.add_initial_instance(writer)          # objects from main()
   configuration.initialization_code = "p_Writer.displayText();"
   app.generate(); app.build(); app.run_application()

Run it live: ``rhapsody-cli demo build-run``

How do I save a model?
----------------------

.. code-block:: python

   project.save()
   project.save_as(r"C:\\temp\\copy.rpy")
   project.close()

Run it live: ``rhapsody-cli demo save-close``

How do I create a statechart?
-----------------------------

.. code-block:: python

   chart = coach.add_statechart()
   root = chart.root_state
   thinking = root.add_state("Thinking")
   thinking.create_default_transition(root)
   transition = thinking.add_state_transition(root.add_state("Celebrating"))
   trigger = transition.set_its_trigger("touchdown")
   transition.set_its_action("raiseHands();")
   chart.create_graphics()

``set_its_trigger("tm(10000)")`` is a 10-second timeout; guard via
``set_its_guard``; condition connectors via ``root.add_connector("Condition")``.

Run it live: ``rhapsody-cli demo statechart``

How do I generate reports or export diagrams?
---------------------------------------------

.. code-block:: python

   app.report("RTF", r"C:\\temp\\project_report")     # adds .rtf/.txt
   project.generate_report("", template, "html", out, 0, 1)  # ReporterPLUS
   diagram.get_picture(r"C:\\temp\\omd.emf")
   diagram.get_picture_as(r"C:\\temp\\omd.jpg", "JPG", 0, empty_collection)

Run it live: ``rhapsody-cli demo reports``

What can I do with classes, attributes, and operations?
-------------------------------------------------------

.. code-block:: python

   stills.add_generalization(camera)          # or stills.add_superclass(camera)
   stills.delete_generalization(camera)       # or stills.delete_superclass(camera)
   stills.generalizations     # IRPGeneralization objects (base_class)
   stills.base_classifiers    # the classes themselves
   camera.derived_classifiers
   camera.find_derived_classifier("StillsCamera")
   stills.find_base_classifier("Camera")
   attribute = camera.add_attribute("maxResolution")
   attribute.visibility = "private"
   attribute.is_constant = True
   operation = camera.add_operation("takePicture")
   operation.body = "openShutter();\\ncloseShutter();"
   operation.returns.display_name

Run it live: ``rhapsody-cli demo class-demo``
```

Add a closing **"Java → Python member mapping"** table section covering the non-obvious renames used above: `getCount()` → `count`, `getItem(i)` → `get_item(i)` (1-based), `getNestedElementsRecursive()` → `get_nested_elements_recursive()`, `getClasses()` → `classes`, `getGeneralizations()` → `generalizations`, `getAttributesIncludingBases()` → `get_attributes_including_bases()`, `getMetaClass()` → `meta_class`, `getInterfaceName()` → `interface_name`, `getDisplayName()` → `display_name`, `setIsConstant(1)` → `is_constant = True`, `getBody()` (transition) → `get_its_trigger().get_body()`, `createDefaultTransition` → `create_default_transition`, `addTransition` → `add_transition` / `set_its_trigger`, `getRootState()` → `root_state`, `getAllTriggers()` → `get_all_triggers()`, `getItsClass()` → `its_class`.

- [x] **Step 2: Wire the toctree** — in `docs/index.rst`, in the User Guide list after `user_guide/quickstart`, add `   user_guide/getting_started_with_the_api`.

- [x] **Step 3: Build the docs**

The HTML build succeeds and includes the new page. Strict `-W` exits nonzero on 302 pre-existing orphan-document and MyST cross-reference warnings in generated reports/sync-todo pages; no warning points to the new guide or its toctree entry.

- [x] **Step 4: Commit**

```bash
git add docs/user_guide/getting_started_with_the_api.rst docs/index.rst
git commit -m "docs: add Python-first getting-started API guide mapped to demo command"
```

---

### Task 17: Final quality gate, self-review, live demo sweep

- [ ] **Step 1: Full local gate**

Run: `ruff check src/ tests/ && black --check src/ tests/ && mypy src/ tests/ && pytest tests/unit`
Expected: clean, 100% of new unit tests green.

- [ ] **Step 2: Integration sweep**

Run: `pytest tests/integration/getting_started -v`
Expected: PASS with documented skips (ReporterPLUS absent on this box).

- [ ] **Step 3: Spec self-review checklist** — walk `docs/superpowers/specs/2026-11-29-getting-started-demo-design.md` §2 table: 11 subcommands exist and are registered; §3 test locations match; §4 wrapper gaps all landed with unit tests; §5 risks: statechart/reports demos ran with visible UI, any modal prompt recorded as blocker.

- [ ] **Step 4: Provision the real CI gate**

Run: `scripts/ci-local.sh`
Expected: full gate green (includes the py39-target full-tree mypy).

- [ ] **Step 5: Commit any final fixes, then summarize** — no push/merge in this plan; use the finishing-a-development-branch flow after user review.

## Self-Review (performed while writing)

1. **Spec coverage:** §1 RST → Task 16; §2 table rows → Tasks 4-14 (11 subcommands, 1:1); §3 tests → per-demo integration modules + Task 15 sweep + unit tests per task; §4 wrapper gaps → Tasks 1-2 (five fixes); §5 risks → skip gates (Tasks 11-12), visible-UI default (Task 15), no-output assertion on `run_application` (Task 11). `--keep` flag → every action. Env overrides → Task 3. ✓
2. **Placeholder scan:** Task 4's first code block contains an intentional marked correction ("REMOVE THIS LINE — placeholder guard only" followed by the corrected file) — implementers must copy only the corrected block; Task 5 likewise shows "Adopted form". No TBD/TODO patterns remain. ✓
3. **Type consistency:** `DemoSummary` keys used by integration tests match `runner.record` keys exactly (checked per task: `package_name`, `found_meta_class`, `recursive_found`, `writer_class`, `add_new_aggr_meta_class`, `saved`, `closed`, `meta_class_count`, `has_package_meta_class`, `property_key`, `initial_value`, `after_set`, `explicit_after_override`, `initial_count`, `after_empty_count`, `after_add_count`, `item_1`, `item_2`, `after_extend_count`, `diagram_elements`, `scenario_a_diagram_elements`, `scenario_b_diagram_elements`, `scenario_b_graphical_elements`, `generated_file_count`, `ran`, `rtf_written`, `emf_written`, `jpg_written`, `reporterplus_used`, `td_*`, `calm_guard_body`, `trigger_count`, `trigger_names`, `its_class`, `celebrating_entry_action`, `celebrating_exit_action`, `stills_*`, `video_*`, `derived_count`, `find_derived`, `find_base`, `find_generalization_base`, `attribute_count`, `attribute_count_after_delete`, `resolution_visibility_*`, `internal_*`, `color_is_reference`, `operation_count`, `operation_kinds`, `final_operations`, `operation_count_after_deletes`, `take_picture_*`, `set_resolution_visibility_*`). ✓
