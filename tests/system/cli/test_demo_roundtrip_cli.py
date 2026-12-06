"""System tests for demo-created models surviving an export/import round-trip.

Each demo is run through the real CLI with ``--keep`` so its isolated project
survives the run. That project is opened, exported, imported into a project in
a different directory, and exported again. The two YAML documents must
describe the same model elements. Everything is driven through CLI subprocess
calls; only filesystem inspection and YAML parsing happen in-process.

This test switches projects many times and is opt-in: set
``RHAPSODY_DEMO_ROUNDTRIP=1`` to run it. It passes standalone, but in the full
system suite it leaves the long-lived shared Rhapsody instance unstable for
the tests that follow.
"""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Generator, List, Optional, Set

import pytest
import yaml

from tests.system.cli.conftest import _run_cli

DEMO_ROOT = Path(tempfile.gettempdir()) / "rhapsody-cli-demo"
DEMOS: List[str] = [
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


def _sort_lists(value: object) -> object:
    """Sort every list recursively so re-export order cannot affect equality."""
    if isinstance(value, dict):
        return {key: _sort_lists(item) for key, item in value.items()}
    if isinstance(value, list):
        items = [_sort_lists(item) for item in value]
        return sorted(items, key=lambda item: json.dumps(item, sort_keys=True, default=str))
    return value


def _drop_default_void(value: object) -> object:
    """Remove Rhapsody's implicit ``void`` return type from the comparison."""
    if isinstance(value, dict):
        return {key: _drop_default_void(item) for key, item in value.items() if not (key == "return_type" and item == "void")}
    if isinstance(value, list):
        return [_drop_default_void(item) for item in value]
    return value


def _fingerprint(data: Dict[str, object]) -> str:
    """Fingerprint a YAML document, ignoring project name and implicit defaults."""
    without_project = {key: value for key, value in data.items() if key != "project"}
    return json.dumps(_sort_lists(_drop_default_void(without_project)), sort_keys=True, default=str)


def _open_project(project_file: str) -> subprocess.CompletedProcess[str]:
    """Open a project, retrying once when the COM server is momentarily busy."""
    result = _run_cli("project", "open", project_file, timeout=120)
    if result.returncode != 0:
        result = _run_cli("project", "open", project_file, timeout=120)
    return result


@pytest.mark.system
class TestDemoExportImportRoundTrip:
    """All demo content survives export and re-import into another folder."""

    @pytest.fixture(autouse=True)
    def _require_rhapsody(self, _require_rhapsody: None) -> None:
        """Skip unless explicitly opted in; this test needs its own session."""
        if os.environ.get("RHAPSODY_DEMO_ROUNDTRIP") != "1":
            pytest.skip("demo round-trip is opt-in: set RHAPSODY_DEMO_ROUNDTRIP=1")

    @pytest.fixture(autouse=True)
    def _restore_active_project(self) -> Generator[None, None, None]:
        """Reopen the project that was active before the round-trips.

        The round-trips open demo projects and create a new project in another
        folder. Without restoring the original project, later system tests
        cannot see the session fixture's project.
        """
        original: Optional[str] = None
        listing = _run_cli("project", "list", "--format", "json")
        if listing.returncode == 0:
            projects = json.loads(listing.stdout).get("projects", [])
            if projects:
                original = str(projects[0]["filename"])
        yield
        if original:
            try:
                _open_project(original)
            except subprocess.TimeoutExpired:
                # The COM server can be left busy by a long suite; other tests
                # tolerate the leftover project, so do not fail this one here.
                pass

    @staticmethod
    def _demo_project_file(demo: str, known: Set[Path]) -> Path:
        """Locate the project file created by the most recent demo run."""
        demo_dir = DEMO_ROOT / demo
        candidates = [path for path in demo_dir.iterdir() if path.is_dir() and path not in known] if demo_dir.exists() else []
        assert candidates, f"demo {demo} did not create a run directory"
        newest = max(candidates, key=lambda path: path.stat().st_mtime)
        project_files = sorted(newest.glob("*.rpyx")) + sorted(newest.glob("*.rpy"))
        assert project_files, f"no project file found in {newest}"
        return project_files[0]

    @classmethod
    def _round_trip(cls, demo: str, work_dir: Path, output_format: str) -> None:
        """Run one demo through a full export/import/export comparison."""
        work_dir.mkdir(parents=True, exist_ok=True)
        demo_dir = DEMO_ROOT / demo
        known = {path for path in demo_dir.iterdir() if path.is_dir()} if demo_dir.exists() else set()

        run = _run_cli("demo", demo, "--keep", "--format", output_format, timeout=180)
        assert run.returncode == 0, f"demo {demo} failed: {run.stderr}"

        project_file = cls._demo_project_file(demo, known)
        run_directory = project_file.parent
        try:
            opened = _open_project(str(project_file))
            assert opened.returncode == 0, f"project open failed for {demo}: {opened.stderr}"

            source_yaml = work_dir / "source.yaml"
            exported = _run_cli("export", "--file", str(source_yaml), "--format", output_format)
            assert exported.returncode == 0, f"export failed for {demo}: {exported.stderr}"
            source = yaml.safe_load(source_yaml.read_text(encoding="utf-8"))
            assert isinstance(source, dict)

            imported_dir = work_dir / "imported"
            imported_dir.mkdir(parents=True, exist_ok=True)
            created = _run_cli("project", "new", str(imported_dir), f"Imported_{demo.replace('-', '_')}", "--format", output_format, timeout=120)
            assert created.returncode == 0, f"project new failed for {demo}: {created.stderr}"

            imported = _run_cli("import", "--file", str(source_yaml), "--yes", "--format", output_format)
            assert imported.returncode == 0, f"import failed for {demo}: {imported.stderr}"

            target_yaml = work_dir / "reexport.yaml"
            reexported = _run_cli("export", "--file", str(target_yaml), "--format", output_format)
            assert reexported.returncode == 0, f"re-export failed for {demo}: {reexported.stderr}"
            target = yaml.safe_load(target_yaml.read_text(encoding="utf-8"))
            assert isinstance(target, dict)

            assert _fingerprint(source) == _fingerprint(target), f"demo {demo} changed content after import"
        finally:
            shutil.rmtree(run_directory, ignore_errors=True)

    @pytest.mark.parametrize(
        ("output_format", "demo_index"),
        [("table", 0), ("json", 1), ("csv", 2)],
    )
    def test_every_demo_round_trips(self, cli_connection: None, tmp_path: Path, output_format: str, demo_index: int) -> None:
        """One case per CLI format; the three cases together cover every demo.

        Splitting the demos keeps the number of live project switches per case
        low enough for the shared Rhapsody instance to stay stable.
        """
        failures: List[str] = []
        for demo in DEMOS[demo_index::3]:
            try:
                self._round_trip(demo, tmp_path / demo, output_format)
            except Exception as exc:  # noqa: BLE001 - collect every demo's failure
                failures.append(f"{demo}: {exc}")
        assert not failures, "Demo export/import round-trip failures:\n" + "\n".join(failures)
