"""System tests for the root `export` / `import` commands (SWR_XCH_001).

Exercises the strongest end-to-end path available: export a package to
YAML, import it under a new package, and verify the result through the
CLI and the live session project API. Requires Windows + Rhapsody.
"""

import json
from pathlib import Path
from typing import Dict, List, cast

import pytest
import yaml

from rhapsody_cli import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from tests.system.cli.conftest import _run_cli, _unique_name


@pytest.mark.system
class TestTransferCLI:
    """Package export/import round-trips through the real CLI subprocess."""

    @pytest.fixture(autouse=True)
    def _require_rhapsody(self, _require_rhapsody: None) -> None:
        """Skip these tests if no Rhapsody instance is available."""

    @staticmethod
    def _create_package(name: str) -> str:
        """Create a package at project root via CLI and return its path."""
        result = _run_cli("package", "create", "--input", json.dumps({"name": name}))
        assert result.returncode == 0, f"Failed to create package: {result.stderr}"
        return name

    @staticmethod
    def _create_class(pkg_path: str, name: str) -> None:
        """Create a class under a package via CLI."""
        result = _run_cli("class", "create", "--path", pkg_path, "--input", json.dumps({"name": name}))
        assert result.returncode == 0, f"Failed to create class: {result.stderr}"

    def test_export_import_round_trip(self, cli_project: str, tmp_path: Path) -> None:
        """Export a package, import it under a new package, verify the class."""
        src = _unique_name("SrcPkg")
        dst = _unique_name("DstPkg")
        cls_name = _unique_name("TripCls")
        yaml_path = tmp_path / "trip.yaml"
        self._create_package(src)
        self._create_package(dst)
        self._create_class(src, cls_name)

        try:
            export_result = _run_cli("--format", "json", "export", "--path", src, "--file", str(yaml_path))
            assert export_result.returncode == 0, f"export failed: {export_result.stderr}"
            exported = json.loads(export_result.stdout)
            assert exported["elements"] >= 1  # the package's children are exported, not the package itself
            assert exported["file"] == str(yaml_path)
            assert exported["skipped"] == []
            assert yaml_path.exists()

            import_result = _run_cli("--format", "json", "import", "--path", dst, "--file", str(yaml_path), "--yes")
            assert import_result.returncode == 0, f"import failed: {import_result.stderr}"
            stats = json.loads(import_result.stdout)
            assert stats["created"] >= 1
            assert stats["saved"] is True

            view_result = _run_cli("--format", "json", "class", "view", "--path", f"{dst}/{cls_name}")
            assert view_result.returncode == 0, f"class view failed: {view_result.stderr}"
            assert json.loads(view_result.stdout)["name"] == cls_name
        finally:
            _run_cli("package", "delete", "--path", src, "--yes")
            _run_cli("package", "delete", "--path", dst, "--yes")

    def test_export_overwrite_guard_and_no_save(self, cli_project: str, tmp_path: Path) -> None:
        """A second export needs --force; `import --no-save` reports saved=false."""
        pkg = _unique_name("GuardPkg")
        cls_name = _unique_name("GuardCls")
        yaml_path = tmp_path / "guard.yaml"
        self._create_package(pkg)
        self._create_class(pkg, cls_name)

        try:
            first = _run_cli("export", "--path", pkg, "--file", str(yaml_path))
            assert first.returncode == 0, f"first export failed: {first.stderr}"

            blocked = _run_cli("export", "--path", pkg, "--file", str(yaml_path))
            assert blocked.returncode == 2
            assert "already exists" in blocked.stderr

            forced = _run_cli("export", "--path", pkg, "--file", str(yaml_path), "--force")
            assert forced.returncode == 0, f"forced export failed: {forced.stderr}"

            import_result = _run_cli("--format", "json", "import", "--path", pkg, "--file", str(yaml_path), "--yes", "--no-save")
            assert import_result.returncode == 0, f"import failed: {import_result.stderr}"
            stats = json.loads(import_result.stdout)
            assert stats["saved"] is False
            assert stats["found"] >= 1
        finally:
            _run_cli("package", "delete", "--path", pkg, "--yes")

    def test_shuffled_yaml_keeps_type_binding(self, cli_project: str, tmp_path: Path) -> None:
        """A Type declared after its referencing Operation still binds correctly."""
        pkg = _unique_name("ShufflePkg")
        cls_name = _unique_name("ShuffleCls")
        op_name = _unique_name("ShuffleOp")
        type_name = _unique_name("ShuffleType")
        yaml_path = tmp_path / "shuffled.yaml"
        yaml_path.write_text(
            f"""version: 2
project: SystemTestProject
rhapsody-model:
  - type: Package
    name: {pkg}
    children:
      - type: Class
        name: {cls_name}
        children:
          - type: Operation
            name: {op_name}
            return_type: {type_name}
      - type: Type
        name: {type_name}
        kind: Structure
""",
            encoding="utf-8",
        )

        try:
            import_result = _run_cli("--format", "json", "import", "--file", str(yaml_path), "--yes")
            assert import_result.returncode == 0, f"import failed: {import_result.stderr}"
            stats = json.loads(import_result.stdout)
            assert stats["unresolved"] == []

            app = RhapsodyApplication.connect(attach_only=True)
            project = app.active_project()
            assert project is not None, "The CLI fixture must leave an active project open"
            class_element = project.find_nested_element_recursive(cls_name, "Class")
            assert class_element is not None, f"Could not find class {cls_name}"
            operation = class_element.find_nested_element_recursive(op_name, "Operation")
            assert isinstance(operation, IRPOperation), f"Expected IRPOperation, got {type(operation)}"
            assert operation.returns is not None
            assert operation.returns.name == type_name
        finally:
            _run_cli("package", "delete", "--path", pkg, "--yes")

    def test_unlisted_metaclass_round_trips_through_the_cli(self, cli_project: str, tmp_path: Path) -> None:
        """A metaclass with no curated handler is imported, exported and imported again (SWR_XCH_014)."""
        pkg = _unique_name("GenericPkg")
        dst = _unique_name("GenericDst")
        source_yaml = tmp_path / "generic.yaml"
        source_yaml.write_text(
            f"""version: 3
project: SystemTestProject
rhapsody-model:
  - type: Package
    name: {pkg}
    children:
      - type: Comment
        name: GenericNote
        description: A generic note
""",
            encoding="utf-8",
        )
        self._create_package(dst)

        try:
            imported = _run_cli("--format", "json", "import", "--file", str(source_yaml), "--yes")
            assert imported.returncode == 0, f"import failed: {imported.stderr}"
            assert json.loads(imported.stdout)["skipped"] == 0

            export_yaml = tmp_path / "exported.yaml"
            exported = _run_cli("--format", "json", "export", "--path", pkg, "--file", str(export_yaml))
            assert exported.returncode == 0, f"export failed: {exported.stderr}"
            assert json.loads(exported.stdout)["skipped"] == []
            document = cast(Dict[str, object], yaml.safe_load(export_yaml.read_text(encoding="utf-8")))
            specs = cast(List[Dict[str, object]], document["rhapsody-model"])
            assert {"name": "GenericNote", "type": "Comment", "description": "A generic note"} in specs

            reimported = _run_cli("--format", "json", "import", "--path", dst, "--file", str(export_yaml), "--yes")
            assert reimported.returncode == 0, f"re-import failed: {reimported.stderr}"
            stats = json.loads(reimported.stdout)
            assert stats["created"] >= 1
            assert stats["skipped"] == 0

            app = RhapsodyApplication.connect(attach_only=True)
            project = app.active_project()
            assert project is not None, "The CLI fixture must leave an active project open"
            target = cast(IRPPackage, project.find_nested_element_recursive(dst, "Package"))
            assert target is not None, f"Could not find package {dst}"
            note = target.find_nested_element_recursive("GenericNote", "Comment")
            assert note is not None, "The generic Comment did not survive the round trip"
        finally:
            _run_cli("package", "delete", "--path", pkg, "--yes")
            _run_cli("package", "delete", "--path", dst, "--yes")
