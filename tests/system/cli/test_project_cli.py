"""System tests for the `project` CLI command group.

Tests project lifecycle: new, list, close, open — all via subprocess.

Each test saves before a project switch and restores the shared session project
afterwards, so the lifecycle cases do not affect the tests that follow.
"""

import json
from pathlib import Path
from typing import Generator

import pytest

from rhapsody_cli import RhapsodyApplication
from tests.system.cli.conftest import _run_cli, _unique_name


@pytest.mark.system
class TestProjectCLI:
    """Test project CLI commands via subprocess."""

    @pytest.fixture(autouse=True)
    def _require_rhapsody(self, _require_rhapsody: None) -> None:
        """Skip these tests if no Rhapsody instance is available."""

    @pytest.fixture(autouse=True)
    def _restore_active_project(self, cli_project: str, test_project_dir: Path) -> Generator[None, None, None]:
        """Save before the switch and reopen the session project afterwards.

        Depending on ``cli_project`` makes the session project exist before the
        test switches away from it.
        """
        project_file = str(test_project_dir / f"{cli_project}.rpyx")
        app = RhapsodyApplication.connect(attach_only=True)
        app.save_all()
        yield
        app = RhapsodyApplication.connect(attach_only=True)
        try:
            app.save_all()
        except Exception:  # no active project after a close; nothing to save
            pass
        listing = _run_cli("project", "list", "--format", "json")
        names = [project["name"] for project in json.loads(listing.stdout)["projects"]]
        if cli_project not in names:
            opened = _run_cli("project", "open", project_file, timeout=120)
            if opened.returncode != 0:
                opened = _run_cli("project", "open", project_file, timeout=120)
            assert opened.returncode == 0, f"could not restore project {project_file}: {opened.stderr}"

    def test_project_new_creates_project(self, cli_project: str, tmp_path: Path) -> None:
        """`project new` creates a project and it appears in `project list`."""
        name = _unique_name("NewProj")
        created = _run_cli("project", "new", str(tmp_path / name), name, timeout=120)
        assert created.returncode == 0, created.stderr

        listing = _run_cli("project", "list", "--format", "json")
        assert listing.returncode == 0, listing.stderr
        projects = json.loads(listing.stdout)["projects"]
        assert any(project["name"] == name for project in projects)

    def test_project_list_shows_open_project(self, cli_project: str) -> None:
        """Test that `project list` shows the open project."""
        result = _run_cli("project", "list")
        assert result.returncode == 0
        assert cli_project in result.stdout

    def test_project_close_removes_from_list(self, cli_project: str) -> None:
        """`project close` closes the live active project, not a stale cached field."""
        closed = _run_cli("project", "close", "--yes", "--format", "json")
        assert closed.returncode == 0, closed.stderr
        assert json.loads(closed.stdout)["closed"] is True

        listing = _run_cli("project", "list", "--format", "json")
        assert listing.returncode == 0, listing.stderr
        assert cli_project not in [project["name"] for project in json.loads(listing.stdout)["projects"]]

    def test_project_open_existing_project(self, cli_project: str, test_project_dir: Path) -> None:
        """A closed project can be reopened from its file path."""
        project_file = str(test_project_dir / f"{cli_project}.rpyx")
        closed = _run_cli("project", "close", "--yes")
        assert closed.returncode == 0, closed.stderr
        opened = _run_cli("project", "open", project_file, timeout=120)
        assert opened.returncode == 0, opened.stderr

        listing = _run_cli("project", "list", "--format", "json")
        assert cli_project in [project["name"] for project in json.loads(listing.stdout)["projects"]]
