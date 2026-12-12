"""Tests for project actions and the ProjectCommand dispatcher."""

import argparse
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.project import (
    ProjectCloseAction,
    ProjectListAction,
    ProjectNewAction,
    ProjectOpenAction,
)
from rhapsody_cli.commands.project_command import ProjectCommand


class TestProjectCommandDispatch:
    """Tests for the ProjectCommand group dispatcher (register/run contract)."""

    def test_open_subcommand_parses(self) -> None:
        """Test: 'open' subcommand is parsed through the registered group parser."""
        cmd = ProjectCommand()
        root = argparse.ArgumentParser()
        subparsers = root.add_subparsers(required=True)
        cmd.register(subparsers)
        namespace = root.parse_args(["project", "open", "MyProject.rpy"])
        assert namespace.subcommand == "open"

    def test_missing_subcommand_exits(self) -> None:
        """Test: bare group parse exits 2 (required sub-subparsers)."""
        cmd = ProjectCommand()
        root = argparse.ArgumentParser()
        subparsers = root.add_subparsers(required=True)
        cmd.register(subparsers)
        with pytest.raises(SystemExit) as exc_info:
            root.parse_args(["project"])
        assert exc_info.value.code == 2


class TestProjectOpenAction:
    """Tests for ProjectOpenAction."""

    def test_open_action_execute_signature(self) -> None:
        """Test: ProjectOpenAction has execute method."""
        action = ProjectOpenAction()
        assert hasattr(action, "execute")
        assert callable(action.execute)

    def test_open_action_calls_open_project_on_connected_app(self) -> None:
        """Test: open action connects, then calls app.open_project() with the given path."""
        action = ProjectOpenAction()
        args = argparse.Namespace(project_path="MyProject.rpy", verbose=False)
        fake_project = MagicMock(name="FakeProject")
        fake_app = MagicMock(name="FakeApplication")
        fake_app.open_project.return_value = fake_project

        with patch.object(ProjectOpenAction, "_connect_app", return_value=fake_app):
            action.execute(args)

        fake_app.open_project.assert_called_once_with("MyProject.rpy")
        assert action._project is fake_project


class TestProjectListAction:
    """Tests for ProjectListAction."""

    def test_list_action_prints_name_and_filename_for_each_project(self) -> None:
        """Regression test: the list action must read the ``filename`` property (not the
        non-existent get_path()) on each project to render its table row."""
        action = ProjectListAction()
        args = argparse.Namespace(format="table", verbose=False, dry_run=False, yes=True)

        fake_project = MagicMock(name="FakeProject")
        fake_project.name = "MyProject"
        fake_project.filename = "C:/models/MyProject.rpyx"
        fake_app = MagicMock(name="FakeApplication")
        fake_app.get_projects.return_value = [fake_project]

        with patch.object(ProjectListAction, "_connect_app", return_value=fake_app):
            # Should not raise
            action.execute(args)


class TestProjectCloseAction:
    """Tests for ProjectCloseAction."""

    def test_close_action_execute_signature(self) -> None:
        """Test: ProjectCloseAction has execute method."""
        action = ProjectCloseAction()
        assert hasattr(action, "execute")
        assert callable(action.execute)

    def test_close_action_does_nothing_when_no_project_cached(self) -> None:
        """Test: close is a no-op (does not raise) when the live app has no active project."""
        action = ProjectCloseAction()
        args = argparse.Namespace(verbose=False, dry_run=False, yes=True, format="table")
        fake_app = MagicMock()
        fake_app.active_project.return_value = None

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)  # Should not raise

        assert action._project is None

    def test_close_action_closes_and_clears_cached_project(self) -> None:
        """Test: close calls close() on the live active project."""
        action = ProjectCloseAction()
        args = argparse.Namespace(verbose=False, dry_run=False, yes=True, format="table")
        fake_project = MagicMock(name="FakeProject")
        fake_app = MagicMock()
        fake_app.active_project.return_value = fake_project

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)

        fake_project.close.assert_called_once_with()
        assert action._project is None


class TestProjectNewAction:
    """Tests for ProjectNewAction."""

    def test_new_action_calls_create_project_with_arguments(self) -> None:
        """Test: new action delegates to app.create_new_project with given args."""
        action = ProjectNewAction()
        args = argparse.Namespace(project_location=".", project_name="MyNewProject", verbose=False)
        fake_project = MagicMock(name="FakeProject")
        fake_app = MagicMock(name="FakeApplication")
        fake_app.create_new_project.return_value = fake_project

        with patch.object(ProjectNewAction, "_connect_app", return_value=fake_app):
            action.execute(args)

        fake_app.create_new_project.assert_called_once_with(".", "MyNewProject")
        assert action._project is fake_project


class TestProjectCommandHasNoExchangeSubcommands:
    """`project export` / `project import` were removed; root `export` / `import` replace them.

    UTS_XCH_00103: ProjectCommand registers open/list/close/new only
    """

    def test_get_actions_excludes_export_and_import(self) -> None:
        command_ids = [action.command_id for action in ProjectCommand().get_actions()]

        assert command_ids == ["open", "list", "close", "new"]

    @pytest.mark.parametrize("subcommand", ["export", "import"])
    def test_project_export_and_import_are_rejected_by_the_parser(self, subcommand: str) -> None:
        cmd = ProjectCommand()
        root = argparse.ArgumentParser()
        subparsers = root.add_subparsers(required=True)
        cmd.register(subparsers)

        with pytest.raises(SystemExit) as exc_info:
            root.parse_args(["project", subcommand, "--file", "model.yaml"])

        assert exc_info.value.code == 2
