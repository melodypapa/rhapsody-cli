# rhapsody-cli

[![Version](https://img.shields.io/badge/version-0.3.1-blue.svg)](https://github.com/user/rhapsody-cli)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)

A Pythonic, object-oriented wrapper around the IBM Rhapsody COM API for
Windows. Method names and class hierarchy mirror the Rhapsody Java API
(`com.telelogic.rhapsody.core`) exactly, so existing Rhapsody Java API
knowledge and documentation transfer directly.

## Features

- **Complete API Mirroring**: Method names and signatures match the Rhapsody Java API exactly (converted to snake_case)
- **Object-Oriented Design**: Clean Python classes wrapping COM objects with proper type hints
- **Comprehensive Element Support**: 96 Rhapsody element types wrapped with full method coverage
- **CLI Tools**: registry-driven root commands (session, diagnostics, YAML exchange) plus command groups for model elements, code generation, search, reports, requirements and history
- **Multi-Level Path Navigation**: Navigate hierarchical model structures using `/` or `\` separators
- **Bulk Operations**: Create multiple elements, list recursively, and delete with safety confirmations
- **Robust Error Handling**: Automatic COM error translation with user-friendly exception messages
- **Mocked Testing**: Full test suite runs without Rhapsody installation or license
- **Type Safety**: Strict mypy checking with comprehensive type annotations
- **Cross-Instance Support**: Manage multiple simultaneous Rhapsody instances in the same process

## Requirements

- Windows with a licensed IBM Rhapsody installation (COM automation is
  Windows-only)
- Python 3.8+
- `pywin32` (automatically installed on Windows)

## Installation

### Basic Installation

```bash
pip install rhapsody-cli
```

### Development Installation

```bash
pip install -e ".[dev,cli]"
```

This installs:
- **Core dependencies**: `pywin32` (Windows COM support)
- **CLI dependencies**: `tabulate`, `rich` (table formatting and colored output)
- **Dev dependencies**: `pytest`, `pytest-cov`, `ruff`, `black`, `mypy` (testing and linting)

## Usage

### Python API

```python
from rhapsody_cli import RhapsodyApplication

# Attaches to a running Rhapsody instance, or launches a new one if none
# is running.
app = RhapsodyApplication.connect()

# Open an existing project
project = app.open_project(r"C:\Models\MyProject.rpy")

# Create a new package
package = project.add_package("Sensors")

# Add classes with attributes and operations
sensor_class = package.add_class("TemperatureSensor")
sensor_class.add_attribute("currentTemperature")
sensor_class.add_operation("readTemperature")

# Navigate existing elements
for cls in project.get_nested_elements_by_meta_class("Class", 1):  # recursive
    print(f"Class: {cls.get_name()}")
    for attr in cls.get_attributes():
        print(f"  Attribute: {attr.get_name()}")

# Save and quit
project.save()
app.quit()
```

### Command-Line Interface

The CLI has **root commands** (no subcommand) and **command groups**:

**Root commands**: `connect`, `disconnect`, `status`, `version`, `config`, `help`, `schema`, `doctor`, `export`, `import`

**Command groups**: `project`, `package`, `class`, `attribute`, `operation`, `port`, `model`, `codegen`, `report`, `requirement`, `history`, `diagram`

#### Session Management (Single-Level Commands)

```bash
# Connect to Rhapsody
rhapsody-cli connect

# Connect with options
rhapsody-cli connect --attach-only       # Only attach to existing instance
rhapsody-cli connect --timeout 30        # Set session timeout (minutes)
rhapsody-cli connect --no-gui            # Keep GUI hidden

# Show connection status
rhapsody-cli status

# Disconnect from Rhapsody
rhapsody-cli disconnect

# Show CLI version
rhapsody-cli version
```

#### Project Management

```bash
# Create a new project
rhapsody-cli project new "C:\Models" NewProject

# Open an existing project
rhapsody-cli project open "C:\Models\MyProject.rpy"

# List open projects / close the active project
rhapsody-cli project list
rhapsody-cli project close
```

#### Package Management

```bash
# Create a package (omit --path for a root package)
rhapsody-cli package create --path Sensors '{"name":"Actuators"}'

# View / list packages (supports table, json, csv output)
rhapsody-cli --format json package view --path Sensors/Actuators
rhapsody-cli package list --path Sensors

# Update or delete a package
rhapsody-cli package update --path Sensors/Actuators '{"description":"Updated"}'
rhapsody-cli package delete --path Sensors/Actuators
```

#### Class Management

```bash
rhapsody-cli class create --path Sensors '{"name":"TemperatureSensor"}'
rhapsody-cli --format json class view --path Sensors/TemperatureSensor
rhapsody-cli class list --path Sensors
rhapsody-cli class link --path Sensors/TemperatureSensor --add BaseSensor
rhapsody-cli class update --path Sensors/TemperatureSensor '{"isAbstract":true}'
rhapsody-cli class delete --path Sensors/TemperatureSensor
```

#### Attribute, Operation, and Port Management

`attribute`, `operation`, and `port` share the same argument shape (`--path` to the owning classifier, `--name` or `--guid` to identify the member, and an inline/`--input` JSON payload):

```bash
rhapsody-cli attribute create --path Sensors/TemperatureSensor '{"name":"threshold","type":"int"}'
rhapsody-cli operation create --path Sensors/TemperatureSensor '{"name":"readValue"}'
rhapsody-cli port create --path Sensors/TemperatureSensor '{"name":"clientPort"}'

rhapsody-cli attribute list --path Sensors/TemperatureSensor
rhapsody-cli attribute update --path Sensors/TemperatureSensor --name threshold '{"isStatic":true}'
rhapsody-cli attribute delete --path Sensors/TemperatureSensor --name threshold
```

#### Diagnostics and Introspection

```bash
rhapsody-cli --format json doctor          # environment checks; exit 3 on critical failure
rhapsody-cli --format json help            # command catalog from the live registry
rhapsody-cli schema IRPApplication.checkModel   # offline COM member lookup
rhapsody-cli config init --timeout 30 --hidden-ui
```

#### Search, Model Check and Code Generation

```bash
rhapsody-cli model search Temperature --type Class --ignore-case
rhapsody-cli --format json model check     # exit 1 when errors are reported
rhapsody-cli codegen generate --dry-run    # print the planned call, no COM
rhapsody-cli codegen generate --scope Sensors/TemperatureSensor
rhapsody-cli codegen build
rhapsody-cli codegen clean --dry-run
```

#### Reports, Requirements, History and Diagrams

```bash
rhapsody-cli report generate --template report.tpl --file out.html --dry-run
rhapsody-cli --format json requirement get-by-id REQ-001 --first
rhapsody-cli history undo
rhapsody-cli history redo
rhapsody-cli diagram export --path Sensors/MyDiagram --file out.emf --split

Draw a whole sequence or SysML block diagram from a single plan document
(JSON for agents, YAML for humans; format inferred from the extension).
`--print-schema` publishes the plan contract, `--dry-run` validates the plan
offline (no COM), and results report each lifeline/block/message as
`created` or `resolved`. Element references (`lifelines[].class`, block
`name`) take a bare name resolved against the `--path` package or a full
`::` path (e.g. `Common::Logger`) to an existing element — full paths are
never created, and every must-exist reference is validated before anything
is drawn:

```bash
rhapsody-cli sequence-diagram draw --path Sensors --plan seq.json --print-schema
rhapsody-cli sequence-diagram draw --path Sensors --plan seq.yaml --yes
rhapsody-cli block-diagram draw --path Blocks --plan bdd.yaml --yes
```
```

#### YAML Exchange

One surface covers both scopes with schema version 3 (the importer still
accepts v1 and v2). `--path` selects a package subtree; without it the whole
project root is exchanged. Every metaclass round-trips: 19 curated element
types carry their type-specific fields, and every other element is exchanged
as `name`, `type` and nested `children` with its stereotypes, tags and
description.

```bash
# Package subtree
rhapsody-cli export --path Sensors --file sensors.yaml --force
rhapsody-cli import --path Sensors --file sensors.yaml --yes

# Whole active project (no --path)
rhapsody-cli export --file project.yaml
rhapsody-cli import --file project.yaml --dry-run

# Pipe-friendly: '-' means stdout on export, stdin on import
rhapsody-cli export --path Sensors --file - | rhapsody-cli import --file - --yes
```

> **Breaking:** `project export` and `project import` were removed. Run
> `rhapsody-cli export --file ...` and `rhapsody-cli import --file ...`
> instead — without `--path` they already target the project root.

`import` validates the whole document before creating anything, saves by
default (`--no-save` opts out), and reports `created`, `found`, `skipped`,
`unresolved` references and `saved`; `--strict` turns any unresolved reference
into exit 1. A `type` Rhapsody refuses is skipped with a warning and the rest
of the document is still imported.

### Command Options

`--verbose`/`-v` and `--format {table,json,csv}` are **global** and must be
specified **before** the command:

```bash
rhapsody-cli --format json class list --path Sensors
rhapsody-cli --format json -v package view --path Sensors
```

Putting them after the command is an argparse error (exit 2). Success payloads
go to stdout as bare data; with `--format json`, failures emit
`{"ok": false, "error": {"category", "message", "hint"}}` on stderr. Exit codes:
`0` success, `1` execution failure, `2` usage/validation, `3` doctor critical,
`130` interrupted.

Destructive commands (`delete`, `close`, `import`, `report generate`,
`diagram export`) and the diagram draw commands (`sequence-diagram draw`,
`block-diagram draw`) support `--dry-run` to preview and `--yes` to confirm
non-interactively; without `--yes` a piped/agent run exits 2 instead of
blocking on a prompt.

### Multi-Instance Support

```python
from rhapsody_cli import RhapsodyApplication

# Manage multiple simultaneous Rhapsody instances via connect()
# (attach()/launch() are internal; connect() is the public entry point)
app1 = RhapsodyApplication.connect(attach_only=True)  # Attach to a running instance
app2 = RhapsodyApplication.connect()                  # Attach, or launch a new one if none running

project1 = app1.open_project("project1.rpy")
project2 = app2.open_project("project2.rpy")

# Each instance operates independently
```

## Development

### Running Tests

```bash
# Run all unit tests (no Rhapsody installation required)
pytest tests/unit

# Run with coverage
pytest --cov=rhapsody_cli --cov-report=html

# Run integration tests (requires running Rhapsody with open project)
pytest tests/integration
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type check
mypy src/ tests/

# All checks in one
pytest && ruff check src/ tests/ && black --check src/ tests/ && mypy src/ tests/
```

### Test Coverage

- **1621 unit tests** covering all wrapped methods and edge cases
- **Mocked COM objects** (`tests/unit/models/fakes.py`) - no Rhapsody installation required
- **Integration tests** for real COM automation verification
- **Branch coverage** tracking with 80% minimum threshold

### Generating API Validation Reports (`docs/reports/<java.package.path>/*_api_report.md`)

Every wrapped interface has a committed parity report — `docs/reports/<java.package.path>/<IRPInterface>_api_report.md` — grouped by its declared Java package. Each report compares three sources for each member: the Java API (`docs/java_api`), the pywin32-exposed COM member (name and method/property shape), and the Python wrapper. The committed catalog `docs/reports/pywin32_authority.json` is the single source of truth for COM member names and shapes; the reports also carry `## Expected Binding Differences` (accepted, informational) and `## Wrapper Backlog` sections so that `## Comparison details` stays at zero actionable rows.

#### Prerequisites

1. `pip install -e ".[dev,cli]"` (from the repository root)
2. **JavaDoc HTML tree** at `docs/java_api/<java.package.path>/` — gitignored and machine-local; both `--source` modes need it to resolve Java members
3. For `--source typelib` only: Windows with a licensed Rhapsody installation (the registered `Rhapsody2 1.0 Type Library`) and `pywin32`
4. For `--source authority` only: the committed catalog must contain the interface

#### Windows Workflow (authoritative)

```bash
# 1. Export the pywin32 catalog (name -> method/property kind per interface)
#    from the registered Rhapsody2 1.0 type library
python scripts/pywin32_authority.py --source typelib

# 2. Generate/refresh one interface's report (writes
#    docs/reports/com/telelogic/rhapsody/core/IRPClass_api_report.md and exits per the rules below)
python scripts/validate_model_api.py IRPClass --source typelib --path docs/reports
```

#### Offline Workflow (macOS/Linux or no Rhapsody)

```bash
# Generate/refresh one report using the committed pywin32 catalog
python scripts/validate_model_api.py IRPClass --source authority --path docs/reports

# If the catalog lacks an interface, rebuild it from the committed reports
python scripts/pywin32_authority.py --source reports
```

For a per-class sync run, use the rhapsody-sync wrapper instead — it adds JavaDoc/package resolution and offline-evidence blockers on top of the same validator:

```bash
python .agents/skills/rhapsody-sync/scripts/validate_interface.py IRPClass --source authority
```

#### Exit Codes and Commit Rules

| Exit | Meaning |
|------|---------|
| `0` | Zero actionable deviations — the goal; commit the report together with the wrapper changes it validates |
| `1` | Actionable deviations found — fix them (see `## Comparison details` and `## AI Fix Guidance`), then regenerate |
| `2` | Setup failure — missing JavaDoc tree, missing catalog entry, or (typelib mode) missing registered type library |

Regenerated package-organized reports and a refreshed `pywin32_authority.json` are committed in the same change as the wrapper edits they justify. Do not hand-edit the generated `*_api_report.md` files; in `pywin32_authority.json` the `catalog` section is generated, while the `documented_aliases` / `documented_unavailable` exception maps are maintained by hand.

## Architecture

### Core Design

The package follows a systematic wrapping pattern:

1. **Connection Layer**: `RhapsodyApplication` manages COM connections
2. **Wrapping Pattern**: Each wrapper stores `_com` and delegates all calls
3. **Type Registry**: Central registry maps Rhapsody types to Python wrappers
4. **Automatic Fallback**: Unknown types fall back to generic `IRPModelElement`
5. **Collection Wrapping**: `IRPCollection` provides Pythonic iteration

### Class Hierarchy

Mirrors the Rhapsody Java API hierarchy:

```
IRPModelElement (wraps IRPModelElement - base for all model elements; canonical package)
└─ IRPUnit (wraps IRPUnit - elements that can be saved as files)
   ├─ IRPProject (wraps IRPProject)
   ├─ IRPPackage (wraps IRPPackage)
   ├─ IRPClassifier (wraps IRPClassifier)
   │  ├─ IRPClass (wraps IRPClass)
   │  ├─ RPActor (wraps IRPActor)
   │  ├─ IRPUseCase (wraps IRPUseCase)
   │  └─ ... (15+ classifier types)
   └─ ... (96 total wrapped element types)
```

### Adding New Element Types

Supporting new Rhapsody element types is mechanical:

1. Define a wrapper class inheriting from the appropriate base
2. Implement methods delegating to `self._com`
3. Register in the type registry with `IRPModelElement.register_wrapper()`
4. Add unit tests following the established pattern

## Documentation

### Building Documentation Locally

The project uses **Sphinx** with the **ReadTheDocs theme** to generate comprehensive documentation including API reference, user guides, and examples.

#### Install Documentation Dependencies

```bash
pip install -r docs/requirements.txt
```

This installs:
- `sphinx>=4.0.0` - Documentation generator
- `sphinx-rtd-theme>=1.0.0` - ReadTheDocs theme
- `myst-parser>=0.18.0` - Markdown support for Sphinx

#### Generate HTML Documentation

```bash
# Navigate to docs directory
cd docs

# Build HTML documentation
make html

# On Windows (PowerShell)
.\make.bat html
```

The generated documentation will be in `docs/_build/html/`.

#### View Documentation Locally

```bash
# Open the main documentation page
start docs/_build/html/index.html        # Windows
open docs/_build/html/index.html         # macOS
xdg-open docs/_build/html/index.html     # Linux
```

#### Alternative Build Formats

```bash
# Build PDF documentation (requires LaTeX)
make latexpdf

# Build coverage report (checks documentation coverage)
make coverage

# View all available build formats
make help
```

#### Documentation Structure

- **Design Document**: `docs/superpowers/specs/2026-07-06-rhapsody-cli-com-api-design.md`
- **API Reference**: `docs/api/` - auto-generated from docstrings using Sphinx autodoc
- **User Guide**: `docs/user_guide/` - comprehensive usage tutorials
- **Examples**: `docs/examples/` - advanced workflow examples
- **Code Guidelines**: `docs/CODE_GUIDELINES.md` - development standards

#### Deploying to ReadTheDocs

To deploy documentation to [ReadTheDocs.io](https://readthedocs.io):

1. **Create ReadTheDocs Project**: Import your GitHub repository at https://readthedocs.io
2. **Configure Build Settings**:
   - Python interpreter: Python 3.x
   - Requirements file: `docs/requirements.txt`
   - Configuration file: `docs/conf.py`
3. **Enable Auto-Build**: ReadTheDocs automatically rebuilds on every push to main branch
4. **Access Online Docs**: Your documentation will be available at `https://rhapsody-cli.readthedocs.io`

#### Sphinx Configuration Features

The `docs/conf.py` configuration includes:
- **Autodoc extension**: Automatically generates API docs from Python docstrings
- **Napoleon extension**: Parses Google-style and NumPy-style docstrings
- **Myst parser**: Enables Markdown support alongside reStructuredText
- **Intersphinx**: Links to Python standard library documentation
- **Coverage checking**: Validates all modules are documented
- **Type hints**: Displays type annotations in documentation

## Supported Rhapsody Elements

The package currently wraps **96 element types** including:

**Containment Elements**: Project, Package, Profile, Module, Configuration, Node, Component, ComponentInstance, Collaboration

**Classifier Elements**: Class, Actor, UseCase, InterfaceItem, Stereotype, Statechart, Operation, AssociationClass

**Relation Elements**: Relation, Instance, Dependency, Generalization, Hyperlink, AssociationRole

**Leaf Elements**: Attribute, Tag, Requirement, Variable, Annotation, Constraint, EnumerationLiteral, Diagram, Comment

Plus **hundreds of generic methods** from `IRPModelElement` available on all element types.

## Contributing

See [Contributing Guide](docs/contributing.rst) for:

- Code style guidelines
- Test requirements
- Documentation standards
- Pull request process

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Changelog

### Unreleased

- **Breaking**: `import` now defaults to `--mode merge` — live values win and the YAML only fills empty fields; matching diagrams are merged additively instead of deleted and recreated. Scripts that rely on overwrite/replace behavior must pass `--mode apply`.
- **Added**: `import --file` accepts several documents at once (`--file a.yaml --file b.json`); they are validated per file, unioned (same elements merged, conflicting field values reported and the command aborted before anything is created), and imported in one pass.
- **Added**: progress logging on import and export (start, per-top-level, completion) via the logger — stderr plus logfile, so piped stdout stays clean.
- **Added**: readable grouped results — a counts table (`created/found/filled/kept/skipped`) plus Warnings/Unresolved (import) and Skipped (export) sections; `--format json/csv` payloads are unchanged apart from the additive `mode`/`filled`/`files` keys.

### v0.3.1 (2026-12-08)

- **Fixed**: import now defers classifier references and port-contract writes to a final pass so forward references bind without warnings; typed composition objects use `other_class` instead of reassigning `of_class`
- **Fixed**: live tests always launch a fresh Rhapsody instance instead of attaching to a stale one, which caused RPC `0x800706be` failures during COM calls and project cleanup
- **Fixed**: escaped `%TEMP%` in the demo `--keep` help string so argparse no longer raises a formatting error
- **Added**: `demo classifier` and `demo set-tag` walkthroughs with dedicated documentation pages
- **Changed**: enforced class-based architecture across `src/` — moved module-level behavior, constants and loggers onto owning classes and removed `getattr` fallbacks from CLI actions
- **Changed**: exchange exporters read `Argument` / `Generalization` members through typed handlers; documented the two sanctioned dynamic-attribute waivers in the coding guidelines
- **Updated**: wrapper parity checklists record cast targets; coding guidelines cover function-local imports and dynamic attribute access

### v0.3.0 (2026-12-07)

- **Breaking**: Removed the `project export` and `project import` subcommands; the root `export` / `import` commands cover the same scope (`--path` omitted targets the project root)
- **Added**: `export` / `import` exchange every metaclass (schema version 3); 19 curated element types keep their type-specific fields and every other element round-trips as `name`, `type` and nested `children`
- **Added**: the element `description` round-trips for every element type
- **Added**: `import` validates the whole document before creating anything and reports `skipped`; `--dry-run` counts nested elements
- **Fixed**: tags were never exported (`IRPTag` exposes `value`, not `get_value`)
- **Fixed**: associations were dropped as "unsupported metaclass" (Rhapsody reports `Association` / `AssociationEnd`, not `Relation`)
- **Fixed**: re-importing package-level global functions created duplicates

### v0.2.1 (2026-07-26)

- **Fixed**: Resolved all mypy type annotation errors in formatters and test files for strict type checking
- **Fixed**: Corrected lazy import placement to comply with coding rules (moved to file beginning)
- **Fixed**: Resolved coding rule violations across entire source codebase
- **Improved**: Enhanced integration/system test GUI visibility and session management
- **Improved**: Applied black formatting to test fixture files for consistent code style
- **Updated**: Documentation and coding guidelines now include comprehensive best practices
- **Quality**: Test suite now passes strict mypy validation across all Python versions

### v0.2.0 (2026-07-20)

- **Breaking**: Renamed all wrapper methods from camelCase to snake_case (`addClass` → `add_class`, `getName` → `get_name`, etc.) for consistent Pythonic naming
- **Breaking**: Removed the generic `element` and `io` command groups in favor of dedicated per-type commands
- Added `package`, `class`, `operation`, `attribute`, and `port` command groups, each with `create`/`list`/`view`/`delete` subcommands (plus `update` for `package` and `class`, and `link` for `class` generalization)
- Added `RPPort` wrapper and `RPClassifier.add_port()` convenience method
- Added `export` and `import` command groups with `project`/`package` subcommands for YAML-based model exchange (RhapsodyExporter / RhapsodyImporter)
- Expanded wrapped element coverage from 50+ to **96** element types
- Enhanced package duplicate detection with clearer, user-friendly error messages
- Refactored CLI error handling to use logger + `CliExecutionError` instead of `print()`/`sys.exit()`
- Various Sphinx documentation and build-warning fixes

### v0.1.0 (2026-07-09)

- Initial release with 50+ wrapped Rhapsody element types
- Complete CLI tools for element, project, and I/O operations
- Multi-level path navigation with `/` and `\` separator support
- Comprehensive test suite (554 unit tests) with mocked COM objects
- Strict type checking with mypy
- Sphinx documentation with API reference and user guides

## Limitations

- **Windows-only**: Rhapsody COM automation is Windows-only
- **Requires Rhapsody License**: Actual COM calls require licensed Rhapsody installation
- **Not all 160+ interfaces**: Core ~50 types wrapped; others fall back to generic wrapper
- **No Design Manager**: Deprecated Design Manager features not supported

## Comparison with Rhapsody Java API

| Aspect | Java API | rhapsody-cli |
|--------|----------|--------------|
| Method Names | `getName()` | `get_name()` ✓ |
| Class Hierarchy | `IRPClass extends IRPClassifier` | `IRPClass(IRPClassifier)` ✓ |
| Collections | `IRPCollection` | `IRPCollection` ✓ |
| Error Handling | COM errors | `RhapsodyRuntimeException` ✓ |
| Type Safety | Checked at compile | mypy strict mode ✓ |
| Testing | Requires Rhapsody | Mocked COM objects ✓ |

## Support

- **Issues**: GitHub Issues for bug reports and feature requests
- **Documentation**: Full API docs at `docs/api/` and user guide at `docs/user_guide/`
- **Examples**: Advanced usage patterns in `docs/examples/`