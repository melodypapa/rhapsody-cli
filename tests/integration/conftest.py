"""Integration test configuration."""

import shutil
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Generator, Optional, Tuple

import pytest
from pytest import Config, FixtureRequest

from rhapsody_cli import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_application import IRPApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_slot import IRPInstanceSlot
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_specification import IRPInstanceSpecification
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.conftest import ui_is_hidden
from tests.java_api_bridge import JavaApiBridge

# Add unit directory to Python path so imports from unit tests work
sys.path.insert(0, str(Path(__file__).parent.parent / "unit"))

TEST_PROJECT_DIR = Path(__file__).parent.parent.parent / "demos" / "test_project"
TEST_PROJECT_NAME = "TestProject"


def pytest_addoption(parser: Config) -> None:
    """Add custom command line options for integration tests."""
    parser.addoption(
        "--keep-test-artifacts",
        action="store_true",
        default=False,
        help="Keep test artifacts after integration test run for debugging",
    )
    parser.addoption(
        "--java-api-tests",
        action="store_true",
        default=False,
        help="Run the in-process JVM bridge self-tests (native JVM threads call COM without CoInitialize)",
    )


def _safe_cleanup_test_project(app: RhapsodyApplication, project_dir: Path) -> None:
    """Safely clean up test project with proper file handle management.

    This function implements proper cleanup sequence to avoid file lock issues:
    1. Close all projects to release COM file handles
    2. Wait for Windows file system to release locks
    3. Delete the project directory

    Note: Auto-save is now enabled when projects are created/opened,
    so saves are handled automatically without explicit save calls.

    Args:
        app: The Rhapsody application instance
        project_dir: Path to the project directory to clean up
    """
    try:
        # Persist edits made by earlier tests before any project switch; otherwise
        # Rhapsody shows a modal "Save changes?" dialog that blocks COM automation.
        app.save_all()
        # Close all open projects first to release COM file handles.
        # IRPApplication exposes no closeAllProjects COM member, so close each
        # project individually through its exposed close() member.
        for project in app.projects:
            try:
                project.close()
            except Exception as exc:
                print(f"Warning: could not close project {project.name!r}: {exc}")

        # Wait a moment for file handles to be released (Windows file system latency)
        time.sleep(0.5)

        # Now safe to delete directory
        if project_dir.exists():
            shutil.rmtree(project_dir)

    except Exception as e:
        print(f"Warning: Could not fully clean up test project: {e}")
        # Try to at least remove files we can individually
        if project_dir.exists():
            try:
                for item in project_dir.iterdir():
                    if item.is_file():
                        try:
                            item.unlink()
                        except Exception:
                            # Skip files that are still locked
                            pass
            except Exception:
                # If we can't clean up files, at least we tried
                pass


def reopen_project(app: IRPApplication, project_path: str) -> IRPProject:
    """Open ``project_path`` after closing whatever project is active.

    Rhapsody faults with ``RPC_E_SERVERFAULT`` and shows a blocking modal
    ("an unnamed file contains an incorrect path") when ``openProject`` is
    called for a project that is still open. Saving and closing first keeps
    the COM session usable for the rest of the run.
    """
    app.save_all()
    active = app.active_project()

    def normalize(value: object) -> str:
        return str(value).replace("/", "\\").lower()

    if active is not None and normalize(active.get_full_path_name()) == normalize(project_path):
        # Already open: openProject on an open project raises RPC_E_SERVERFAULT.
        return active
    # Switching projects: close every open project so a hidden duplicate cannot
    # leave a modal "incorrect path" dialog blocking the COM thread.
    for open_project in app.projects:
        open_project.close()
    app.save_all()
    project = app.open_project(project_path)
    if project is None:
        raise RuntimeError(f"Rhapsody did not report an active project after opening {project_path}")
    return project


@pytest.fixture(scope="session")
def rhapsody_app(rhapsody_instance: Optional[RhapsodyApplication], request: FixtureRequest) -> Optional[RhapsodyApplication]:
    """Session-scoped Rhapsody application fixture.

    Uses the shared ``rhapsody_instance`` owner (see ``tests/conftest.py``) rather
    than launching its own, so the Rhapsody lifecycle is owned in exactly one
    place. Returns ``None`` when Rhapsody is unavailable; the ``_require_rhapsody``
    autouse fixture then skips the session.
    """
    app = rhapsody_instance
    if app is None:
        return None
    if not ui_is_hidden(request.config):
        # Only when the caller explicitly opted into the visible UI.
        try:
            app.bring_window_to_top()
        except Exception:
            pass  # If bring_window_to_top fails, continue anyway
    return app


@pytest.fixture(scope="session", autouse=True)
def rhapsody_session(rhapsody_app: Optional[RhapsodyApplication]) -> Generator[Optional[RhapsodyApplication], None, None]:
    """Connect once for entire test session, disconnect at end.

    Creates a session file that persists across all integration tests,
    improving performance by avoiding repeated connect/disconnect cycles.
    The file is only written when a Rhapsody instance was actually obtained;
    a ``connected: true`` record with no live instance would mislead CLI
    commands that discover the app through the session file.

    A new Rhapsody instance is launched with the GUI hidden by default for
    stability; ``--rhapsody-visible-ui`` opts into the visible GUI for cases
    that exercise visible rendering.

    The session file is stored in the user's home directory and has a
    long timeout (30 minutes) to accommodate slow test runs.

    Yields:
        The connected application instance, or ``None`` when unavailable.
    """
    from rhapsody_cli.session import Session, SessionManager

    session_manager = SessionManager()

    if rhapsody_app is not None:
        # Create session file with long timeout for integration tests
        now = datetime.now()
        session: Session = {
            "connected": True,
            "instance_type": "launched",  # We're launching a new instance
            "connected_at": now.isoformat(),
            "last_activity": now.isoformat(),
            "timeout_minutes": 30,  # Long timeout for test session
        }
        session_manager.save(session)

    yield rhapsody_app

    # Cleanup: clear session file at end
    if rhapsody_app is not None:
        session_manager.clear()


@pytest.fixture(scope="session", autouse=True)
def _require_rhapsody(rhapsody_app: RhapsodyApplication) -> None:
    """Skip the entire integration session if no Rhapsody instance is available."""
    try:
        _ = rhapsody_app.is_hidden_ui
    except Exception as exc:
        pytest.skip(f"No running Rhapsody available: {exc}", allow_module_level=False)


@pytest.fixture(scope="session")
def _test_project_directory(rhapsody_app: RhapsodyApplication) -> Generator[Path, None, None]:
    """Create and clean up the shared test-project files once per integration session."""
    if TEST_PROJECT_DIR.exists():
        _safe_cleanup_test_project(rhapsody_app, TEST_PROJECT_DIR)

    TEST_PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    project = rhapsody_app.create_new_project(str(TEST_PROJECT_DIR), TEST_PROJECT_NAME)
    if project is None:
        raise RuntimeError("Rhapsody did not report an active project after project creation")

    project.allow_auto_save(1)
    # Do NOT delete the project directory here. Rhapsody still owns the model
    # database until the session-scoped instance fixture quits it; removing the
    # .rpyx files underneath a live server crashes RP_DB_DLL.dll with
    # 0xc0000005 (confirmed in the Windows event log). The next session cleans
    # the directory at startup, before any project is opened.
    yield TEST_PROJECT_DIR


@pytest.fixture(scope="function")
def test_project(rhapsody_app: RhapsodyApplication, _test_project_directory: Path) -> IRPProject:
    """Return a fresh wrapper for the active shared test project for each test.

    Other integration tests may switch or reopen projects. Reacquire the COM
    wrapper at each function boundary instead of reusing a stale session object.
    """
    project = rhapsody_app.active_project()
    if project is None or project.name != TEST_PROJECT_NAME:
        # A previous test may have switched projects and left unsaved edits;
        # save before reopening or Rhapsody blocks on a modal save dialog.
        rhapsody_app.save_all()
        project = rhapsody_app.open_project(str(_test_project_directory / f"{TEST_PROJECT_NAME}.rpyx"))

    project.allow_auto_save(1)
    return project


@pytest.fixture(scope="session")
def java_bridge(request: FixtureRequest) -> Generator[JavaApiBridge, None, None]:
    """One JVM for the whole integration session, for the Java bridge tests only.

    Skipped by default: Rhapsody's JNI layer calls COM from native JVM threads
    that were never COM-initialized, producing ``Windows fatal exception: code
    0x800401f0``. Opt in with ``--java-api-tests`` in a fresh process.
    """
    if not request.config.getoption("--java-api-tests", default=False):
        pytest.skip("Java API bridge requires --java-api-tests (native JVM threads call COM without CoInitialize)")
    bridge = JavaApiBridge()
    bridge.start()
    try:
        yield bridge
    finally:
        bridge.shutdown()


@pytest.fixture
def spec_and_slot(test_project: IRPProject) -> Generator[Tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification], None, None]:
    """Build a real InstanceSpecification through COM only.

    pywin32 lacks ``addInstanceSpecification``; the wrapper uses the documented
    ``addNewAggr`` metaclass factory plus the ``classifier`` property. Keeping the
    fixture COM-only avoids starting a JVM, whose native threads call COM without
    ``CoInitialize`` and fault with 0x800401f0 during a full pytest run.
    """
    from win32com.client import CastTo

    package_name = f"JavaSpec_{uuid.uuid4().hex[:8]}"
    package = test_project.add_package(package_name)
    try:
        classifier = package.add_class("SpecCls")
        classifier.add_attribute("key")
        spec = IRPInstanceSpecification(CastTo(package.add_instance_specification("Spec", classifier)._com, "IRPInstanceSpecification"))
        value_spec = IRPInstanceSpecification(CastTo(package.add_instance_specification("ValueSpec", classifier)._com, "IRPInstanceSpecification"))

        spec.populate_slots()
        slots = list(spec.instance_slots)
        assert len(slots) >= 1
        yield spec, slots[0], value_spec
    finally:
        package.delete_from_project()
