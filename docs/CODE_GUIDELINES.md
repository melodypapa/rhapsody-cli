# rhapsody-cli Code Guidelines

> **Core Principle:** Test-first, class-based architecture. Write tests before code. Organize code as classes, not functions.

---

## Naming Conventions

### Constants Must Be UPPERCASE

**All constants must use UPPERCASE with underscores (SCREAMING_SNAKE_CASE).**

Constants are values that:
- Never change after initialization
- Are defined at module or class level
- Apply globally or across multiple methods

**✅ CORRECT: Constants in UPPERCASE**
```python
# Module-level constants
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3
SUPPORTED_FORMATS = ("json", "csv", "xmi")

# Class-level constants
class RhapsodyContextAction(AbstractAction):
    _NO_ACTIVE_INSTANCE_MESSAGE = "No running Rhapsody instance found. Please open Rhapsody and a project first."
    BUFFER_SIZE = 1024
    REQUIRED_PERMISSIONS = {"read", "write"}
```

**❌ WRONG: Constants not in UPPERCASE**
```python
default_timeout = 30  # ❌ Looks like a variable
maxRetries = 3        # ❌ camelCase for constants
supported_formats = ("json", "csv")  # ❌ Lowercase for constants
```

### Other Naming Rules

- **Classes:** PascalCase (e.g., `ElementAddAction`, `RhapsodyContext`)
- **Functions/Methods:** snake_case (e.g., `add_verbose_argument`, `_get_active_project`)
- **Variables:** snake_case (e.g., `project_path`, `element_name`)
- **Private members:** Prefix with `_` (e.g., `_handle_connection_error`, `_NO_ACTIVE_INSTANCE_MESSAGE`)
- **Dunder methods:** Double underscores (e.g., `__init__`, `__str__`)

---

## Python Compatibility & Imports

### ✅ USE: `from __future__ import annotations`

**This import is REQUIRED** in files that reference not-yet-defined types (including self-references).

It lets type annotations be written without string quotes, e.g. `-> IRPClass` instead of `-> "IRPClass"`. Place it as the first statement after the module docstring.

- `cast(Type, value)` still evaluates its first argument at runtime, so types used only in `cast()` must be imported at runtime. Import them at module top; fall back to a local import only when a real runtime cycle exists (see [Function-Local Imports](#function-local-imports-exception-only)). Do **not** hide that runtime requirement behind `cast("Type", value)` with a `TYPE_CHECKING`-only import: quoted casts are reserved for types that genuinely cannot be written at runtime on the minimum supported Python (for example `list[str]` on 3.8).
- `TYPE_CHECKING` imports remain valid for names referenced only in annotations.

### ❌ WRONG:
```python
class Node:
    def __init__(self, value: int, next_node: "Node | None" = None):
        self.value = value
        self.next_node = next_node
```
### ✅ CORRECT:
```python
from __future__ import annotations

class Node:
    def __init__(self, value: int, next_node: Node | None = None):
        self.value = value
        self.next_node = next_node
```
### Handling Forward References (When Needed)Use `from __future__ import annotations` and write the type without quotes:
```python
from __future__ import annotations

class Node:
    def __init__(self, value: int, next_node: Node | None = None):
        self.value = value
        self.next_node = next_node
```
`TYPE_CHECKING` imports remain valid for names used only in annotations:
```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from rhapsody_cli.cli.context import RhapsodyContext

class MyAction:
    def __init__(self, ctx: RhapsodyContext):
        self.ctx = ctx
```

### Import Order & Organization

**Rule: All imports must be at the beginning of the file and use full package path.**

- **Location:** Imports must be placed at the beginning of the file, after the module docstring
- **Style:** Use full package path (no relative imports)
- **Order:** stdlib → third-party → local application

```python
# 1. Standard library
import argparse
import logging
import sys
from pathlib import Path
from typing import List, Optional

# 2. Third-party
from tabulate import tabulate

# 3. Local application
from rhapsody_cli.cli.context import RhapsodyContext
from rhapsody_cli.exceptions import RhapsodyConnectionError
from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPClass
```

**✅ CORRECT: Full package path**
```python
from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPClass
```

**❌ WRONG: Relative imports**
```python
from .abstract_action import AbstractAction
from ..models.com.telelogic.rhapsody.core import IRPClass
```

**Exception:** `TYPE_CHECKING` imports are allowed to be grouped separately for type-hint-only imports.

### Function-Local Imports: Circular Imports Are the Only Exception

**Rule: every import statement belongs at the beginning of the file.** The single exception is breaking a real runtime import cycle — a function-local import hides a runtime dependency edge from static analysis and import-cycle review, so it must be justified, never stylistic.

- **Circular import (the only exception).** Must be proven with the runtime dependency graph, not guessed. `if TYPE_CHECKING:` blocks are **not** runtime edges, but a module-level `from rhapsody_cli.models.com.telelogic.rhapsody.core import X` **is**: the lazy registry in `core/__init__.py` (`_EXPORT_MODULES`) resolves `X` to its defining submodule when the importing module is loaded. Resolve those names to their submodules when checking whether a hoist would close a cycle. CLI registry late imports (`build_root_parser` / `build_registry`) are this same case.
- **Platform-only modules are not an exception.** Import `win32com.client` / `pywintypes` at module top inside a guarded `try/except ImportError` and fall back to `None`, so macOS/Linux development and unit tests can still import the package.
- **Lazy registry packages are not an exception.** `from rhapsody_cli.models.com.telelogic.rhapsody.core import X` at module top is a real runtime edge — `_EXPORT_MODULES` resolves `X` to its defining submodule on load. Account for that edge in cycle checks; a local import of the same name is justified only when the module-top form would close a cycle.
- **Quoted casts are not a cycle workaround.** `cast("IRPX", value)` avoids the runtime `NameError` by making the first argument a string, but it hides a runtime dependency that the import rule requires you to face. If a module-top import closes a cycle, keep the documented function-local import and write `cast(IRPX, value)`; do not replace it with a quoted cast plus a `TYPE_CHECKING`-only import.

**When hoisting a local import:**

- Delete the now-duplicate name from `if TYPE_CHECKING:`; if the block becomes empty, remove the block and drop `TYPE_CHECKING` from the `typing` import when nothing else uses it.
- Verify with one isolated import per module — `PYTHONPATH=src python -c "import <module>"` in **separate processes**. A single-process pass can mask order-dependent cycles.
- Leave a short comment such as `# Avoids circular import: <route>` only when the cycle is real and the local import must remain.

### Why Full Package Path?

- **Clarity:** Import source is immediately visible
- **Refactoring safety:** Moving files doesn't break imports
- **IDE support:** Better autocomplete and navigation
- **Consistency:** All imports follow the same pattern

---

## Function Definition Style

### Keep Arguments on One Line

Method and function arguments should be on the same line as the method name, not wrapped to multiple lines.

**✅ CORRECT: Arguments on same line**
```python
def get_element(self, name: str, element_type: str) -> Optional[IRPModelElement]:
    return self._find_element(name, element_type)

def connect(self, timeout: int = 30, attach_only: bool = False) -> RhapsodyApplication:
    return RhapsodyApplication.connect(attach_only=attach_only)

def create_package(self, name: str, parent: Optional[IRPPackage] = None) -> IRPPackage:
    if parent is None:
        parent = self._get_default_package()
    return parent.add_package(name)
```

**❌ WRONG: Arguments wrapped to multiple lines**
```python
def get_element(
    self,
    name: str,
    element_type: str
) -> Optional[IRPModelElement]:
    return self._find_element(name, element_type)

def connect(
    self,
    timeout: int = 30,
    attach_only: bool = False
) -> RhapsodyApplication:
    return RhapsodyApplication.connect(attach_only=attach_only)
```

### When Wrapping is Acceptable

If a line is too long (exceeds Black's line length limit of 200), wrap arguments but keep them grouped logically:

```python
# Acceptable: Line too long, wrap with all args on next line
def export_to_yaml(
    self, project: IRPProject, output_path: Path, include_diagrams: bool = True
) -> None:
    self._exporter.export(project, output_path, include_diagrams)
```

---

## Type Annotations

### ❌ DO NOT USE: `Any` Type

**The `Any` type is FORBIDDEN.** Replace it with the accurate data type.

`Any` disables type checking — it tells mypy "don't check this," which defeats the purpose of having type annotations. Every parameter, return type, and variable must use a concrete type.

**✅ CORRECT: Use accurate types**
```python
from typing import Dict, List, Optional, Union

# CORRECT: Concrete types
def get_element(name: str, element_type: str) -> Optional[IRPModelElement]:
    return self._find_element(name, element_type)

# CORRECT: Dict with key/value types
def parse_config(path: Path) -> Dict[str, Union[str, int, bool]]:
    return json.loads(path.read_text())

# CORRECT: List with element type
def get_all_packages(project: IRPProject) -> List[IRPPackage]:
    return project.packages

# CORRECT: Union for multiple known types
def format_value(value: Union[str, int, float]) -> str:
    return str(value)
```

**❌ WRONG: Using `Any`**
```python
from typing import Any

# WRONG: Any disables type checking
def get_element(name: str, element_type: str) -> Any:
    return self._find_element(name, element_type)

# WRONG: Any in collections
def parse_config(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text())

# WRONG: Any as parameter
def format_value(value: Any) -> str:
    return str(value)
```

### What to Use Instead of `Any`

| Scenario | Use Instead |
|----------|-------------|
| Unknown dict structure | `Dict[str, Union[str, int, bool]]` or define a `TypedDict` |
| Unknown list contents | `List[<concrete_type>]` (e.g., `List[str]`, `List[IRPModelElement]`) |
| Multiple possible types | `Union[TypeA, TypeB, TypeC]` |
| Truly unknown object | `object` (still allows isinstance checks; `Any` allows everything silently) |
| JSON/dynamic data | Define a `TypedDict` or use `Dict[str, Union[...]]` with known value types |
| argparse.Namespace fields | Cast to the expected type immediately: `timeout: int = int(args.timeout)` |

### Using `cast()` for Dynamic Data

When loading dynamic data (JSON, COM returns), use `cast()` to assert the expected type after validation:

```python
from typing import cast

def load_session(path: Path) -> Optional[Session]:
    data = json.loads(path.read_text())
    if not all(key in data for key in REQUIRED_KEYS):
        return None
    return cast(Session, data)  # Validated, now typed
```

### Using `TypedDict` for Structured Dicts

For dicts with known keys, define a `TypedDict`:

```python
from typing import TypedDict

class Session(TypedDict):
    connected: bool
    instance_type: str
    connected_at: str
    last_activity: str
    timeout_minutes: int

def load_session(path: Path) -> Optional[Session]:
    data = json.loads(path.read_text())
    return cast(Session, data)
```

### Why No `Any`?

- **Type safety:** `Any` silently disables type checking, hiding bugs
- **IDE support:** Concrete types enable autocomplete and inline documentation
- **Refactoring confidence:** Type checkers catch breaking changes across the codebase
- **Self-documenting:** Accurate types communicate intent to other developers
- **Consistency:** mypy strict mode enforces types — `Any` undermines it

---

## TDD Methodology

### Principle: Tests First

All code must follow strict Test-Driven Development (TDD):

1. **Write tests BEFORE implementation**
2. **Watch tests fail** (red)
3. **Write minimal code to pass** (green)
4. **Refactor while keeping tests passing** (refactor)

### Why Tests First?

- **Design clarity:** Writing tests forces you to think about interfaces and behavior first
- **Better coverage:** You naturally cover more edge cases and error paths
- **Refactoring confidence:** Changes are safe when tests verify behavior
- **Documentation:** Tests document intended behavior
- **Debugging ease:** Failing tests isolate problems quickly

### Coverage Target

- **Minimum:** 80% code coverage
- **Target:** 90%+ code coverage
- **Exceptions:** Fixtures, setup/teardown code, trivial properties may be excluded

### Test Organization

```
tests/
├── unit/                      # Unit tests (mocked COM, no Rhapsody needed)
│   ├── conftest.py
│   ├── test_application.py    # Application tests
│   ├── test_public_api.py     # Public API tests
│   ├── cli/                   # CLI support tests (formatters, context, logging)
│   ├── commands/              # Command-group tests
│   ├── models/                # Core infrastructure + element wrapper tests
│   │   ├── test_core.py
│   │   ├── fakes.py           # Fake COM objects
│   │   └── elements/
│   └── exceptions/            # Exception tests
├── integration/               # Integration tests (require live Rhapsody)
└── system/                    # End-to-end subprocess tests
```

### Test Naming Convention

- **Test modules:** `test_<component>.py` (e.g., `test_context.py`)
- **Test classes:** `Test<Component>` (e.g., `TestRhapsodyContext`)
- **Test methods:** `test_<behavior>_<condition>_<result>` (e.g., `test_open_project_with_invalid_path_raises_error`)

### Example: TDD for a New CLI Command

#### Step 1: Write Tests FIRST

```python
# tests/unit/commands/test_element_command.py
import argparse
import pytest
from unittest.mock import MagicMock

from rhapsody_cli.commands.element_command import ElementCommand
from rhapsody_cli.actions.abstract_action import AbstractAction


class FakeAction(AbstractAction):
    def __init__(self) -> None:
        super().__init__(command_id="fake")

    def init_arguments(self, sub_parser) -> None:
        p = sub_parser.add_parser("fake", help="A fake action")
        p.add_argument("--name", required=True)

    def execute(self, args: argparse.Namespace) -> None:
        # Called by the command during dispatch in a real test
        ...


class TestElementCommandDispatch:
    def test_element_command_dispatches_to_selected_action(self) -> None:
        """Test: ElementCommand parses argv and dispatches to the matching action."""
        # ARRANGE
        action = FakeAction()
        # ACT / ASSERT via constructing the command and invoking execute
        # (Use a fake action that records its calls in a real test.)
        ...

    def test_element_command_with_unknown_subcommand_exits(self) -> None:
        """Test: ElementCommand exits with code 2 for an unknown subcommand."""
        with pytest.raises(SystemExit) as exc_info:
            ElementCommand(["nonexistent"])
        assert exc_info.value.code == 2
```

#### Step 2: Implement Minimal Code

```python
# src/rhapsody_cli/commands/element_command.py
from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.element_action import (
    ElementAddAction,
    ElementDeleteAction,
    ElementQueryAction,
    ElementViewAction,
)
from rhapsody_cli.commands.abstract_command import AbstractCommand


class ElementCommand(AbstractCommand):
    """Element command group - handles element subcommands (add, view, query, delete)."""

    def __init__(self, args: List[str]) -> None:
        super().__init__("element", args)

    def get_actions(self) -> List[AbstractAction]:
        return [
            ElementAddAction(),
            ElementViewAction(),
            ElementQueryAction(),
            ElementDeleteAction(),
        ]
```

#### Step 3: Run Tests

```bash
pytest tests/unit/commands/test_element_command.py::TestElementCommandDispatch -v
```

---

## Class-Based Architecture

### Principle: Classes Over Functions

**Rule: no module-level functions and no global variables.** All behavior lives on a class — an instance method, a `@classmethod` when it needs class state or is a factory, or a `@staticmethod` when it needs neither. Constants live as class attributes on the owning class, not as module globals.

- **CLI commands** → Command groups (inherit from `AbstractCommand`) and actions (inherit from `AbstractAction`)
- **Command package rules** (enforced by `tests/unit/test_command_structure_rules.py`): one command group ↔ one `actions/<domain>/` package with one action per file named after the subcommand; a command's package never imports another command's package (shared infrastructure lives in `actions/abstract_action.py`, `actions/support.py`, `exchange/`); shared behavior of a command's actions lives in the package's `base.py` as `Abstract<Domain>Action` — introduce it when the second action lands, not before (see AGENTS.md "CLI Subcommands")
- **Utilities** → Utility classes with methods (not static functions)
- **Formatters** → Formatter instances (not static methods)
- **Managers** → Manager classes (not helper functions)

**Narrow exceptions (framework entry points only):**

- `main()`, `build_registry()`, `build_root_parser()`, `register_all_wrappers()` — bootstrap/registration entry points invoked by the CLI or package import.
- A module-level `__getattr__` — the documented lazy-registry waiver in `models/com/telelogic/rhapsody/core/__init__.py`.
- Decorators (e.g. `@pytest.fixture`) and lambdas in comprehensions.

Module scope may also hold `__all__`, `__version__`, type aliases, and dispatch/registration tables. A module-level `logger` is **not** allowed — declare it on the base class (see [Shared Attributes in Base Classes](#shared-attributes-in-base-classes)).

### Why Classes?

- **Encapsulation:** State + behavior together
- **Testability:** Easy to mock and inject dependencies
- **Reusability:** Classes can be extended via inheritance
- **Organization:** Related functions grouped logically
- **Type safety:** Better IDE support and type checking

### Shared Attributes in Base Classes

Base classes should define shared attributes (constants, loggers, utilities) to prevent duplication in subclasses:

**✅ CORRECT: Share common resources in base class**
```python
import logging

class AbstractAction:
    """Base action class with shared logger."""
    
    name: str = ""
    logger: logging.Logger = logging.getLogger(__name__)
    
    def execute(self) -> None:
        self.logger.info("Action started")


class MyAction(AbstractAction):
    name = "myaction"
    
    def execute(self) -> None:
        self.logger.info("MyAction executing")  # Uses inherited logger
```

**❌ WRONG: Duplicate logger in every subclass**
```python
class MyAction(AbstractAction):
    logger = logging.getLogger(__name__)  # Redundant! Already in parent
    
    def execute(self) -> None:
        self.logger.info("MyAction executing")
```

Benefits:
- Single point of configuration
- Consistent behavior across subclasses
- Eliminates boilerplate code
- Easier maintenance

### When to Use Functions

Module-level functions are limited to the framework entry points listed above. Behavior that would otherwise become a module-level helper belongs on the owning class:

- **No owner instance needed** → `@staticmethod` on the class that owns the behavior.
- **Needs class state or constructs instances** → `@classmethod` on the owning class.
- **Private helper used by one file** → `_method` on the class in that file (not a module-level `_function`).

### No Dynamic Attribute Access

**Rule: do not use `getattr()`, `setattr()` or `hasattr()` in `src/**`.** A dynamic attribute name hides which field or COM member is touched, breaks greppability and IDE navigation, and bypasses type checking.

- Read and write attributes explicitly: `element.name`, `args.format`, `wrapper.set_property_value(...)`, `set_com_property(...)`.
- Replace `hasattr(obj, "x")` with an explicit `obj.x is not None` check or a narrow `try/except AttributeError`.
- Give argparse arguments defaults so callers read `args.format` directly instead of `getattr(args, "format", ...)`.
- Tests may use them only to deliberately inspect a private field.

**Two sanctioned waivers only**, each marked with a `Waiver` comment in-source:

1. The string-name COM mechanism in `ComHelper.get_com_property` / `set_com_property` (COM member names are string arguments by design).
2. The module-level `__getattr__` lazy import in the generated wrapper registry (`models/com/telelogic/rhapsody/core/__init__.py`).

Do not add a third without updating `AGENTS.md` and this section.

### Anti-Pattern: Static Methods Everywhere

❌ **Avoid:**
```python
class OutputFormatter:
    @staticmethod
    def table(headers, rows):
        ...
    
    @staticmethod
    def json(headers, rows):
        ...
```

✅ **Prefer:**
```python
from typing import Any, List

class OutputFormatter:
    def __init__(self, format_type: str = "table"):
        self.format_type = format_type

    def format(self, headers: List[str], rows: List[List[Any]]) -> str:
        if self.format_type == "table":
            return self._format_table(headers, rows)
        elif self.format_type == "json":
            return self._format_json(headers, rows)

    def _format_table(self, headers, rows):
        ...

    def _format_json(self, headers, rows):
        ...
```

---

## CLI Commands

### Action Class Pattern

All CLI subcommands use class-based actions, not Click decorators:

#### Structure

```python
class AbstractAction:
    """Base class for a single subcommand action."""

    def __init__(self, command_id: str = "") -> None:
        self.command_id = command_id
        self.logger = logging.getLogger(self.__class__.__name__)

    def init_arguments(self, sub_parser) -> None:
        raise NotImplementedError

    def execute(self, args: argparse.Namespace) -> None:
        raise NotImplementedError


class ElementAddAction(ElementManagementAction):
    def __init__(self) -> None:
        super().__init__(command_id="add")

    def init_arguments(self, sub_parser) -> None:
        add_parser = sub_parser.add_parser("add", help="Add a new element")
        add_parser.add_argument("--type", required=True)
        add_parser.add_argument("--name", required=True)
        self.add_verbose_argument(add_parser)

    def execute(self, args: argparse.Namespace) -> None:
        # Implementation
        ...
```

#### Command Group Pattern

```python
class ElementCommand(AbstractCommand):
    """Command group for element operations."""

    def __init__(self, args: List[str]) -> None:
        super().__init__("element", args)

    def get_actions(self) -> List[AbstractAction]:
        return [
            ElementAddAction(),
            ElementViewAction(),
            ElementQueryAction(),
            ElementDeleteAction(),
        ]
```

#### Error Handling in Actions

```python
def execute(self, args: argparse.Namespace) -> None:
    try:
        # Implementation
        ...
    except RhapsodyConnectionError as e:
        self._handle_connection_error(e)  # logs and raises CliExecutionError
    except Exception as e:
        self._handle_execution_error(e, "Operation")  # logs and raises CliExecutionError
```

> **Rule: No `print()` for status/error messages; no `sys.exit()` outside `cli.main()`.**
> See "No print()/sys.exit() Rule" under Utility Classes below for the full rationale and pattern.

---

## Utility Classes

### Logger Pattern

All action and utility classes should inherit or use a shared logger from their base class:

```python
class AbstractAction:
    """Base class for CLI actions."""
    
    logger: logging.Logger = logging.getLogger(__name__)
    
    def execute(self, args: argparse.Namespace) -> None:
        self.logger.info("Starting action")
```

**Why:**
- Centralized logger configuration in one place
- Consistent logging across all actions
- Subclasses use `self.logger` without redeclaring
- Reduces code duplication

**DO NOT:** Create duplicate loggers in subclasses
```python
# ❌ WRONG - Duplicate logger in subclass
class MyAction(AbstractAction):
    logger = logging.getLogger(__name__)  # Redundant!
```

**DO:** Use inherited logger
```python
# ✅ CORRECT - Use inherited logger
class MyAction(AbstractAction):
    def execute(self, args: argparse.Namespace) -> None:
        self.logger.info("Action executed")  # Uses parent's logger
```

---

### No `print()` / `sys.exit()` Rule

**Rule:** CLI code (actions, command groups) must not use `print()` for status,
success, or error messages, and must not call `sys.exit()` directly. Use the
logger for messages and raise `CliExecutionError` for fatal errors instead.

**Why:**
- `print()` bypasses log level filtering, verbosity flags (`-v`/`--verbose`),
  and any future log redirection/formatting.
- Scattered `sys.exit()` calls make control flow hard to test and centralize;
  every call site becomes a hard process-exit boundary that tests must trap.
- A single, well-known exception type makes error handling composable and
  testable with plain `pytest.raises(...)`, without needing to inspect
  process-level `SystemExit.code`.

**The pattern:**

```python
from rhapsody_cli.exceptions import CliExecutionError

class MyAction(RhapsodyContextAction):
    def execute(self, args: argparse.Namespace) -> None:
        if not args.name:
            self.logger.error("Missing required --name argument")
            raise CliExecutionError("Missing required --name argument")

        # Status/success messages go through the logger, not print()
        self.logger.info("Created element '%s'", args.name)
```

`_handle_connection_error` / `_handle_execution_error` (on `RhapsodyContextAction`)
already implement this pattern — they log the error and raise
`CliExecutionError`, annotated `-> NoReturn`, so callers never need a
`sys.exit()`/`except SystemExit: raise` fallback afterward.

**The one sanctioned exception:** actual *result/data* output that users pipe
or redirect (e.g. `element view`/`element query` tables or JSON, `project list`
tables) stays on `print()` to stdout. This is deliberate — the logger's
`StreamHandler` writes to stderr and prepends timestamps/levels, which would
break piping (`rhapsody-cli element query --output json > elements.json`).
Mark these call sites with a short `NOTE:` comment explaining why `print()` is
used there.

**`sys.exit()` boundary:** `rhapsody_cli.cli.cli.main()` is the *only* place
that calls `sys.exit()` for our own errors — it catches `CliExecutionError`
and exits with `e.exit_code`:

```python
except CliExecutionError as e:
    logger.error(str(e))
    sys.exit(e.exit_code)
```

Argparse's own `SystemExit` (malformed CLI args) and `KeyboardInterrupt`
handling are framework/boundary behavior and are not subject to this rule.

**DO NOT:**
```python
# ❌ WRONG
print(f"Error: {e}", file=sys.stderr)
sys.exit(1)
```

**DO:**
```python
# ✅ CORRECT
self.logger.error("Error: %s", e)
raise CliExecutionError(f"Error: {e}") from e
```

---

### OutputFormatter Pattern

```python
from typing import Any, List

class OutputFormatter:
    """Formats output data for CLI display."""

    SUPPORTED_FORMATS = ("table", "json", "csv")

    def __init__(self, format_type: str = "table"):
        if format_type not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {format_type}")
        self.format_type = format_type

    def format(self, headers: List[str], rows: List[List[Any]]) -> str:
        """Format data according to configured format type."""
        if self.format_type == "table":
            return self._format_table(headers, rows)
        elif self.format_type == "json":
            return self._format_json(headers, rows)
        elif self.format_type == "csv":
            return self._format_csv(headers, rows)
        else:
            raise ValueError(f"Unknown format: {self.format_type}")

    def _format_table(self, headers: List[str], rows: List[List[Any]]) -> str:
        """Format as ASCII table."""
        if not rows:
            return "(no data)"
        return str(tabulate(rows, headers=headers, tablefmt="grid"))

    def _format_json(self, headers: List[str], rows: List[List[Any]]) -> str:
        """Format as JSON."""
        data = [dict(zip(headers, row)) for row in rows]
        return json.dumps(data, indent=2, default=str)

    def _format_csv(self, headers: List[str], rows: List[List[Any]]) -> str:
        """Format as CSV."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows(rows)
        return output.getvalue()
```

### Context Manager Pattern

```python
from typing import Optional

class RhapsodyContext:
    """Manages session state for CLI commands."""

    def __init__(self):
        self._app: Optional[RhapsodyApplication] = None
        self._project: Optional[IRPProject] = None
        self._output_format: str = "table"

    @property
    def app(self) -> Optional[RhapsodyApplication]:
        return self._app

    @property
    def project(self) -> Optional[IRPProject]:
        return self._project

    @property
    def output_format(self) -> str:
        return self._output_format

    @output_format.setter
    def output_format(self, value: str) -> None:
        if value not in ("table", "json", "csv"):
            raise ValueError(f"Unknown format: {value}")
        self._output_format = value

    def connect(self, method: str = "attach") -> RhapsodyApplication:
        """Connect to Rhapsody instance."""
        if self._app is None:
            if method == "attach":
                self._app = RhapsodyApplication.attach()
            else:
                self._app = RhapsodyApplication.launch()
        return self._app

    def open_project(self, project_path: str) -> IRPProject:
        """Open a project file."""
        if self._app is None:
            self.connect()
        assert self._app is not None
        self._project = self._app.open_project(project_path)
        return self._project

    def close_project(self) -> None:
        """Close active project."""
        if self._project:
            self._project.close()
            self._project = None

    def disconnect(self) -> None:
        """Disconnect from Rhapsody."""
        self.close_project()
        if self._app:
            self._app.quit()
            self._app = None
```

---

## Testing Patterns

### Arrange-Act-Assert Pattern

All tests follow AAA structure:

```python
from typing import Any, List

def test_formatter_handles_empty_rows():
    """Test: Formatter handles empty rows gracefully."""
    # ARRANGE
    formatter = OutputFormatter("table")
    headers = ["Name", "Value"]
    rows: List[List[Any]] = []

    # ACT
    result = formatter.format(headers, rows)

    # ASSERT
    assert result == "(no data)"
```

### Mocking COM Objects

```python
from unittest.mock import Mock, MagicMock

def test_context_open_project_calls_app_open_project():
    """Test: RhapsodyContext.open_project delegates to app."""
    # ARRANGE
    ctx = RhapsodyContext()
    mock_app = Mock(spec=RhapsodyApplication)
    mock_project = Mock(spec=IRPProject)
    mock_app.open_project.return_value = mock_project
    ctx._app = mock_app
    
    # ACT
    result = ctx.open_project("/path/to/project.rpy")
    
    # ASSERT
    assert result == mock_project
    mock_app.open_project.assert_called_once_with("/path/to/project.rpy")
```

### CLI Integration Tests

```python
def test_project_open_command_end_to_end():
    """Test: 'rhapsody-cli project open' works end-to-end via subprocess."""
    import subprocess
    import sys

    # Create a test project file (mock)
    Path("test.rpy").write_text("mock project content")

    # Run the CLI as a subprocess
    result = subprocess.run(
        [sys.executable, "-m", "rhapsody_cli.cli.main", "project", "open", "test.rpy"],
        capture_output=True,
        text=True,
    )

    # Assert (exact assertions depend on the mocked environment)
    assert result.returncode == 0
```

### Parameterized Tests

```python
@pytest.mark.parametrize("format_type,expected", [
    ("table", "(no data)"),
    ("json", "[]"),
    ("csv", ""),
])
def test_formatter_handles_empty_rows_for_all_formats(format_type, expected):
    """Test: Formatter handles empty rows for all format types."""
    formatter = OutputFormatter(format_type)
    result = formatter.format([], [])
    assert expected in result or result == expected
```

### Fixtures for Reusable Test Data

```python
@pytest.fixture
def mock_context():
    """Fixture: Create a mock RhapsodyContext for testing."""
    ctx = RhapsodyContext()
    ctx._app = Mock(spec=RhapsodyApplication)
    ctx._project = Mock(spec=IRPProject)
    return ctx

@pytest.fixture
def formatter():
    """Fixture: Create an OutputFormatter for testing."""
    return OutputFormatter("table")

def test_something_with_context(mock_context):
    """Test using mock_context fixture."""
    # Use mock_context
    assert mock_context.app is not None
```

---

## Code Review Checklist

All code reviews must verify:

### Python Compatibility
- [ ] **`from __future__ import annotations`** present (if forward refs are used), with no quoted type annotations
- [ ] All imports organized (stdlib → third-party → local)
- [ ] No unused imports?
- [ ] No quoted `cast("Type", ...)` used to hide a runtime import; proven cycles use a commented function-local import with unquoted `cast(Type, ...)`

### TDD Requirements
- [ ] Tests written BEFORE implementation?
- [ ] All new behaviors have corresponding tests?
- [ ] Tests cover happy path?
- [ ] Tests cover error cases?
- [ ] Tests cover edge cases?
- [ ] Code coverage ≥ 80% (preferably 90%+)?

### Class-Based Architecture
- [ ] No module-level functions (only `main`/`build_registry`/`build_root_parser`/`register_all_wrappers`, module `__getattr__`, and decorators)?
- [ ] No global variables (constants are class attributes; no module-level `logger`)?
- [ ] CLI commands use command classes (not decorators)?
- [ ] Utilities implemented as classes with methods?
- [ ] Classes have clear responsibility (single purpose)?
- [ ] Inheritance used appropriately (not overused)?

### Code Quality
- [ ] Type annotations complete?
- [ ] **NO `Any` type used** (replace with accurate concrete types)?
- [ ] Docstrings present for all public methods?
- [ ] Error handling with `raise ... from e`?
- [ ] Private methods prefixed with `_`?
- [ ] No `getattr()` / `setattr()` / `hasattr()` in `src/**` (only the two documented waivers)?
- [ ] Constants in UPPER_CASE?
- [ ] No unused imports or variables?

### Naming Conventions
- [ ] **CONSTANTS in UPPER_CASE** (e.g., `MAX_RETRIES`, `DEFAULT_TIMEOUT`, `SUPPORTED_FORMATS`)
- [ ] **Classes in PascalCase** (e.g., `ElementAddAction`, `RhapsodyContext`)
- [ ] **Functions/methods in snake_case** (e.g., `add_verbose_argument`, `_get_active_project`)
- [ ] **Variables in snake_case** (e.g., `project_path`, `element_type`)
- [ ] **Private members prefixed with `_`** (e.g., `_NO_ACTIVE_INSTANCE_MESSAGE`, `_handle_error`)
- [ ] No camelCase outside of dunder methods?

### Specific to CLI Commands
- [ ] Action inherits from `AbstractAction` (or `RhapsodyContextAction` / `ElementManagementAction`)?
- [ ] Arguments registered in `init_arguments()` via `sub_parser.add_parser(...)`?
- [ ] Logic in `execute(args: argparse.Namespace)` method?
- [ ] Error handling uses `_handle_connection_error` / `_handle_execution_error`, which log and raise `CliExecutionError` (never `sys.exit()` directly)?
- [ ] Status/success/error messages use `self.logger` (never `print()`)? Result/data output (tables, JSON) may still use `print()` to stdout.

### Specific to Tests
- [ ] Uses Arrange-Act-Assert pattern?
- [ ] Mocks external dependencies (COM, file I/O)?
- [ ] Test name describes behavior?
- [ ] No test interdependencies?
- [ ] Fixtures used for reusable data?

---

## Examples in Codebase

### Current Examples (Refactoring Target)

See the following for before/after refactoring:

- **CLI commands:** `src/rhapsody_cli/commands/`
- **CLI actions:** `src/rhapsody_cli/actions/`
- **Formatters:** `src/rhapsody_cli/cli/formatters.py`
- **Context:** `src/rhapsody_cli/cli/context.py`
- **Tests:** `tests/unit/`

### Future Examples

After refactoring completes, this directory will contain exemplary class-based, test-first code for reference.

---

## pywin32 Bindings Are Authoritative

The generated pywin32 interface from the registered `Rhapsody2 1.0` type library is the source of truth for COM member names and shapes. Java getters vs pywin32 properties are informational, not defects.

- Confirm COM member names and kinds in `docs/reports/pywin32_authority.json`.
- Call method-shaped members with `self.call_com(lambda: self._com.methodName(...))`.
- Read/write property-shaped members with `self.get_com_property` / `self.set_com_property`, calling the exact authoritative name. These helpers are classmethods inherited from `ComHelper` in `models/core.py`. COM names are string arguments only. There is no runtime name probing or Java-name fallback: every wrapper member depends on exactly one pywin32-exposed COM member.
- Legacy note: the `_get_method_or_property` / `_set_method_or_property` (Java-name-first probe) pair lived in `ComHelper` while wrappers were migrating one class at a time; every wrapper is now synced, so the pair has been deleted. There is no runtime name probing anywhere in `src/`.
- Python-facing names follow this document: snake_case methods and UPPERCASE constants. Where a class is migrated to `@property`, its name is the snake_case canonical member name.
- Remove wrappers calling members absent from pywin32, or keep a documented `NotImplementedError` stub listed in `documented_unavailable`.
- Wrapper classes are named after the Java interface (`IRPClass`, `IRPModelElement`, ...) — never the legacy `RP*` facade name. Module, test, and per-class document file names use the same Java-derived snake_case. Each rhapsody-sync run renames its class.
- Property/method refactors are scoped to one class at a time; do not reshape the shared wrapper hierarchy for one interface's deviations.
- Regenerate the affected report with `python scripts/validate_model_api.py <IRPInterface> --source authority --path docs/reports` and require zero rows under `## Comparison details`.

---

## Questions?

For clarification on these guidelines, refer to:
- **TDD Resources:** [pytest documentation](https://pytest.org)
- **argparse:** [argparse documentation](https://docs.python.org/3/library/argparse.html)
- **Python OOP:** [Real Python OOP Guide](https://realpython.com/python3-object-oriented-programming/)

---

**Last Updated:** 2024  
**Author:** rhapsody-cli development team  
**Status:** Active - Applied to all new code and ongoing refactoring
