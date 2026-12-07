"""Unit tests for the build-run demo action (PDF sections 14-19)."""

import argparse
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.build_run import BuildRunDemo, BuildRunDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner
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
    monkeypatch.setattr("rhapsody_cli.actions.demo.support.DEMO_ROOT", tmp_path)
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

    def fake_open_demo_project(app_arg: RhapsodyApplication, runner: DemoRunner, example_name: str, language: str) -> IRPProject:
        assert language == "Java"
        runner.step("Set application language to Java", lambda: setattr(app_arg, "language", language))
        return cast(IRPProject, runner.step("Create and open throwaway project Demo_BuildRun", lambda: project))

    monkeypatch.setattr("rhapsody_cli.actions.demo.build_run.find_java_toolchain", lambda: tmp_path)
    monkeypatch.setattr("rhapsody_cli.actions.demo.build_run.open_demo_project", fake_open_demo_project)
    monkeypatch.setattr("rhapsody_cli.actions.demo.build_run.cleanup_demo_project", MagicMock())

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

    def fake_open_demo_project(app_arg: RhapsodyApplication, runner: DemoRunner, example_name: str, language: str) -> IRPProject:
        assert previous_project.close.call_count == 1
        runner.step("Set application language to Java", lambda: setattr(app_arg, "language", language))
        return cast(IRPProject, runner.step("Create and open throwaway project Demo_BuildRun", lambda: demo_project))

    monkeypatch.setattr("rhapsody_cli.actions.demo.build_run.find_java_toolchain", lambda: tmp_path)
    monkeypatch.setattr("rhapsody_cli.actions.demo.build_run.open_demo_project", fake_open_demo_project)
    monkeypatch.setattr("rhapsody_cli.actions.demo.build_run.cleanup_demo_project", MagicMock())

    BuildRunDemo(cast(RhapsodyApplication, app)).run()

    previous_project.close.assert_called_once_with()
    app.open_project.assert_called_once_with(str(tmp_path / "Existing.rpyx"))
    restored_project.become_active_project.assert_called_once_with()
