"""Unit tests for the build-run demo action (PDF sections 14-19)."""

import argparse
import json
from pathlib import Path
from typing import Optional, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.build_run import BuildRunDemo, BuildRunDemoAction
from rhapsody_cli.actions.demo.support import DemoEnvironment, DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


def test_action_registration() -> None:
    action = BuildRunDemoAction()
    assert action.command_id == "build-run"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["build-run"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, BuildRunDemoAction) for action in DEMO_ACTIONS)


def test_build_run_skips_when_jdk_is_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty configured JDK directory skips generation/build/run cleanly."""
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setenv("RHAPSODY_DEMO_JDK", str(tmp_path))
    app = MagicMock()
    app.language = "C++"
    app.projects = []
    app.active_project.return_value = None
    project = MagicMock()
    app.create_new_project.return_value = project

    summary = BuildRunDemo(cast(RhapsodyApplication, app)).run()

    assert summary["skipped"] == ["SKIP [3/16] Build and run: no JDK found (set RHAPSODY_DEMO_JDK)"]
    assert app.language == "C++"
    app.generate.assert_not_called()
    app.build.assert_not_called()
    app.run_application.assert_not_called()
    app.open_project.assert_not_called()
    project.close.assert_called_once()
    assert not Path(summary["results"]["project_file"]).exists()


def test_build_run_sets_project_language_to_java(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app = MagicMock()
    app.language = "C++"
    app.projects = []
    app.active_project.return_value = None
    project = MagicMock()
    package = MagicMock()
    writer = MagicMock()
    operation = MagicMock()
    configuration = MagicMock()
    component = MagicMock()
    project.add_package.return_value = package
    package.add_class.return_value = writer
    writer.add_operation.return_value = operation
    project.active_configuration = configuration
    project.active_component = component

    def fake_open_demo_project(self: DemoRunner, app_arg: RhapsodyApplication, example_name: str, language: Optional[str] = None) -> IRPProject:
        assert language == "Java"
        self.step("Set application language to Java", lambda: setattr(app_arg, "language", language))
        return cast(IRPProject, self.step("Create and open throwaway project Demo_BuildRun", lambda: project))

    monkeypatch.setattr(DemoEnvironment, "find_java_toolchain", lambda: tmp_path)
    monkeypatch.setattr(DemoRunner, "open_project", fake_open_demo_project)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    summary = BuildRunDemo(cast(RhapsodyApplication, app)).run()

    assert app.language == "C++"
    project.set_language.assert_not_called()
    project.save.assert_called_once_with()
    app.generate.assert_called_once_with()
    app.build.assert_called_once_with()
    app.run_application.assert_called_once_with()
    app.terminate_application.assert_called_once_with()
    assert summary["results"]["ran"] == "True"
    assert len(summary["steps"]) == 16


def test_build_run_restores_open_projects_after_demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app = MagicMock()
    app.language = "C++"
    previous_project = MagicMock()
    previous_project.current_directory = str(tmp_path)
    previous_project.filename = "Existing.rpyx"
    restored_project = MagicMock()
    app.projects = [previous_project]
    app.active_project.return_value = previous_project
    app.open_project.return_value = restored_project
    previous_project.close.side_effect = lambda: setattr(app, "projects", [])

    demo_project = MagicMock()
    package = MagicMock()
    writer = MagicMock()
    operation = MagicMock()
    demo_project.add_package.return_value = package
    package.add_class.return_value = writer
    writer.add_operation.return_value = operation
    demo_project.active_configuration = MagicMock()
    demo_project.active_component = MagicMock()

    def fake_open_demo_project(self: DemoRunner, app_arg: RhapsodyApplication, example_name: str, language: Optional[str] = None) -> IRPProject:
        assert previous_project.close.call_count == 1
        self.step("Set application language to Java", lambda: setattr(app_arg, "language", language))
        return cast(IRPProject, self.step("Create and open throwaway project Demo_BuildRun", lambda: demo_project))

    monkeypatch.setattr(DemoEnvironment, "find_java_toolchain", lambda: tmp_path)
    monkeypatch.setattr(DemoRunner, "open_project", fake_open_demo_project)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    BuildRunDemo(cast(RhapsodyApplication, app)).run()

    previous_project.close.assert_called_once_with()
    app.open_project.assert_called_once_with(str(tmp_path / "Existing.rpyx"))
    restored_project.become_active_project.assert_called_once_with()


def test_build_run_restores_active_project_missing_from_open_projects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An active project that is not among the open projects is closed and reopened, then made active."""
    app = MagicMock()
    app.language = "C++"
    open_project_mock = MagicMock()
    open_project_mock.current_directory = str(tmp_path)
    open_project_mock.filename = "Open.rpyx"
    active = MagicMock()
    active.current_directory = str(tmp_path)
    active.filename = "Active.rpyx"
    app.projects = [open_project_mock]
    app.active_project.return_value = active

    demo_project = MagicMock()
    package = MagicMock()
    writer = MagicMock()
    operation = MagicMock()
    demo_project.add_package.return_value = package
    package.add_class.return_value = writer
    writer.add_operation.return_value = operation
    demo_project.active_configuration = MagicMock()
    demo_project.active_component = MagicMock()
    app.create_new_project.return_value = demo_project
    restored = MagicMock()
    app.open_project.side_effect = lambda filename: restored

    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())
    monkeypatch.setattr(DemoEnvironment, "find_java_toolchain", lambda: tmp_path)

    summary = BuildRunDemo(cast(RhapsodyApplication, app)).run()

    assert summary["results"]["ran"] == "True"
    active.close.assert_called_once_with()
    opened_files = [call.args[0] for call in app.open_project.call_args_list]
    assert str(tmp_path / "Active.rpyx") in opened_files
    restored.become_active_project.assert_called_once_with()
    assert app.language == "C++"


def test_build_run_still_restores_when_the_demo_project_never_opened(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A failed open still runs the restore path and leaves the language untouched."""
    app = MagicMock()
    app.language = "C++"
    app.projects = []
    app.active_project.return_value = None

    def failing_open_project(self: DemoRunner, app_arg: RhapsodyApplication, example_name: str, language: Optional[str] = None) -> IRPProject:
        raise RuntimeError("open failed")

    monkeypatch.setattr(DemoRunner, "open_project", failing_open_project)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())
    monkeypatch.setattr(DemoEnvironment, "find_java_toolchain", lambda: tmp_path)

    with pytest.raises(RuntimeError, match="open failed"):
        BuildRunDemo(cast(RhapsodyApplication, app)).run()

    assert app.language == "C++"
    app.open_project.assert_not_called()


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "build-run", "steps": ["OK   [1/16] step"], "results": {"ran": "True"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(BuildRunDemo, "run", lambda self: summary)
    monkeypatch.setattr(BuildRunDemoAction, "validate_session", lambda self: None)

    action = BuildRunDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"ran": "True"}
