"""Tests for the project-local Rhapsody sync helpers."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Optional, Tuple

import pytest

SKILL_ROOT = Path(__file__).resolve().parents[1]
SYNC_TOOLS_PATH = SKILL_ROOT / "scripts" / "sync_tools.py"

_REPORT_PACKAGE_PARTS = ("com", "telelogic", "rhapsody", "core")


def _report_path(reports_root: Path, interface_name: str) -> Path:
    return reports_root / Path(*_REPORT_PACKAGE_PARTS) / f"{interface_name}_api_report.md"


_VALID_RST_API_REFERENCE = (
    "API reference\n"
    "-------------\n\n"
    ".. autofunction:: rhapsody_cli.models.com.telelogic.rhapsody.core.model_thing.get_value\n\n"
    ".. autofunction:: rhapsody_cli.models.com.telelogic.rhapsody.core.model_thing.add_example\n"
)


def _load_sync_tools() -> ModuleType:
    if not SYNC_TOOLS_PATH.is_file():
        pytest.fail("skill-local sync_tools.py is missing")
    module_name = "rhapsody_sync_skill_sync_tools"
    if module_name in sys.modules:
        return sys.modules[module_name]
    spec = importlib.util.spec_from_file_location(module_name, SYNC_TOOLS_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _write_fixture_project(root: Path, rst_deviations: str, with_tests: bool = True) -> Path:
    package_parts = ("com", "telelogic", "rhapsody", "core")
    java_dir = root / "docs" / "java_api" / Path(*package_parts)
    wrapper_dir = root / "src" / "rhapsody_cli" / "models" / Path(*package_parts)
    java_dir.mkdir(parents=True)
    wrapper_dir.mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "scripts" / "validate_model_api.py").write_text("", encoding="utf-8")
    (root / "docs" / "reports").mkdir(parents=True)
    (root / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPThing": {}}}', encoding="utf-8")
    (java_dir / "IRPThing.html").write_text("<html>IRPThing</html>", encoding="utf-8")
    (wrapper_dir / "model_thing.py").write_text(
        "class RPThing:\n    def get_value(self) -> int:\n        return 0\n\n    def add_example(self, name: str) -> None:\n        pass\n\n    def _helper(self) -> None:\n        pass\n",
        encoding="utf-8",
    )
    (root / "docs" / "requirements" / Path(*package_parts)).mkdir(parents=True)
    (root / "docs" / "requirements" / Path(*package_parts) / "model_thing.md").write_text("RPThing wraps IRPThing\n", encoding="utf-8")
    (root / "docs" / "api" / Path(*package_parts)).mkdir(parents=True)
    if with_tests:
        for test_base in ("unit", "integration"):
            test_dir = root / "tests" / test_base / "models" / Path(*package_parts)
            test_dir.mkdir(parents=True)
            (test_dir / "test_model_thing.py").write_text("RPThing\n", encoding="utf-8")
    package_name = ".".join(package_parts)
    canonical_import = "rhapsody_cli.models." + package_name + ".model_thing"
    rst = (
        ".. _rhapsody-java-interface-IRPThing:\n\n"
        "IRPThing — RPThing\n"
        "------------------\n\n"
        f"Java package: ``{package_name}``\n\n"
        "JavaDoc description: Example model element.\n\n"
        "Python wrapper: ``RPThing``\n\n"
        f"Canonical Python import: ``{canonical_import}``\n\n"
        f"{rst_deviations}\n"
    )
    (root / "docs" / "api" / Path(*package_parts) / "model_thing.rst").write_text(rst, encoding="utf-8")
    return root


def _write_report(root: Path, java_package: Optional[str] = "com.telelogic.rhapsody.core") -> Path:
    report = _report_path(root / "docs" / "reports", "IRPThing")
    report.parent.mkdir(parents=True)
    java_package_line = f"- Java package: `{java_package}`\n" if java_package else ""
    report.write_text(
        "# Rhapsody API Validation: IRPThing\n\n"
        "## Summary\n"
        f"{java_package_line}"
        "- Target wrapper: `RPThing` (`src/rhapsody_cli/models/com/telelogic/rhapsody/core/model_thing.py`)\n\n"
        "## Comparison details\n\n"
        "| Python model wrapper | Java API | pywin32 | Comparison status | Recommended change |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| get_value() -> getValue | getValue (method) | getValue (method) | SIGNATURE_MISMATCH | Review mapping. |\n\n"
        "## Expected Binding Differences\n\n"
        "| Python model wrapper | Java API | pywin32 | Status | Recommended change |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| — | addExample (method) | — | JAVA_ONLY_MEMBER | Verify COM support. |\n",
        encoding="utf-8",
    )
    return report


def test_finds_project_root_from_skill_scripts_directory(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    (root / "scripts").mkdir(parents=True)
    (root / "scripts" / "validate_model_api.py").write_text("", encoding="utf-8")
    (root / "docs" / "java_api").mkdir(parents=True)
    start = root / ".agents" / "skills" / "rhapsody-sync" / "scripts"
    start.mkdir(parents=True)

    assert tools.find_project_root(start) == root


def test_api_report_path_uses_the_java_package_from_javadoc(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)

    report = tools.api_report_path(root, "IRPThing")

    assert report == root / "docs" / "reports" / "com" / "telelogic" / "rhapsody" / "core" / "IRPThing_api_report.md"


def test_api_report_path_finds_package_report_without_javadoc(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    report = root / "docs" / "reports" / "org" / "example" / "rhapsody" / "IRPThing_api_report.md"
    report.parent.mkdir(parents=True)
    report.write_text("# Rhapsody API Validation: IRPThing\n", encoding="utf-8")

    assert tools.api_report_path(root, "IRPThing") == report


def test_builds_validator_command_using_existing_project_script(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    reports = root / "docs" / "reports"

    command = tools.build_validator_command(root, "com.telelogic.rhapsody.core.IRPThing", "authority", reports)

    assert command[1] == str(root / "scripts" / "validate_model_api.py")
    assert command[2] == "IRPThing"
    assert command[command.index("--source") + 1] == "authority"
    assert command[command.index("--path") + 1] == str(reports)


def test_parses_public_wrapper_members() -> None:
    """API-reference coverage is defined over the wrapper's public members:
    public methods and properties, no underscore-private, no dunders."""
    tools = _load_sync_tools()
    source = (
        "class RPThing:\n"
        "    def get_value(self) -> int:\n"
        "        return 0\n\n"
        "    @property\n"
        "    def kind(self) -> str:\n"
        '        return ""\n\n'
        "    def add_example(self, name: str) -> None:\n"
        "        pass\n\n"
        "    def _helper(self) -> None:\n"
        "        pass\n\n"
        "    def __repr__(self) -> str:\n"
        '        return ""\n'
    )

    assert tools.parse_wrapper_public_members(source, "RPThing") == ["add_example", "get_value", "kind"]


def test_verifier_reports_undocumented_public_member(tmp_path: Path) -> None:
    """The RST page is an API reference: every public wrapper member must be
    documented, regardless of the report's deviation tables."""
    tools = _load_sync_tools()
    root = _write_fixture_project(
        tmp_path / "repo",
        ".. autofunction:: rhapsody_cli.models.com.telelogic.rhapsody.core.model_thing.get_value\n",
    )
    report = _write_report(root)

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("add_example" in issue for issue in issues)
    assert not any("get_value" in issue and "omits" in issue for issue in issues)


def test_verifier_accepts_package_requirements_and_complete_api_reference(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)
    report = _write_report(root)

    assert tools.verify_sync_artifacts(root, "IRPThing", report) == []


def test_parses_java_package_from_report() -> None:
    tools = _load_sync_tools()
    report = "# Rhapsody API Validation: IRPThing\n\n## Summary\n- Java package: `com.telelogic.rhapsody.core`\n"

    assert tools.parse_report_java_package(report) == "com.telelogic.rhapsody.core"


def test_verifier_reports_missing_java_package(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)
    report = _write_report(root, java_package=None)

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("Java package" in issue and "missing" in issue.lower() for issue in issues)


def test_verifier_reports_java_package_mismatch(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)
    report = _write_report(root, java_package="com.example.other")

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("com.example.other" in issue and "com.telelogic.rhapsody.core" in issue for issue in issues)


def test_irpclass_report_declares_java_package() -> None:
    tools = _load_sync_tools()
    # Resolve the repo root without the docs/java_api marker: this check validates a
    # committed offline artifact and must run on machines without the JavaDoc tree.
    root = next(
        candidate for candidate in SYNC_TOOLS_PATH.parents if (candidate / "scripts" / "validate_model_api.py").is_file() and _report_path(candidate / "docs" / "reports", "IRPClass").is_file()
    )
    report = _report_path(root / "docs" / "reports", "IRPClass")

    assert tools.parse_report_java_package(report.read_text(encoding="utf-8")) == "com.telelogic.rhapsody.core"


def test_offline_blocker_exits_without_report_and_catalog(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    reports = tmp_path / "docs" / "reports"
    reports.mkdir(parents=True)
    (reports / "pywin32_authority.json").write_text('{"catalog": {"IRPClass": {}}}', encoding="utf-8")

    blocker = tools.offline_authority_blocker(tmp_path, "IRPState")

    assert blocker is not None
    assert "docs/reports/com/telelogic/rhapsody/core/IRPState_api_report.md" in blocker
    assert "--source typelib" in blocker


def test_offline_blocker_asks_for_rebuild_when_report_exists(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    reports = tmp_path / "docs" / "reports"
    reports.mkdir(parents=True)
    (reports / "pywin32_authority.json").write_text('{"catalog": {"IRPClass": {}}}', encoding="utf-8")
    _report_path(reports, "IRPState").parent.mkdir(parents=True)
    _report_path(reports, "IRPState").write_text("# Rhapsody API Validation: IRPState\n", encoding="utf-8")

    blocker = tools.offline_authority_blocker(tmp_path, "IRPState")

    assert blocker is not None
    assert "--source reports" in blocker


def test_offline_blocker_clear_when_catalog_covers_interface(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    reports = tmp_path / "docs" / "reports"
    reports.mkdir(parents=True)
    (reports / "pywin32_authority.json").write_text('{"catalog": {"IRPState": {}}}', encoding="utf-8")

    assert tools.offline_authority_blocker(tmp_path, "IRPState") is None


def test_offline_blocker_exits_when_snapshot_file_missing(tmp_path: Path) -> None:
    tools = _load_sync_tools()

    blocker = tools.offline_authority_blocker(tmp_path, "IRPState")

    assert blocker is not None
    assert "docs/reports/com/telelogic/rhapsody/core/IRPState_api_report.md" in blocker


def test_verifier_requires_unit_and_integration_test_files(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(
        tmp_path / "repo",
        _VALID_RST_API_REFERENCE,
        with_tests=False,
    )
    report = _write_report(root)

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("Unit test file not found" in issue for issue in issues)
    assert any("Integration test file not found" in issue for issue in issues)


def test_verifier_accepts_mirror_test_files_exercising_the_class(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(
        tmp_path / "repo",
        _VALID_RST_API_REFERENCE,
    )
    report = _write_report(root)

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert not any("test file" in issue for issue in issues)


def _write_application_fixture(root: Path) -> Path:
    """Fixture for an application-layer wrapper: application.py, not under models/."""
    package_parts = ("com", "telelogic", "rhapsody", "core")
    package_name = ".".join(package_parts)
    java_dir = root / "docs" / "java_api" / Path(*package_parts)
    java_dir.mkdir(parents=True)
    (java_dir / "IRPApplication.html").write_text("<html>IRPApplication</html>", encoding="utf-8")
    (root / "scripts").mkdir(parents=True)
    (root / "scripts" / "validate_model_api.py").write_text("", encoding="utf-8")
    (root / "docs" / "reports").mkdir(parents=True)
    (root / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPApplication": {}}}', encoding="utf-8")

    app_dir = root / "src" / "rhapsody_cli"
    app_dir.mkdir(parents=True)
    (app_dir / "application.py").write_text(
        'class RhapsodyApplication:\n    def get_build_no(self) -> str:\n        return ""\n\n    def connect(self) -> None:\n        pass\n\n    def _attach(self) -> None:\n        pass\n',
        encoding="utf-8",
    )
    for layer in ("unit", "integration"):
        test_dir = root / "tests" / layer
        test_dir.mkdir(parents=True)
        (test_dir / "test_application.py").write_text("RhapsodyApplication\n", encoding="utf-8")

    req_dir = root / "docs" / "requirements" / Path(*package_parts)
    req_dir.mkdir(parents=True)
    (req_dir / "irp_application.md").write_text("RhapsodyApplication wraps IRPApplication\n", encoding="utf-8")
    api_dir = root / "docs" / "api" / Path(*package_parts)
    api_dir.mkdir(parents=True)
    (api_dir / "irp_application.rst").write_text(
        ".. _rhapsody-java-interface-IRPApplication:\n\n"
        "IRPApplication\n==============\n\n"
        f"Java package: ``{package_name}``\n\n"
        "Python wrapper: ``RhapsodyApplication``\n\n"
        "Canonical Python import: ``rhapsody_cli.application``\n\n"
        "API reference\n"
        "-------------\n\n"
        ".. autofunction:: rhapsody_cli.application.RhapsodyApplication.get_build_no\n\n"
        ".. autofunction:: rhapsody_cli.application.RhapsodyApplication.connect\n",
        encoding="utf-8",
    )
    report = _report_path(root / "docs" / "reports", "IRPApplication")
    report.parent.mkdir(parents=True)
    report.write_text(
        "# Rhapsody API Validation: IRPApplication\n\n"
        "## Summary\n"
        f"- Java package: `{package_name}`\n"
        "- Target wrapper: `RhapsodyApplication` (`src/rhapsody_cli/application.py`)\n\n"
        "## Comparison details\n\n"
        "| Python model wrapper | Java API | pywin32 | Comparison status | Recommended change |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| get_build_no() -> getBuildNo | getBuildNo (method) | BuildNo (property) | COM_MEMBER_NOT_EXPOSED | Document. |\n\n"
        "## Expected Binding Differences\n\n"
        "| Python model wrapper | Java API | pywin32 | Status | Recommended change |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| — | — | — | — | — |\n\n"
        "## Wrapper Backlog\n\n"
        "| Python model wrapper | Java API | pywin32 | Status | Recommended change |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| — | someJavaOnlyMember (method) | — | MISSING_PYTHON_WRAPPER | Intentionally unsupported. |\n",
        encoding="utf-8",
    )
    return report


def test_verifier_accepts_application_layer_wrapper(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    report = _write_application_fixture(root)

    assert tools.verify_sync_artifacts(root, "IRPApplication", report) == []


def test_verifier_does_not_require_report_deviation_rows_in_rst(tmp_path: Path) -> None:
    """Deviations live in the generated report; the RST is an API reference and
    must not be required to repeat report members (backlog or otherwise)."""
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    report = _write_application_fixture(root)

    assert tools.verify_sync_artifacts(root, "IRPApplication", report) == []
    assert not hasattr(tools, "extract_deviation_members")


def test_binding_check_flags_absent_com_member(tmp_path: Path) -> None:
    """A wrapper calling a Java-named member absent from pywin32 must fail Step 8."""
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    def get_thing(self):
        return self.call_com(lambda: self._com.getThing())
"""
    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)
    assert any("getThing" in issue and "absent" in issue.lower() for issue in issues)


def test_binding_check_reports_invalid_authority_json(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    reports = tmp_path / "docs" / "reports"
    reports.mkdir(parents=True)
    (reports / "pywin32_authority.json").write_text("{", encoding="utf-8")

    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", "class IRPType:\n    pass\n")

    assert len(issues) == 1
    assert "could not read pywin32 authority catalog" in issues[0].lower()


def test_binding_check_flags_wrong_shape(tmp_path: Path) -> None:
    """A property-shaped COM member called via call_com must be flagged."""
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {"thing": "property"}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    def get_thing(self):
        return self.call_com(lambda: self._com.thing())
"""
    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)
    assert any("thing" in issue and "shape" in issue.lower() for issue in issues)


def test_binding_check_accepts_valid_bindings(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {"Thing": "method", "flag": "property"}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    def get_thing(self):
        return self.call_com(lambda: self._com.Thing())

    @property
    def flag(self):
        return self.get_com_property(self._com, "flag")

    @flag.setter
    def flag(self, value):
        self.set_com_property(self._com, "flag", value)
"""
    assert tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper) == []


def test_binding_check_flags_property_member_exposed_as_plain_method(tmp_path: Path) -> None:
    """SKILL §3: a property-shaped COM member must be surfaced as @property."""
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {"flag": "property"}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    def get_flag(self):
        return self.get_com_property(self._com, "flag")
"""
    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)
    assert any("flag" in issue and "@property" in issue for issue in issues)


def test_binding_check_flags_method_member_exposed_as_property(tmp_path: Path) -> None:
    """SKILL §3: a method-shaped COM member must not be surfaced as @property."""
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {"Thing": "method"}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    @property
    def thing(self):
        return self.call_com(lambda: self._com.Thing())
"""
    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)
    assert any("Thing" in issue and "@property" in issue for issue in issues)


def test_binding_check_flags_legacy_dual_binding_helper(tmp_path: Path) -> None:
    """SKILL §4: synced wrappers must not keep _get_method_or_property probes."""
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {"Thing": "method"}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    def get_thing(self):
        return self._get_method_or_property("Thing")
"""
    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)
    assert any("_get_method_or_property" in issue for issue in issues)


def test_binding_check_flags_direct_com_access(tmp_path: Path) -> None:
    """SKILL §3: COM members are reached only through call_com or the property helpers."""
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text('{"catalog": {"IRPType": {"Thing": "method"}}}', encoding="utf-8")
    wrapper = """
class IRPType:
    def get_thing(self):
        return self._com.Thing()
"""
    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)
    assert any("self._com.Thing" in issue for issue in issues)


def test_integration_check_allows_only_not_implemented_error() -> None:
    tools = _load_sync_tools()
    ok = """
def test_stub():
    with pytest.raises(NotImplementedError):
        wrapper.java_only_method()
"""
    assert tools.verify_integration_exception_catches(ok) == []


def test_integration_check_allows_rhapsody_deprecated_exception() -> None:
    tools = _load_sync_tools()
    ok = """
def test_deprecated_stub():
    with pytest.raises(RhapsodyDeprecatedException):
        wrapper.deprecated_method()
"""
    assert tools.verify_integration_exception_catches(ok) == []


def test_integration_check_flags_disallowed_exceptions() -> None:
    tools = _load_sync_tools()
    bad = """
def test_a():
    with pytest.raises(AttributeError):
        wrapper.method()
def test_b():
    with pytest.raises(RhapsodyRuntimeException):
        wrapper.method()
def test_c():
    with pytest.raises((TypeError, ValueError)):
        wrapper.method()
"""
    issues = tools.verify_integration_exception_catches(bad)
    assert len(issues) == 3
    assert any("AttributeError" in i for i in issues)
    assert any("RhapsodyRuntimeException" in i for i in issues)
    assert any("TypeError" in i and "ValueError" in i for i in issues)


def test_deprecated_stub_evidence_accepts_java_api_deprecated_binding(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    (root / "docs" / "reports" / "sync-todo").mkdir(parents=True)
    authority_path = root / "docs" / "reports" / "pywin32_authority.json"
    authority_path.write_text(
        '{"catalog": {"IRPThing": {"oldThing": "method"}}, "java_api_deprecated": {"IRPThing": ["oldThing"]}}',
        encoding="utf-8",
    )
    (root / "docs" / "reports" / "sync-todo" / "index.md").write_text(
        """# Ledger

## RhapsodyDeprecatedException stubs

| Interface | Python member | COM member | Basis | Evidence | Approved |
| --- | --- | --- | --- | --- | --- |
| IRPThing | `old_thing` | `oldThing` | java-api-deprecated | Java API probe: Rhapsody deprecated API. | 2026-12-04 |
""",
        encoding="utf-8",
    )
    wrapper = '''
class IRPThing:
    def old_thing(self, name: str) -> None:
        """Java API probe reports Rhapsody deprecated API.

        Reference:
            com.telelogic.rhapsody.core.IRPThing::oldThing(java.lang.String name)
        """
        raise RhapsodyDeprecatedException("old_thing is deprecated")
'''
    test_source = """import pytest

def test_old_thing():
    with pytest.raises(RhapsodyDeprecatedException):
        wrapper.old_thing('model-name')
"""
    unit = root / "tests" / "unit" / "test_irp_thing.py"
    integration = root / "tests" / "integration" / "test_irp_thing.py"
    unit.parent.mkdir(parents=True)
    integration.parent.mkdir(parents=True)
    unit.write_text(test_source, encoding="utf-8")
    integration.write_text(test_source, encoding="utf-8")

    assert tools.verify_deprecated_evidence(root, "IRPThing", wrapper, unit, integration) == []

    ledger = root / "docs" / "reports" / "sync-todo" / "index.md"
    ledger.write_text(ledger.read_text(encoding="utf-8").replace("Java API probe: Rhapsody deprecated API.", "Java API probe returned Unspecified error."), encoding="utf-8")
    issues = tools.verify_deprecated_evidence(root, "IRPThing", wrapper, unit, integration)
    assert any("exact 'Rhapsody deprecated API'" in issue for issue in issues)


def test_deprecated_stub_evidence_requires_integration_assertion(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    (root / "docs" / "reports" / "sync-todo").mkdir(parents=True)
    (root / "docs" / "reports" / "pywin32_authority.json").write_text(
        '{"catalog": {"IRPThing": {"oldThing": "method"}}, "java_api_deprecated": {"IRPThing": ["oldThing"]}}',
        encoding="utf-8",
    )
    (root / "docs" / "reports" / "sync-todo" / "index.md").write_text(
        """# Ledger

## RhapsodyDeprecatedException stubs

| Interface | Python member | COM member | Basis | Evidence | Approved |
| --- | --- | --- | --- | --- | --- |
| IRPThing | `old_thing` | `oldThing` | java-api-deprecated | Java API probe: Rhapsody deprecated API. | 2026-12-04 |
""",
        encoding="utf-8",
    )
    wrapper = '''
class IRPThing:
    def old_thing(self, name: str) -> None:
        """Java API probe reports Rhapsody deprecated API.

        Reference:
            com.telelogic.rhapsody.core.IRPThing::oldThing(java.lang.String name)
        """
        raise RhapsodyDeprecatedException("old_thing is deprecated")
'''
    unit = root / "tests" / "unit" / "test_irp_thing.py"
    integration = root / "tests" / "integration" / "test_irp_thing.py"
    unit.parent.mkdir(parents=True)
    integration.parent.mkdir(parents=True)
    assertion = """import pytest
def test_old_thing():
    with pytest.raises(RhapsodyDeprecatedException):
        wrapper.old_thing('model-name')
"""
    unit.write_text(assertion, encoding="utf-8")
    integration.write_text("def test_old_thing():\n    assert True\n", encoding="utf-8")

    issues = tools.verify_deprecated_evidence(root, "IRPThing", wrapper, unit, integration)

    assert any("integration" in issue and "old_thing" in issue for issue in issues)


def test_integration_check_flags_try_except_handlers() -> None:
    """Section 5 forbids try/except in integration test bodies: a caught
    failure masquerades as a pass. try/finally cleanup stays allowed."""
    tools = _load_sync_tools()
    bad = """
def test_a():
    try:
        assert wrapper.method() is not None
    except Exception:
        pass
"""
    issues = tools.verify_integration_exception_catches(bad)
    assert len(issues) == 1
    assert "try/except" in issues[0]


def test_integration_check_allows_try_finally_cleanup() -> None:
    """try/finally cleanup without an except clause catches nothing; the
    canonical mirrored integration tests rely on it, and the documented
    NotImplementedError stub assertion stays permitted."""
    tools = _load_sync_tools()
    ok = """
def test_a():
    element = package.add_element("x")
    try:
        assert element is not None
    finally:
        element.delete_from_project()
    with pytest.raises(NotImplementedError):
        wrapper.java_only_method()
"""
    assert tools.verify_integration_exception_catches(ok) == []


def test_signature_arity_mismatch_detected(tmp_path: Path) -> None:
    """A wrapper call with wrong arg count is reported against pywin32 signatures."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("valmod", SYNC_TOOLS_PATH.parents[4] / "scripts" / "validate_model_api.py")
    assert spec is not None and spec.loader is not None
    val = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(val)
    signatures = {"FindThing": {"count": 2, "names": ["a", "b"], "types": ["str", "str"], "codes": [8, 8]}}
    arities = {"FindThing": [1]}
    rows = val.build_signature_rows({"FindThing": {"find_thing() -> FindThing"}}, signatures, arities, {})
    assert any("SIGNATURE_ARITY_MISMATCH" in r[3] for r in rows)


def test_signature_type_mismatch_detected(tmp_path: Path) -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location("valmod2", SYNC_TOOLS_PATH.parents[4] / "scripts" / "validate_model_api.py")
    assert spec is not None and spec.loader is not None
    val = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(val)
    signatures = {"SetThing": {"count": 1, "names": ["v"], "types": ["str"], "codes": [8]}}
    arities = {"SetThing": [1]}
    arg_types = {"SetThing": ["int"]}
    rows = val.build_signature_rows({"SetThing": {"set_thing() -> SetThing"}}, signatures, arities, arg_types)
    assert any("SIGNATURE_TYPE_MISMATCH" in r[3] for r in rows)


def test_verify_wrapper_bindings_flags_arity_mismatch(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    """Step 8 enforces the signature arity the skill documents: a wrapper
    calling an exposed member with the wrong argument count fails."""
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text(
        '{"catalog": {"IRPType": {"FindThing": "method"}}, "signatures": {"IRPType": {"FindThing": {"count": 2, "names": ["a", "b"], "types": ["str", "str"], "codes": [8, 8]}}}}',
        encoding="utf-8",
    )
    wrapper = """
class IRPType:
    def find_thing(self, a):
        return self.call_com(lambda: self._com.FindThing(a))
"""

    issues = tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper)

    assert any("arity" in issue.lower() and "FindThing" in issue for issue in issues)


def test_verify_wrapper_bindings_accepts_matching_arity(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text(
        '{"catalog": {"IRPType": {"FindThing": "method"}}, "signatures": {"IRPType": {"FindThing": {"count": 2, "names": ["a", "b"], "types": ["str", "str"], "codes": [8, 8]}}}}',
        encoding="utf-8",
    )
    wrapper = """
class IRPType:
    def find_thing(self, a, b):
        return self.call_com(lambda: self._com.FindThing(a, b))
"""

    assert tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper) == []


def test_verify_wrapper_bindings_skips_arity_when_signature_absent(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    """Without a committed signature for the member there is no arity
    evidence — the binding check stays limited to existence and shape."""
    (tmp_path / "docs" / "reports").mkdir(parents=True)
    (tmp_path / "docs" / "reports" / "pywin32_authority.json").write_text(
        '{"catalog": {"IRPType": {"FindThing": "method"}}}',
        encoding="utf-8",
    )
    wrapper = """
class IRPType:
    def find_thing(self, a):
        return self.call_com(lambda: self._com.FindThing(a))
"""

    assert tools.verify_wrapper_bindings(tmp_path, "IRPType", wrapper) == []


def _write_test_file(tmp_path: Path, body: str) -> Path:
    test_file = tmp_path / "test_model_thing.py"
    test_file.write_text(body, encoding="utf-8")
    return test_file


def test_skip_marker_check_flags_pytest_mark_skip_in_unit_test(tmp_path: Path) -> None:
    """Section 4: unit tests must all run, so any skip marker is rejected."""
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        'import pytest\n\n\n@pytest.mark.skip(reason="live precondition unavailable")\ndef test_thing() -> None:\n    assert True\n',
    )

    issues = tools.verify_no_skip_or_xfail(test_file)

    assert len(issues) == 1
    assert "pytest.mark.skip" in issues[0]


def test_skip_marker_check_allows_reasoned_skip_for_integration(tmp_path: Path) -> None:
    """Section 4: an approved integration skip needs a non-empty reason."""
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        'import pytest\n\n\n@pytest.mark.skip(reason="live precondition unavailable")\ndef test_thing() -> None:\n    assert True\n',
    )

    assert tools.verify_no_skip_or_xfail(test_file, allow_reasoned_skip=True) == []


def test_skip_marker_check_flags_reasoned_skip_without_reason(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "import pytest\n\n\n@pytest.mark.skip\ndef test_thing() -> None:\n    assert True\n",
    )

    issues = tools.verify_no_skip_or_xfail(test_file, allow_reasoned_skip=True)

    assert len(issues) == 1
    assert "pytest.mark.skip" in issues[0]


def test_skip_marker_check_flags_pytest_mark_xfail(tmp_path: Path) -> None:
    """Section 4/5: xfail is never permitted for a model-class test."""
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "import pytest\n\n\n@pytest.mark.xfail\ndef test_thing() -> None:\n    assert True\n",
    )

    issues = tools.verify_no_skip_or_xfail(test_file)

    assert len(issues) == 1
    assert "pytest.mark.xfail" in issues[0]


def test_skip_marker_check_flags_pytest_skip_call(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(tmp_path, "import pytest\n\n\ndef test_thing() -> None:\n    pytest.skip('later')\n")

    issues = tools.verify_no_skip_or_xfail(test_file)

    assert len(issues) == 1
    assert "pytest.skip" in issues[0]


def test_empty_finally_check_flags_pass_only_cleanup_shell(tmp_path: Path) -> None:
    """Section 5: a `finally: pass` shell is not real cleanup."""
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_thing() -> None:\n    try:\n        assert True\n    finally:\n        pass\n",
    )

    issues = tools.verify_no_empty_finally(test_file)

    assert len(issues) == 1
    assert "finally" in issues[0]


def test_empty_finally_check_accepts_real_cleanup(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_thing(element) -> None:\n    try:\n        assert element is not None\n    finally:\n        element.delete_from_project()\n",
    )

    assert tools.verify_no_empty_finally(test_file) == []


def test_skip_and_empty_finally_checks_accept_normal_test_file(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "import pytest\n\n\ndef test_thing() -> None:\n    with pytest.raises(NotImplementedError):\n        raise NotImplementedError\n",
    )

    assert tools.verify_no_skip_or_xfail(test_file) == []
    assert tools.verify_no_empty_finally(test_file) == []


def test_verifier_flags_skip_marker_and_empty_finally_in_mirrored_integration_test(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)
    report = _write_report(root)
    integration_test = root / "tests" / "integration" / "models" / Path(*_REPORT_PACKAGE_PARTS) / "test_model_thing.py"
    integration_test.write_text(
        "import pytest\n\nRPThing\n\n\n@pytest.mark.xfail\ndef test_thing() -> None:\n    try:\n        assert True\n    finally:\n        pass\n",
        encoding="utf-8",
    )

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("pytest.mark.xfail" in issue for issue in issues)
    assert any("finally" in issue for issue in issues)


def test_verifier_applies_skip_checks_to_unit_test_files(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)
    report = _write_report(root)
    unit_test = root / "tests" / "unit" / "models" / Path(*_REPORT_PACKAGE_PARTS) / "test_model_thing.py"
    unit_test.write_text(
        "import pytest\n\nRPThing\n\n\n@pytest.mark.skip\ndef test_thing() -> None:\n    try:\n        assert True\n    finally:\n        pass\n",
        encoding="utf-8",
    )

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("pytest.mark.skip" in issue for issue in issues)
    assert not any("finally" in issue for issue in issues)


def test_getter_assertion_check_flags_non_none_only(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_packages(project) -> None:\n    assert project.packages is not None\n",
    )

    issues = tools.verify_getter_assertions(test_file, {"packages"})

    assert len(issues) == 1
    assert "test_packages" in issues[0]


def test_getter_assertion_check_flags_count_only(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_components(project) -> None:\n    assert len(project.components) > 0\n",
    )

    issues = tools.verify_getter_assertions(test_file, {"components"})

    assert len(issues) == 1
    assert "test_components" in issues[0]


def test_getter_assertion_check_accepts_membership_assertion(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_packages(project) -> None:\n    created = project.add_package('p')\n    assert created in list(project.packages)\n",
    )

    assert tools.verify_getter_assertions(test_file, {"packages"}) == []


def test_inherited_assertion_scan_flags_base_only_assertion(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    models_dir = tmp_path / "src" / "rhapsody_cli" / "models" / "com" / "telelogic" / "rhapsody" / "core"
    models_dir.mkdir(parents=True)
    (models_dir / "base_thing.py").write_text("class BaseThing:\n    @property\n    def name(self) -> str:\n        return ''\n", encoding="utf-8")
    wrapper_source = "class RPThing(BaseThing):\n    @property\n    def own_value(self) -> int:\n        return 0\n"
    test_file = _write_test_file(tmp_path, "def test_add(thing) -> None:\n    assert thing.name == 'x'\n")

    notes = tools.collect_inherited_assertion_notes(tmp_path, wrapper_source, "RPThing", test_file)

    assert len(notes) == 1
    assert "name" in notes[0]


def test_inherited_assertion_scan_ignores_own_member_assertion(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    models_dir = tmp_path / "src" / "rhapsody_cli" / "models" / "com" / "telelogic" / "rhapsody" / "core"
    models_dir.mkdir(parents=True)
    (models_dir / "base_thing.py").write_text("class BaseThing:\n    @property\n    def name(self) -> str:\n        return ''\n", encoding="utf-8")
    wrapper_source = "class RPThing(BaseThing):\n    @property\n    def own_value(self) -> int:\n        return 0\n"
    test_file = _write_test_file(tmp_path, "def test_own(thing) -> None:\n    assert thing.own_value == 1\n")

    assert tools.collect_inherited_assertion_notes(tmp_path, wrapper_source, "RPThing", test_file) == []


def test_getter_assertion_check_flags_empty_only_getter_test(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_get_source_artifacts_empty(classifier) -> None:\n    assert classifier.source_artifacts == []\n",
    )

    issues = tools.verify_getter_assertions(test_file, {"source_artifacts"})

    assert len(issues) == 1
    assert "test_get_source_artifacts_empty" in issues[0]


def test_getter_assertion_check_flags_get_prefixed_non_none_test(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_get_packages(project) -> None:\n    assert project.packages is not None\n",
    )

    issues = tools.verify_getter_assertions(test_file, {"packages"})

    assert len(issues) == 1
    assert "test_get_packages" in issues[0]


def test_getter_assertion_check_accepts_empty_state_with_populated_sibling(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_packages(project) -> None:\n"
        "    created = project.add_package('p')\n"
        "    assert created in list(project.packages)\n"
        "\n"
        "def test_packages_empty(project) -> None:\n"
        "    assert project.packages == []\n",
    )

    assert tools.verify_getter_assertions(test_file, {"packages"}) == []


def test_getter_assertion_check_flags_truthiness_only(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_packages(project) -> None:\n    assert not project.packages\n",
    )

    issues = tools.verify_getter_assertions(test_file, {"packages"})

    assert len(issues) == 1
    assert "test_packages" in issues[0]


def test_getter_assertion_check_ignores_non_getter_tests(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    test_file = _write_test_file(
        tmp_path,
        "def test_add_package(project) -> None:\n    assert project.add_package('p') is not None\n",
    )

    assert tools.verify_getter_assertions(test_file, {"packages"}) == []


_MATRIX_TEST_BODY = "def test_get_declaration(type_element) -> None:\n    type_element.declaration = 'int x'\n    assert type_element.declaration == 'int x'\n"


def _write_matrix_project(root: Path, body: str = _MATRIX_TEST_BODY) -> Path:
    test_dir = root / "tests" / "integration" / "models" / Path(*_REPORT_PACKAGE_PARTS)
    test_dir.mkdir(parents=True)
    test_path = test_dir / "test_irp_type.py"
    test_path.write_text(body, encoding="utf-8")
    return test_path


def test_getter_matrix_flags_missing_file(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)

    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path)

    assert len(issues) == 1
    assert "Getter fixture matrix not found" in issues[0]


def test_getter_matrix_flags_missing_interface_section(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    matrix = tools.getter_matrix_path(root)
    matrix.parent.mkdir(parents=True)
    matrix.write_text("# Getter fixture matrix\n\n## IRPOther\n\n", encoding="utf-8")

    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path)

    assert len(issues) == 1
    assert "no '## IRPType' section" in issues[0]


def test_getter_matrix_flags_missing_property_row(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    tools.upsert_getter_matrix_section(root, "IRPType", tools.render_getter_matrix_section(root, "IRPType", {"declaration"}, test_path))

    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration", "kind"}, test_path)

    assert any("kind" in issue and "missing a row" in issue for issue in issues)


def test_getter_matrix_flags_stale_row_for_removed_property(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    tools.upsert_getter_matrix_section(root, "IRPType", tools.render_getter_matrix_section(root, "IRPType", {"declaration", "kind"}, test_path))

    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path)

    assert any("kind" in issue and "no longer exposes" in issue for issue in issues)


def test_getter_matrix_accepts_a_generated_section(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    section = tools.render_getter_matrix_section(root, "IRPType", {"declaration"}, test_path)
    tools.upsert_getter_matrix_section(root, "IRPType", section)

    assert tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path) == []


_WEAK_MATRIX_TEST_BODY = "def test_declaration(type_element) -> None:\n    assert isinstance(type_element.declaration, str)\n"


def test_getter_matrix_strict_flags_weak_row_without_blocker(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root, _WEAK_MATRIX_TEST_BODY)
    tools.upsert_getter_matrix_section(root, "IRPType", tools.render_getter_matrix_section(root, "IRPType", {"declaration"}, test_path))

    assert tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path) == []
    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path, strict=True)

    assert any("declaration" in issue and "not recorded as a blocker" in issue for issue in issues)


def test_getter_matrix_strict_accepts_weak_row_with_blocker(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root, _WEAK_MATRIX_TEST_BODY)
    tools.upsert_getter_matrix_section(root, "IRPType", tools.render_getter_matrix_section(root, "IRPType", {"declaration"}, test_path))

    assert tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path, strict=True, blocked={"declaration"}) == []


def test_parse_blocker_members_reads_only_the_requested_interface(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    index = tools.getter_matrix_path(root).parent / "index.md"
    index.parent.mkdir(parents=True)
    index.write_text(
        "## P0 integration-test blockers\n\n| Interface | Member(s) | Blocker |\n| --- | --- | --- |\n| IRPType | `declaration` (`getDeclaration`) | x |\n| IRPOther | `declaration` | x |\n",
        encoding="utf-8",
    )

    assert tools._parse_blocker_members(root, "IRPType") == {"declaration", "getDeclaration"}
    assert tools._parse_blocker_members(root, "IRPOther") == {"declaration"}


def test_getter_assertions_skips_blocked_property(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root, _WEAK_MATRIX_TEST_BODY)

    assert any("declaration" in issue for issue in tools.verify_getter_assertions(test_path, {"declaration"}))
    assert tools.verify_getter_assertions(test_path, {"declaration"}, blocked={"declaration"}) == []


def test_getter_matrix_flags_dangling_test_reference(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    matrix = tools.getter_matrix_path(root)
    matrix.parent.mkdir(parents=True)
    matrix.write_text(
        "# Getter fixture matrix\n\n"
        "## IRPType\n\n"
        "| Java getter / Python member | Integration test | Assertion | Status |\n"
        "| --- | --- | --- | --- |\n"
        f"| `declaration` | `{test_path.relative_to(root).as_posix()}::test_gone` | identity/value | OK |\n",
        encoding="utf-8",
    )

    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path)

    assert any("test_gone" in issue and "missing test" in issue for issue in issues)


def test_getter_matrix_flags_inconsistent_status(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    matrix = tools.getter_matrix_path(root)
    matrix.parent.mkdir(parents=True)
    matrix.write_text(
        "# Getter fixture matrix\n\n## IRPType\n\n| Java getter / Python member | Integration test | Assertion | Status |\n| --- | --- | --- | --- |\n| `declaration` | — | none | OK |\n",
        encoding="utf-8",
    )

    issues = tools.verify_getter_matrix(root, "IRPType", {"declaration"}, test_path)

    assert any("declaration" in issue and "expected 'MISSING'" in issue for issue in issues)


def test_getter_matrix_skips_interface_without_properties(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)

    assert tools.verify_getter_matrix(root, "IRPType", set(), test_path) == []


def test_getter_matrix_upsert_preserves_other_sections(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    test_path = _write_matrix_project(root)
    tools.upsert_getter_matrix_section(root, "IRPType", tools.render_getter_matrix_section(root, "IRPType", {"declaration"}, test_path))
    tools.upsert_getter_matrix_section(root, "IRPOther", "## IRPOther\n\n| Java getter / Python member | Integration test | Assertion | Status |\n| --- | --- | --- | --- |\n")
    tools.upsert_getter_matrix_section(root, "IRPType", tools.render_getter_matrix_section(root, "IRPType", {"declaration"}, test_path))

    text = tools.getter_matrix_path(root).read_text(encoding="utf-8")

    assert "## IRPOther" in text
    assert text.count("## IRPType") == 1


_NOT_EXPOSED_WRAPPER = (
    "class IRPThing:\n"
    "    def get_thing(self) -> str:\n"
    '        """Return the thing.\n\n'
    "        Raises:\n"
    "            NotImplementedError: pywin32 does not expose ``getThing``.\n\n"
    "        Reference:\n"
    "            com.telelogic.rhapsody.core.IRPThing::getThing()\n"
    '        """\n'
    '        raise NotImplementedError("getThing is not exposed in the Rhapsody COM automation type library.")\n'
)

_RUNTIME_STUB_WRAPPER = (
    "class IRPThing:\n"
    "    @property\n"
    "    def thing(self) -> str:\n"
    '        """Return the thing.\n\n'
    "        pywin32 catalog entry: ``thing`` (property). Live evidence: the documented\n"
    "        read returns no usable value, so the wrapper raises before COM dispatch.\n\n"
    "        Raises:\n"
    "            NotImplementedError: Always raised because the live call is ineffective.\n\n"
    "        Reference:\n"
    "            com.telelogic.rhapsody.core.IRPThing::getThing()\n"
    '        """\n'
    '        raise NotImplementedError("thing is ineffective")\n'
)

_JAVA_DOC_WRAPPER = (
    "class IRPThing:\n"
    "    def set_description_html(self, value: str) -> None:\n"
    '        """Set the HTML description.\n\n'
    '        Note: the Java API documents this method as "Not implemented - should not be used."\n\n'
    "        Raises:\n"
    "            NotImplementedError: Always raised; Rhapsody does not implement it.\n\n"
    "        Reference:\n"
    "            com.telelogic.rhapsody.core.IRPThing::setDescriptionHTML(java.lang.String value)\n"
    '        """\n'
    '        raise NotImplementedError("setDescriptionHTML is not implemented")\n'
)


def _write_stub_ledger(root: Path, rows: str) -> Path:
    ledger = root / "docs" / "reports" / "sync-todo" / "index.md"
    ledger.parent.mkdir(parents=True)
    ledger.write_text(
        "# Sync todo index\n\n## NotImplementedError stubs\n\n| Interface | Python member | COM member | Basis | Evidence | Approved |\n| --- | --- | --- | --- | --- | --- |\n" + rows,
        encoding="utf-8",
    )
    return ledger


def _write_stub_authority(root: Path, catalog: str, unavailable: str = "{}") -> None:
    reports = root / "docs" / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "pywin32_authority.json").write_text(
        '{"catalog": ' + catalog + ', "documented_unavailable": ' + unavailable + "}",
        encoding="utf-8",
    )


def _write_stub_tests(root: Path, expression: str) -> Tuple[Path, Path]:
    body = f"import pytest\n\n\ndef test_stub() -> None:\n    with pytest.raises(NotImplementedError):\n        {expression}\n"
    paths = []
    for layer in ("unit", "integration"):
        path = root / "tests" / layer / "test_irp_thing.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        paths.append(path)
    return paths[0], paths[1]


def test_stub_evidence_reports_invalid_authority_json(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}', '{"IRPThing": ["getThing"]}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `getThing` | not-exposed | `getThing` is absent from the catalog. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")
    (root / "docs" / "reports" / "pywin32_authority.json").write_text("{", encoding="utf-8")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", _NOT_EXPOSED_WRAPPER, unit, integration)

    assert any("could not read pywin32 authority catalog" in issue.lower() for issue in issues)


def test_stub_evidence_flags_missing_ledger(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}', '{"IRPThing": ["getThing"]}')
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", _NOT_EXPOSED_WRAPPER, unit, integration)

    assert any("NotImplementedError" in issue and "ledger" in issue.lower() for issue in issues)


def test_stub_evidence_accepts_documented_unavailable_stub(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}', '{"IRPThing": ["getThing"]}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `getThing` | not-exposed | `getThing` is absent from the catalog and listed in `documented_unavailable`. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")

    assert tools.verify_not_implemented_evidence(root, "IRPThing", _NOT_EXPOSED_WRAPPER, unit, integration) == []


def test_stub_evidence_flags_runtime_stub_without_approval(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {"thing": "property"}}')
    _write_stub_ledger(root, "| IRPThing | `thing` | `thing` | runtime-stub | pywin32 exposes `thing`; live read returns no usable value. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.thing")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", _RUNTIME_STUB_WRAPPER, unit, integration)

    assert any("approval" in issue.lower() and "thing" in issue for issue in issues)


def test_stub_evidence_accepts_approved_runtime_stub(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {"thing": "property"}}')
    _write_stub_ledger(root, "| IRPThing | `thing` | `thing` | runtime-stub | pywin32 exposes `thing`; live read returns no usable value. | 2026-11-25 |\n")
    unit, integration = _write_stub_tests(root, "wrapper.thing")

    assert tools.verify_not_implemented_evidence(root, "IRPThing", _RUNTIME_STUB_WRAPPER, unit, integration) == []


def test_stub_evidence_accepts_java_doc_unimplemented_stub(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {"descriptionHTML": "property"}}')
    _write_stub_ledger(root, '| IRPThing | `set_description_html` | `descriptionHTML` | java-doc-unimplemented | JavaDoc: "Not implemented - should not be used." | — |\n')
    unit, integration = _write_stub_tests(root, "wrapper.set_description_html('x')")

    assert tools.verify_not_implemented_evidence(root, "IRPThing", _JAVA_DOC_WRAPPER, unit, integration) == []


def test_stub_evidence_flags_not_exposed_basis_when_catalog_exposes_member(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {"getThing": "method"}}', '{"IRPThing": ["getThing"]}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `getThing` | not-exposed | Absent from the catalog. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", _NOT_EXPOSED_WRAPPER, unit, integration)

    assert any("getThing" in issue and "catalog" in issue for issue in issues)


def test_stub_evidence_flags_stub_without_javadoc_reference(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}', '{"IRPThing": ["getThing"]}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `getThing` | not-exposed | Absent from the catalog. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")
    wrapper = _NOT_EXPOSED_WRAPPER.replace("com.telelogic.rhapsody.core.IRPThing::getThing()", "")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", wrapper, unit, integration)

    assert any("Reference" in issue and "get_thing" in issue for issue in issues)


def test_stub_evidence_flags_missing_test_assertion(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}', '{"IRPThing": ["getThing"]}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `getThing` | not-exposed | Absent from the catalog. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")
    integration.write_text("def test_stub() -> None:\n    assert True\n", encoding="utf-8")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", _NOT_EXPOSED_WRAPPER, unit, integration)

    assert any("integration" in issue.lower() and "get_thing" in issue for issue in issues)


def test_stub_evidence_flags_stale_ledger_row(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `getThing` | not-exposed | Absent from the catalog. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", "class IRPThing:\n    pass\n", unit, integration)

    assert any("stale" in issue.lower() and "get_thing" in issue for issue in issues)


def test_stub_evidence_flags_com_member_mismatch(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_stub_authority(root, '{"IRPThing": {}}', '{"IRPThing": ["getThing"]}')
    _write_stub_ledger(root, "| IRPThing | `get_thing` | `otherThing` | not-exposed | Absent from the catalog. | — |\n")
    unit, integration = _write_stub_tests(root, "wrapper.get_thing()")

    issues = tools.verify_not_implemented_evidence(root, "IRPThing", _NOT_EXPOSED_WRAPPER, unit, integration)

    assert any("otherThing" in issue and "getThing" in issue for issue in issues)


_GETTER_DIFF_WRAPPER = (
    "class IRPThing:\n"
    "    @property\n"
    "    def name(self) -> str:\n"
    '        return str(self.get_com_property(self._com, "name"))\n\n'
    "    @property\n"
    "    def ghost(self) -> str:\n"
    '        return str(self.get_com_property(self._com, "ghostValue"))\n\n'
    "    @property\n"
    "    def wrong_shape(self) -> str:\n"
    "        return str(self.call_com(lambda: self._com.name()))\n\n"
    "    @property\n"
    "    def local(self) -> int:\n"
    "        return 1\n\n"
    "    @property\n"
    "    def stub(self) -> str:\n"
    '        raise NotImplementedError("not exposed")\n\n'
    "    def get_name(self) -> str:\n"
    '        return str(self.get_com_property(self._com, "name"))\n'
)

_GETTER_DIFF_CATALOG = {"name": "property", "unmappedThing": "property"}


def _write_getter_diff_fixture(root: Path, wrapper_source: str = _GETTER_DIFF_WRAPPER) -> Path:
    package = root / "src" / "rhapsody_cli" / "models" / Path(*_REPORT_PACKAGE_PARTS)
    package.mkdir(parents=True)
    wrapper = package / "model_thing.py"
    wrapper.write_text(wrapper_source, encoding="utf-8")
    reports = root / "docs" / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "pywin32_authority.json").write_text(json.dumps({"catalog": {"IRPThing": _GETTER_DIFF_CATALOG}}), encoding="utf-8")
    return wrapper


def _getter_diff_report(root: Path, wrapper: Path) -> Path:
    report = root / "docs" / "reports" / Path(*_REPORT_PACKAGE_PARTS) / "IRPThing_api_report.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"- Target wrapper: `IRPThing` (`{wrapper.relative_to(root).as_posix()}`)\n", encoding="utf-8")
    return report


def test_getter_catalog_diff_classifies_each_binding(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_getter_diff_fixture(root)

    section = tools.render_getter_catalog_diff_section(root, "IRPThing", "IRPThing", _GETTER_DIFF_WRAPPER, _GETTER_DIFF_CATALOG)

    assert "| `name` | `name` | property | property | match |" in section
    assert "| `ghost` | `ghostValue` | property | — | catalog-missing |" in section
    assert "| `wrong_shape` | `name` | method | property | shape-mismatch |" in section
    assert "| `local` | — | — | — | no-binding |" in section
    assert "| `stub` | — | — | — | stub |" in section
    assert "`get_name`" not in section


def test_getter_catalog_diff_lists_unmapped_catalog_properties(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    _write_getter_diff_fixture(root)

    section = tools.render_getter_catalog_diff_section(root, "IRPThing", "IRPThing", _GETTER_DIFF_WRAPPER, _GETTER_DIFF_CATALOG)

    assert "| `unmappedThing` | `unmapped_thing` | catalog-only |" in section
    assert "unmapped_thing` | catalog-only |" in section


def test_catalog_only_properties_honours_documented_name_alias(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    wrapper = root / "src" / "rhapsody_cli" / "models" / "irp_operation.py"
    wrapper.parent.mkdir(parents=True)
    wrapper.write_text("class IRPOperation:\n    @property\n    def returns(self): return 1\n", encoding="utf-8")

    index = tools._wrapper_class_index(root)
    candidates = tools._catalog_only_properties(index, "IRPOperation", {"returnType": "property", "otherThing": "property"})

    assert candidates == [("otherThing", "other_thing")]


def test_catalog_only_properties_skip_documented_not_applicable_members(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    wrapper = root / "src" / "rhapsody_cli" / "models" / "irp_argument.py"
    wrapper.parent.mkdir(parents=True)
    wrapper.write_text("class IRPArgument:\n    pass\n", encoding="utf-8")

    index = tools._wrapper_class_index(root)
    catalog = {"declaration": "property", "unmappedThing": "property"}
    assert tools._catalog_only_properties(index, "IRPArgument", catalog) == [("unmappedThing", "unmapped_thing")]


def test_getter_catalog_diff_credits_inherited_property(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    wrapper = (
        "class BaseThing:\n"
        "    @property\n"
        "    def unmapped_thing(self) -> str:\n"
        '        return str(self.get_com_property(self._com, "unmappedThing"))\n\n'
        "class IRPThing(BaseThing):\n"
        "    @property\n"
        "    def name(self) -> str:\n"
        '        return str(self.get_com_property(self._com, "name"))\n'
    )
    _write_getter_diff_fixture(root, wrapper)

    section = tools.render_getter_catalog_diff_section(root, "IRPThing", "IRPThing", wrapper, _GETTER_DIFF_CATALOG)

    assert "| `unmappedThing` | `unmapped_thing` | catalog-only |" not in section


def test_write_getter_catalog_diff_reports_invalid_authority_json(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    wrapper = _write_getter_diff_fixture(root)
    report = _getter_diff_report(root, wrapper)
    (root / "docs" / "reports" / "pywin32_authority.json").write_text("{", encoding="utf-8")

    with pytest.raises(ValueError, match="Could not read pywin32 authority catalog"):
        tools.write_getter_catalog_diff(root, "IRPThing", report)


def test_write_getter_catalog_diff_writes_summary_and_section(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    wrapper = _write_getter_diff_fixture(root)
    report = _getter_diff_report(root, wrapper)

    path = tools.write_getter_catalog_diff(root, "IRPThing", report)
    text = path.read_text(encoding="utf-8")

    assert "## Summary" in text
    assert "| match | 1 |" in text
    assert "| catalog-missing | 1 |" in text
    assert "| shape-mismatch | 1 |" in text
    assert "| no-binding | 1 |" in text
    assert "| stub | 1 |" in text
    assert "| catalog-only | 1 |" in text
    assert text.count("## IRPThing") == 1


def test_write_getter_catalog_diff_replaces_existing_section(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    root = tmp_path / "repo"
    wrapper = _write_getter_diff_fixture(root)
    report = _getter_diff_report(root, wrapper)

    tools.write_getter_catalog_diff(root, "IRPThing", report)
    second = tools.write_getter_catalog_diff(root, "IRPThing", report)

    text = second.read_text(encoding="utf-8")
    assert text.count("## IRPThing") == 1
    assert text.count("| `name` | `name` | property | property | match |") == 1


def test_pywin32_exposed_members_require_direct_or_inherited_implementation() -> None:
    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

    assert "must be implemented in the target wrapper or inherited from a base wrapper" in skill_text
    assert "do not create a duplicate child override" in skill_text
    assert "`documented_intentionally_unsupported` is a legacy catalog field and must not be added or used to waive a pywin32-exposed member in a new sync." in skill_text


def test_skill_documents_java_api_deprecated_stub_policy() -> None:
    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

    assert "RhapsodyDeprecatedException" in skill_text
    assert "Rhapsody deprecated API" in skill_text
    assert "java-api-deprecated" in skill_text
    assert "java_api_deprecated" in skill_text
    assert "pytest.raises(RhapsodyDeprecatedException)" in skill_text
    assert "generic `Unspecified error`" in skill_text


def test_getter_inventory_excludes_write_only_property_setters() -> None:
    tools = _load_sync_tools()
    wrapper_source = (
        "class IRPThing:\n"
        "    _write_only = property(None)\n"
        "    @_write_only.setter\n"
        "    def write_only(self, value: int) -> None:\n"
        "        pass\n"
        "    @property\n"
        "    def readable(self) -> int:\n"
        "        return 1\n"
        "    @readable.setter\n"
        "    def readable(self, value: int) -> None:\n"
        "        pass\n"
    )

    assert tools._owned_property_names(wrapper_source) == {"readable"}


# ---------------------------------------------------------------------------
# Wrapper type-annotation verification (SKILL §3/§8): method parameters, return
# types, and property types are machine-checked against the JavaDoc signatures
# and the pywin32 COM parameter types.
# ---------------------------------------------------------------------------

_JAVADOC_PACKAGE_PARTS = ("com", "telelogic", "rhapsody", "core")


def _write_annotation_javadoc(tmp_path: Path, interface_name: str, pre_blocks: str) -> Path:
    java_dir = tmp_path / "docs" / "java_api" / Path(*_JAVADOC_PACKAGE_PARTS)
    java_dir.mkdir(parents=True, exist_ok=True)
    java_doc = f"<HTML><BODY>\n{pre_blocks}\n</BODY></HTML>\n"
    java_doc_path = java_dir / f"{interface_name}.html"
    java_doc_path.write_text(java_doc, encoding="utf-8")
    return java_doc_path


def _write_annotation_catalog(
    tmp_path: Path,
    interface_name: str,
    members: dict[str, str],
    signatures: dict[str, dict[str, object]],
) -> None:
    reports = tmp_path / "docs" / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    catalog = {"catalog": {interface_name: members}, "signatures": {interface_name: signatures}}
    (reports / "pywin32_authority.json").write_text(json.dumps(catalog), encoding="utf-8")


def test_annotation_check_flags_wrong_return_type(tmp_path: Path) -> None:
    """A wrapper return annotation disagreeing with the JavaDoc return type must fail."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="getValue()"><!-- --></A><H3>\ngetValue</H3>\n<PRE>\nint <B>getValue</B>()</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"getValue": "method"}, {})
    wrapper = """
class IRPType:
    def get_value(self) -> str:
        return self.call_com(lambda: self._com.getValue())
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("get_value" in issue and "RETURN_TYPE_MISMATCH" in issue for issue in issues)
    assert any("int" in issue and "str" in issue for issue in issues)


def test_annotation_check_flags_missing_parameter_annotation(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="addExample(java.lang.String)"><!-- --></A><H3>\naddExample</H3>\n<PRE>\nvoid <B>addExample</B>(java.lang.String&nbsp;name)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"addExample": "method"}, {})
    wrapper = """
class IRPType:
    def add_example(self, name) -> None:
        self.call_com(lambda: self._com.addExample(name))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("add_example" in issue and "MISSING_ANNOTATION" in issue for issue in issues)


def test_annotation_check_flags_missing_return_annotation(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(tmp_path, "IRPType", {"addExample": "method"}, {})
    wrapper = """
class IRPType:
    def add_example(self, name: str):
        self.call_com(lambda: self._com.addExample(name))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("add_example" in issue and "MISSING_ANNOTATION" in issue for issue in issues)


def test_annotation_check_flags_com_parameter_type_mismatch(tmp_path: Path) -> None:
    """A parameter annotation disagreeing with the pywin32 COM type must fail even without JavaDoc."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(
        tmp_path,
        "IRPType",
        {"setValue": "method"},
        {"setValue": {"codes": [3], "count": 1, "names": ["value"], "types": ["int"]}},
    )
    wrapper = """
class IRPType:
    def set_value(self, value: str) -> None:
        self.call_com(lambda: self._com.setValue(value))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("set_value" in issue and "COM_PARAMETER_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_flags_javadoc_parameter_type_mismatch(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="setMode(int)"><!-- --></A><H3>\nsetMode</H3>\n<PRE>\nvoid <B>setMode</B>(int&nbsp;mode)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {}, {})
    wrapper = """
class IRPType:
    def set_mode(self, mode: str) -> None:
        self.call_com(lambda: self._com.setMode(mode))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("set_mode" in issue and "PARAMETER_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_flags_parameter_count_mismatch(tmp_path: Path) -> None:
    """A stub or unexposed member whose arity disagrees with JavaDoc must fail."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="addExample(java.lang.String)"><!-- --></A><H3>\naddExample</H3>\n<PRE>\nvoid <B>addExample</B>(java.lang.String&nbsp;name)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {}, {})
    wrapper = '''
class IRPType:
    def add_example(self, name: str, priority: int) -> None:
        """Adds an example.

        Reference:
            com.telelogic.rhapsody.core.IRPType::addExample(java.lang.String name)
        """
        raise NotImplementedError("stub")
'''
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("add_example" in issue and "PARAMETER_COUNT_MISMATCH" in issue for issue in issues)


def test_annotation_check_flags_property_types(tmp_path: Path) -> None:
    """Property getters and setters are annotated and conform like any member."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="isReady()"><!-- --></A><H3>\nisReady</H3>\n<PRE>\nboolean <B>isReady</B>()</PRE>\n'
        '<A NAME="setIsReady(int)"><!-- --></A><H3>\nsetIsReady</H3>\n<PRE>\nvoid <B>setIsReady</B>(int&nbsp;value)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"isReady": "property"}, {})
    wrapper = """
class IRPType:
    @property
    def is_ready(self):
        return bool(self.get_com_property(self._com, "isReady"))

    @is_ready.setter
    def is_ready(self, value: str) -> None:
        self.set_com_property(self._com, "isReady", value)
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("is_ready" in issue and "MISSING_ANNOTATION" in issue for issue in issues)
    assert any("is_ready" in issue and "PARAMETER_TYPE_MISMATCH" in issue and "setter" in issue for issue in issues)


def test_annotation_check_flags_stub_with_wrong_signature(tmp_path: Path) -> None:
    """NotImplementedError stubs must preserve the Java method signature (SKILL §4)."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="addThingWithMode(int)"><!-- --></A><H3>\naddThingWithMode</H3>\n<PRE>\nvoid <B>addThingWithMode</B>(int&nbsp;mode)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {}, {})
    wrapper = '''
class IRPType:
    def add_thing_with_mode(self, mode: str) -> None:
        """Adds a thing with a mode.

        Reference:
            com.telelogic.rhapsody.core.IRPType::addThingWithMode(int mode)
        """
        raise NotImplementedError("IRPType.add_thing_with_mode is unimplemented")
'''
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("add_thing_with_mode" in issue and "PARAMETER_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_accepts_conforming_wrapper(tmp_path: Path) -> None:
    """A wrapper whose annotations match JavaDoc and the COM catalog passes clean."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="getValue()"><!-- --></A><H3>\ngetValue</H3>\n<PRE>\nint <B>getValue</B>()</PRE>\n'
        '<A NAME="addExample(java.lang.String)"><!-- --></A><H3>\naddExample</H3>\n'
        "<PRE>\nvoid <B>addExample</B>(java.lang.String&nbsp;name)</PRE>\n"
        '<A NAME="getThings()"><!-- --></A><H3>\ngetThings</H3>\n'
        '<PRE>\n<A HREF="../../../../com/telelogic/rhapsody/core/IRPCollection.html" title="interface in com.telelogic.rhapsody.core">IRPCollection</A> <B>getThings</B>()</PRE>\n'
        '<A NAME="findThing(java.lang.String)"><!-- --></A><H3>\nfindThing</H3>\n'
        '<PRE>\n<A HREF="../../../../com/telelogic/rhapsody/core/IRPThing.html" title="interface in com.telelogic.rhapsody.core">IRPThing</A> <B>findThing</B>(java.lang.String&nbsp;name)</PRE>\n'
        '<A NAME="isReady()"><!-- --></A><H3>\nisReady</H3>\n<PRE>\nboolean <B>isReady</B>()</PRE>\n'
        '<A NAME="setWeight(int)"><!-- --></A><H3>\nsetWeight</H3>\n<PRE>\nvoid <B>setWeight</B>(int&nbsp;weight)</PRE>\n',
    )
    _write_annotation_catalog(
        tmp_path,
        "IRPType",
        {"getValue": "method", "addExample": "method", "getThings": "method", "findThing": "method", "isReady": "property", "setWeight": "method"},
        {
            "getValue": {"codes": [], "count": 0, "names": [], "types": []},
            "addExample": {"codes": [], "count": 1, "names": ["name"], "types": ["str"]},
            "getThings": {"codes": [], "count": 0, "names": [], "types": []},
            "findThing": {"codes": [], "count": 1, "names": ["name"], "types": ["str"]},
            "setWeight": {"codes": [3], "count": 1, "names": ["weight"], "types": ["int"]},
            "setLevel": {"codes": [3], "count": 1, "names": ["level"], "types": ["int"]},
        },
    )
    wrapper = """
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_thing import IRPThing


class IRPType:
    def get_value(self) -> int:
        return self.call_com(lambda: self._com.getValue())

    def add_example(self, name: str) -> None:
        self.call_com(lambda: self._com.addExample(name))

    def get_things(self) -> IRPCollection:
        return IRPCollection(self.call_com(lambda: self._com.getThings()))

    def find_thing(self, name: str) -> IRPThing | None:
        return self.call_com(lambda: self._com.findThing(name))

    @property
    def is_ready(self) -> bool:
        return bool(self.get_com_property(self._com, "isReady"))

    def set_weight(self, weight: int) -> None:
        self.call_com(lambda: self._com.setWeight(weight))

    def set_level(self, level: bool) -> None:
        # No JavaDoc member: the COM-level numeric/bool convertibility applies.
        self.call_com(lambda: self._com.setLevel(level))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_skips_com_only_property_without_javadoc(tmp_path: Path) -> None:
    """A COM-only property with no JavaDoc evidence is presence-checked only."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(tmp_path, "IRPType", {"isAbstract": "property"}, {})
    wrapper = """
class IRPType:
    @property
    def is_abstract(self) -> bool:
        return bool(self.get_com_property(self._com, "isAbstract"))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_ignores_private_members(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(tmp_path, "IRPType", {}, {})
    wrapper = """
class IRPType:
    def _helper(self, value):
        return value
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_runs_in_verify_sync_artifacts(tmp_path: Path) -> None:
    """Step 8 wiring: the artifact gate fails a wrapper with a wrong return annotation."""
    tools = _load_sync_tools()
    root = _write_fixture_project(tmp_path / "repo", _VALID_RST_API_REFERENCE)
    report = _write_report(root)
    _write_annotation_javadoc(
        root,
        "IRPThing",
        '<A NAME="getValue()"><!-- --></A><H3>\ngetValue</H3>\n<PRE>\nint <B>getValue</B>()</PRE>\n',
    )
    wrapper_path = root / "src" / "rhapsody_cli" / "models" / Path(*_JAVADOC_PACKAGE_PARTS) / "model_thing.py"
    wrapper_path.write_text(
        "class RPThing:\n"
        "    def get_value(self) -> str:\n"
        "        return self.call_com(lambda: self._com.getValue())\n\n"
        "    def add_example(self, name: str) -> None:\n"
        "        self.call_com(lambda: self._com.addExample(name))\n\n"
        "    def _helper(self) -> None:\n"
        "        pass\n",
        encoding="utf-8",
    )
    catalog_path = root / "docs" / "reports" / "pywin32_authority.json"
    catalog_path.write_text(
        json.dumps({"catalog": {"IRPThing": {"getValue": "method", "addExample": "method"}}, "signatures": {"IRPThing": {}}}),
        encoding="utf-8",
    )

    issues = tools.verify_sync_artifacts(root, "IRPThing", report)

    assert any("get_value" in issue and "RETURN_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_accepts_body_conversion_contract(tmp_path: Path) -> None:
    """A getter/setter whose body converts the COM value defines the Python-facing type."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="isReady()"><!-- --></A><H3>\nisReady</H3>\n<PRE>\nint <B>isReady</B>()</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"isReady": "property"}, {})
    wrapper = """
class IRPType:
    @property
    def is_ready(self) -> bool:
        return bool(self.get_com_property(self._com, "isReady"))

    @is_ready.setter
    def is_ready(self, is_ready: bool) -> None:
        self.set_com_property(self._com, "isReady", 1 if is_ready else 0)
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_accepts_lambda_wrapped_param_conversion(tmp_path: Path) -> None:
    """A bool->int conversion inside call_com(lambda: ...) defines the Python-facing param type."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPUnit",
        '<A NAME="setReadOnly(int)"><!-- --></A><H3>\nsetReadOnly</H3>\n<PRE>\nvoid <B>setReadOnly</B>(int readOnly)</PRE>\n',
    )
    _write_annotation_catalog(
        tmp_path,
        "IRPUnit",
        {"setReadOnly": "method"},
        {"setReadOnly": {"codes": [3], "count": 1, "names": ["pVal"], "types": ["int"]}},
    )
    wrapper = """
class IRPUnit:
    def set_read_only(self, read_only: bool) -> None:
        self.call_com(lambda: self._com.setReadOnly(1 if read_only else 0))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPUnit", wrapper) == []


def test_annotation_check_flags_annotation_lying_about_body_conversion(tmp_path: Path) -> None:
    """A conversion body whose annotation does not match the converted type is still flagged."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(tmp_path, "IRPType", {"isReady": "property"}, {})
    wrapper = """
class IRPType:
    @property
    def is_ready(self) -> int:
        return bool(self.get_com_property(self._com, "isReady"))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("is_ready" in issue and "RETURN_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_flags_annotation_lying_about_lambda_conversion(tmp_path: Path) -> None:
    """The lambda-internal conversion binds the annotation to the converted type."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="setReadOnly(int)"><!-- --></A><H3>setReadOnly</H3><PRE>\nvoid <B>setReadOnly</B>(int&nbsp;pVal)</PRE>\n',
    )
    _write_annotation_catalog(
        tmp_path,
        "IRPType",
        {"setReadOnly": "method"},
        {"setReadOnly": {"codes": [3], "count": 1, "names": ["pVal"], "types": ["int"]}},
    )
    wrapper = """
class IRPType:
    def set_read_only(self, read_only: str) -> None:
        self.call_com(lambda: self._com.setReadOnly(1 if read_only else 0))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("'str'" in issue and "converts it to 'bool'" in issue and "PARAMETER_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_accepts_covariant_application_return(tmp_path: Path) -> None:
    """A wrapper annotation naming a registered subclass of the JavaDoc type conforms."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="getApplication()"><!-- --></A><H3>\ngetApplication</H3>\n'
        '<PRE>\n<A HREF="../../../../com/telelogic/rhapsody/core/IRPApplication.html" title="interface in com.telelogic.rhapsody.core">IRPApplication</A> <B>getApplication</B>()</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"getApplication": "method"}, {})
    root = tmp_path
    app_dir = root / "src" / "rhapsody_cli"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "application.py").write_text(
        "from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_application import IRPApplication\n\n\nclass RhapsodyApplication(IRPApplication):\n    pass\n",
        encoding="utf-8",
    )
    (app_dir / "models").mkdir(exist_ok=True)
    core_dir = app_dir / "models" / "com" / "telelogic" / "rhapsody" / "core"
    core_dir.mkdir(parents=True, exist_ok=True)
    (core_dir / "irp_application.py").write_text("class IRPApplication:\n    pass\n", encoding="utf-8")
    wrapper = """
from rhapsody_cli.application import RhapsodyApplication


class IRPType:
    def get_application(self) -> RhapsodyApplication:
        return self.call_com(lambda: self._com.getApplication())
"""
    assert tools.verify_wrapper_annotations(root, "IRPType", wrapper) == []


def test_annotation_check_com_type_overrides_javadoc_object_param(tmp_path: Path) -> None:
    """When the catalog signature records a primitive where JavaDoc wants an object, COM wins."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="setActiveConfiguration(com.telelogic.rhapsody.core.IRPConfiguration)"><!-- --></A>'
        "<H3>\nsetActiveConfiguration</H3>\n"
        "<PRE>\nvoid <B>setActiveConfiguration</B>("
        '<A HREF="../../../../com/telelogic/rhapsody/core/IRPConfiguration.html" '
        'title="interface in com.telelogic.rhapsody.core">IRPConfiguration</A>&nbsp;configuration)</PRE>\n',
    )
    _write_annotation_catalog(
        tmp_path,
        "IRPType",
        {"setActiveConfiguration": "method"},
        {"setActiveConfiguration": {"codes": [8], "count": 1, "names": ["name"], "types": ["str"]}},
    )
    wrapper = """
class IRPType:
    def set_active_configuration(self, name: str) -> None:
        self.call_com(lambda: self._com.setActiveConfiguration(name))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_honors_waiver_ledger(tmp_path: Path) -> None:
    """A waiver row for (interface, member, code) suppresses exactly that finding."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="createNewProject(java.lang.String)"><!-- --></A><H3>\ncreateNewProject</H3>\n<PRE>\nvoid <B>createNewProject</B>(java.lang.String&nbsp;projectLocation)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"createNewProject": "method"}, {})
    todo_dir = tmp_path / "docs" / "reports" / "sync-todo"
    todo_dir.mkdir(parents=True)
    (todo_dir / "annotation-waivers.md").write_text(
        "# Annotation waivers\n\n"
        "## IRPType\n\n"
        "| Member | Code | Evidence |\n"
        "| --- | --- | --- |\n"
        "| create_new_project | RETURN_TYPE_MISMATCH | Documented Python improvement: returns the created project. |\n",
        encoding="utf-8",
    )
    wrapper = """
class IRPType:
    def create_new_project(self, project_location: str) -> IRPProject | None:
        self.call_com(lambda: self._com.createNewProject(project_location))
        return None
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_waiver_does_not_suppress_other_members(tmp_path: Path) -> None:
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="getValue()"><!-- --></A><H3>\ngetValue</H3>\n<PRE>\nint <B>getValue</B>()</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {}, {})
    todo_dir = tmp_path / "docs" / "reports" / "sync-todo"
    todo_dir.mkdir(parents=True)
    (todo_dir / "annotation-waivers.md").write_text(
        "# Annotation waivers\n\n## IRPType\n\n| Member | Code | Evidence |\n| --- | --- | --- |\n| other_member | RETURN_TYPE_MISMATCH | Unrelated waiver. |\n",
        encoding="utf-8",
    )
    wrapper = """
class IRPType:
    def get_value(self) -> str:
        return self.call_com(lambda: self._com.getValue())
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    assert any("get_value" in issue and "RETURN_TYPE_MISMATCH" in issue for issue in issues)


def test_annotation_check_accepts_any_declared_overload(tmp_path: Path) -> None:
    """An annotation conforming to any one declared JavaDoc overload conforms."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="setMode(int)"><!-- --></A><H3>\nsetMode</H3>\n<PRE>\nvoid <B>setMode</B>(int&nbsp;mode)</PRE>\n'
        '<A NAME="setMode(java.lang.String)"><!-- --></A><H3>\nsetMode</H3>\n<PRE>\nvoid <B>setMode</B>(java.lang.String&nbsp;mode)</PRE>\n',
    )
    _write_annotation_catalog(tmp_path, "IRPType", {"setMode": "method"}, {})
    wrapper = """
class IRPType:
    def set_mode(self, mode: str) -> None:
        self.call_com(lambda: self._com.setMode(mode))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def test_annotation_check_sees_every_parameter_kind(tmp_path: Path) -> None:
    """Keyword-only, positional-only, variadic, and staticmethod parameters are presence-checked."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(tmp_path, "IRPType", {}, {})
    wrapper = """
class IRPType:
    def kw_only(self, a: int, *, flag) -> None:
        self.call_com(lambda: self._com.setMode(a))

    @staticmethod
    def build(name) -> int:
        return len(name)

    def positional_only(self, a, /, b: int) -> None:
        self.call_com(lambda: self._com.setMode(a))

    def variadic(self, a: int, *args, **kwargs) -> None:
        self.call_com(lambda: self._com.setMode(a))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)
    flagged = {issue.split(" member '")[1].split("'")[0]: issue for issue in issues if "MISSING_ANNOTATION" in issue}

    assert "parameter 'flag'" in flagged["kw_only"]
    assert "parameter 'name'" in flagged["build"]
    assert "parameter 'a'" in flagged["positional_only"]
    assert "parameter '*args'" in flagged["variadic"] and "parameter '**kwargs'" in flagged["variadic"]


def test_annotation_check_counts_positional_only_parameters(tmp_path: Path) -> None:
    """A positional-only parameter still counts toward the JavaDoc arity and type checks."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(
        tmp_path,
        "IRPType",
        '<A NAME="setMode(int)"><!-- --></A><H3>setMode</H3><PRE>\nvoid <B>setMode</B>(int&nbsp;mode)</PRE>\n',
    )
    # No catalog signature: JavaDoc is the only arity evidence, so the count is judged.
    _write_annotation_catalog(tmp_path, "IRPType", {"setMode": "method"}, {})
    conforming = """
class IRPType:
    def set_mode(self, mode: int, /) -> None:
        self.call_com(lambda: self._com.setMode(mode))
"""
    wrong_type = """
class IRPType:
    def set_mode(self, mode: str, /) -> None:
        self.call_com(lambda: self._com.setMode(mode))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", conforming) == []
    assert any("PARAMETER_TYPE_MISMATCH" in issue for issue in tools.verify_wrapper_annotations(tmp_path, "IRPType", wrong_type))


def _write_annotation_waivers(tmp_path: Path, interface_name: str, rows: str) -> None:
    todo_dir = tmp_path / "docs" / "reports" / "sync-todo"
    todo_dir.mkdir(parents=True, exist_ok=True)
    (todo_dir / "annotation-waivers.md").write_text(
        f"# Annotation waivers\n\n## {interface_name}\n\n| Member | Code | Evidence |\n| --- | --- | --- |\n{rows}",
        encoding="utf-8",
    )


_CREATE_NEW_PROJECT_JAVADOC = (
    '<A NAME="createNewProject(java.lang.String)"><!-- --></A><H3>createNewProject</H3>\n'
    "<PRE>\nvoid <B>createNewProject</B>(java.lang.String&nbsp;projectLocation)</PRE>\n"
)


def test_annotation_check_flags_waiver_without_evidence(tmp_path: Path) -> None:
    """A waiver row with no Evidence text is not a reviewed deviation and fails Step 8."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", _CREATE_NEW_PROJECT_JAVADOC)
    _write_annotation_catalog(tmp_path, "IRPType", {"createNewProject": "method"}, {})
    _write_annotation_waivers(tmp_path, "IRPType", "| create_new_project | RETURN_TYPE_MISMATCH |   |\n")
    wrapper = """
class IRPType:
    def create_new_project(self, project_location: str) -> IRPProject | None:
        return self.wrap(self.call_com(lambda: self._com.createNewProject(project_location)))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)

    assert any("create_new_project" in issue and "waiver" in issue and "Evidence" in issue for issue in issues)


def test_annotation_check_flags_waiver_with_unknown_or_unwaivable_code(tmp_path: Path) -> None:
    """Only the four waivable finding codes name a suppressible finding."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", _CREATE_NEW_PROJECT_JAVADOC)
    _write_annotation_catalog(tmp_path, "IRPType", {"createNewProject": "method"}, {})
    _write_annotation_waivers(
        tmp_path,
        "IRPType",
        "| create_new_project | RETURN_TYPE_MISMACH | Typo in the finding code. |\n" "| get_value | MISSING_ANNOTATION | Presence cannot be waived. |\n",
    )
    wrapper = """
class IRPType:
    def create_new_project(self, project_location: str) -> None:
        self.call_com(lambda: self._com.createNewProject(project_location))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)

    assert any("create_new_project" in issue and "RETURN_TYPE_MISMACH" in issue and "waiver" in issue for issue in issues)
    assert any("get_value" in issue and "MISSING_ANNOTATION" in issue and "waiver" in issue for issue in issues)


def test_annotation_check_flags_stale_waiver(tmp_path: Path) -> None:
    """A waiver that suppresses nothing is stale and fails Step 8."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", _CREATE_NEW_PROJECT_JAVADOC)
    _write_annotation_catalog(tmp_path, "IRPType", {"createNewProject": "method"}, {})
    _write_annotation_waivers(tmp_path, "IRPType", "| create_new_project | RETURN_TYPE_MISMATCH | Left behind after the wrapper was fixed. |\n")
    wrapper = """
class IRPType:
    def create_new_project(self, project_location: str) -> None:
        self.call_com(lambda: self._com.createNewProject(project_location))
"""
    issues = tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper)

    assert any("create_new_project" in issue and "waiver" in issue and "stale" in issue for issue in issues)


def test_annotation_check_does_not_judge_waivers_stale_without_javadoc(tmp_path: Path) -> None:
    """Without the JavaDoc page no JavaDoc-driven finding can fire, so its waiver is not stale."""
    tools = _load_sync_tools()
    _write_annotation_javadoc(tmp_path, "IRPType", "")
    _write_annotation_catalog(tmp_path, "IRPType", {"createNewProject": "method"}, {})
    _write_annotation_waivers(tmp_path, "IRPType", "| create_new_project | RETURN_TYPE_MISMATCH | Documented Python improvement. |\n")
    wrapper = """
class IRPType:
    def create_new_project(self, project_location: str) -> IRPProject | None:
        return self.wrap(self.call_com(lambda: self._com.createNewProject(project_location)))
"""
    assert tools.verify_wrapper_annotations(tmp_path, "IRPType", wrapper) == []


def _write_sweep_interface(root: Path, interface_name: str, module_stem: str, wrapper_body: str, javadoc: str) -> None:
    # ``find_project_root`` needs the validator marker beside docs/java_api.
    (root / "scripts").mkdir(exist_ok=True)
    (root / "scripts" / "validate_model_api.py").write_text("", encoding="utf-8")
    report_dir = root / "docs" / "reports" / Path(*_JAVADOC_PACKAGE_PARTS)
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / f"{interface_name}_api_report.md").write_text(
        f"# Rhapsody API Validation: {interface_name}\n\n"
        "## Summary\n\n"
        f"- Target wrapper: `{interface_name}` (`src/rhapsody_cli/models/com/telelogic/rhapsody/core/{module_stem}.py`)\n",
        encoding="utf-8",
    )
    wrapper_dir = root / "src" / "rhapsody_cli" / "models" / "com" / "telelogic" / "rhapsody" / "core"
    wrapper_dir.mkdir(parents=True, exist_ok=True)
    (wrapper_dir / f"{module_stem}.py").write_text(wrapper_body, encoding="utf-8")
    if javadoc:
        _write_annotation_javadoc(root, interface_name, javadoc)


_GET_VALUE_JAVADOC = '<A NAME="getValue()"><!-- --></A><H3>getValue</H3><PRE>\nint <B>getValue</B>()</PRE>\n'


def test_annotation_sweep_reports_each_interface_with_findings(tmp_path: Path) -> None:
    """The whole-tree sweep runs the annotation check for every interface that has an API report."""
    tools = _load_sync_tools()
    _write_sweep_interface(tmp_path, "IRPThing", "irp_thing", "class IRPThing:\n    def get_value(self) -> str:\n        return self.call_com(lambda: self._com.getValue())\n", _GET_VALUE_JAVADOC)
    _write_sweep_interface(tmp_path, "IRPClean", "irp_clean", "class IRPClean:\n    def get_value(self) -> int:\n        return int(self.call_com(lambda: self._com.getValue()))\n", _GET_VALUE_JAVADOC)
    _write_annotation_catalog(tmp_path, "IRPThing", {"getValue": "method"}, {})

    results = dict(tools.sweep_wrapper_annotations(tmp_path))

    assert list(results) == ["IRPThing"]
    assert any("get_value" in issue and "RETURN_TYPE_MISMATCH" in issue for issue in results["IRPThing"])


def test_annotation_sweep_fails_when_javadoc_is_unavailable(tmp_path: Path) -> None:
    """A sweep must not pass vacuously where the JavaDoc evidence is missing."""
    tools = _load_sync_tools()
    _write_sweep_interface(tmp_path, "IRPThing", "irp_thing", "class IRPThing:\n    def get_value(self) -> int:\n        return self.call_com(lambda: self._com.getValue())\n", "")
    _write_annotation_catalog(tmp_path, "IRPThing", {"getValue": "method"}, {})

    results = dict(tools.sweep_wrapper_annotations(tmp_path))

    assert any("JavaDoc unavailable" in issue for issue in results["IRPThing"])


def _load_verify_sync() -> ModuleType:
    scripts_dir = SKILL_ROOT / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location("rhapsody_sync_skill_verify_sync", scripts_dir / "verify_sync.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_verify_sync_sweep_annotations_flag_reports_every_finding(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """``verify_sync.py --sweep-annotations`` fails on any finding across all reports."""
    tools = _load_sync_tools()
    _write_sweep_interface(tmp_path, "IRPThing", "irp_thing", "class IRPThing:\n    def get_value(self) -> str:\n        return self.call_com(lambda: self._com.getValue())\n", _GET_VALUE_JAVADOC)
    _write_annotation_catalog(tmp_path, "IRPThing", {"getValue": "method"}, {})
    verify_sync = _load_verify_sync()

    exit_code = verify_sync.main(["--sweep-annotations", "--root", str(tmp_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "FAIL: IRPThing member 'get_value'" in captured.err and "RETURN_TYPE_MISMATCH" in captured.err
    assert "1 with findings" in captured.err
    assert tools.sweep_wrapper_annotations(tmp_path)  # the CLI reports what the sweep function finds


def test_verify_sync_sweep_annotations_flag_passes_a_clean_tree(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A clean sweep exits 0 without needing an interface argument."""
    _write_sweep_interface(
        tmp_path,
        "IRPThing",
        "irp_thing",
        "class IRPThing:\n    def get_value(self) -> int:\n        return int(self.call_com(lambda: self._com.getValue()))\n",
        _GET_VALUE_JAVADOC,
    )
    _write_annotation_catalog(tmp_path, "IRPThing", {"getValue": "method"}, {})
    verify_sync = _load_verify_sync()

    exit_code = verify_sync.main(["--sweep-annotations", "--root", str(tmp_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Annotation sweep verified for 1 interface report(s)." in captured.out


def test_verify_sync_requires_an_interface_outside_the_sweep(tmp_path: Path) -> None:
    """The interface stays mandatory for the single-class gate."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "validate_model_api.py").write_text("", encoding="utf-8")
    (tmp_path / "docs" / "java_api").mkdir(parents=True)
    verify_sync = _load_verify_sync()

    with pytest.raises(SystemExit) as exit_info:
        verify_sync.main(["--root", str(tmp_path)])

    assert exit_info.value.code == 2


def test_skill_documents_annotation_verification() -> None:
    """SKILL.md must document the machine-checked annotation conformance rule."""
    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

    assert "verify_sync.py" in skill_text and "MISSING_ANNOTATION" in skill_text
    assert "RETURN_TYPE_MISMATCH" in skill_text
    assert "COM_PARAMETER_TYPE_MISMATCH" in skill_text
    assert "PARAMETER_TYPE_MISMATCH" in skill_text
    assert "PARAMETER_COUNT_MISMATCH" in skill_text
    # Conformance allowances and the waiver ledger are documented rules.
    assert "Body-conversion contracts" in skill_text
    assert "Covariant returns" in skill_text
    assert "COM-authoritative parameters" in skill_text
    assert "annotation-waivers.md" in skill_text
    # The validated ledger and the reproducible whole-tree sweep are documented rules.
    assert "empty Evidence cell" in skill_text and "is stale and fails" in skill_text
    assert "--sweep-annotations" in skill_text
    # The parameter-conversion allowance covers the call_com lambda, not only setters.
    assert "inside the `call_com` lambda" in skill_text
