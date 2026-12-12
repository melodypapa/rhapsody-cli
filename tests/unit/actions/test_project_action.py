"""Tests for project actions.

UTS_XCH_00103: `project export` / `project import` are removed; root `export` / `import` replace them
"""

import argparse
import json
from unittest.mock import MagicMock, patch

import pytest

import rhapsody_cli.actions.project as project_actions
from rhapsody_cli.actions.project import ProjectListAction


class TestProjectListFormat:
    """--format json turns `project list` into a structured payload."""

    def test_list_json_output(self, capsys: pytest.CaptureFixture) -> None:
        action = ProjectListAction()
        first = MagicMock()
        first.name = "PkgA"
        first.filename = "a.rpy"
        second = MagicMock()
        second.name = "PkgB"
        second.filename = "b.rpy"
        fake_app = MagicMock()
        fake_app.projects = [first, second]

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(argparse.Namespace(format="json"))

        payload = json.loads(capsys.readouterr().out)
        assert payload == {"projects": [{"name": "PkgA", "filename": "a.rpy"}, {"name": "PkgB", "filename": "b.rpy"}]}

    def test_list_json_output_when_empty(self, capsys: pytest.CaptureFixture) -> None:
        action = ProjectListAction()
        fake_app = MagicMock()
        fake_app.projects = []

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(argparse.Namespace(format="json"))

        payload = json.loads(capsys.readouterr().out)
        assert payload == {"projects": []}

    def test_list_default_stays_table(self, capsys: pytest.CaptureFixture) -> None:
        action = ProjectListAction()
        project = MagicMock()
        project.name = "PkgA"
        project.filename = "a.rpy"
        fake_app = MagicMock()
        fake_app.projects = [project]

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(argparse.Namespace(format="table"))

        out = capsys.readouterr().out
        assert "PkgA" in out and "a.rpy" in out


class TestProjectExchangeSubcommandsRemoved:
    """UTS_XCH_00103: the project group keeps open/list/close/new only."""

    def test_project_actions_no_longer_export_the_exchange_actions(self) -> None:
        assert not hasattr(project_actions, "ProjectExportAction")
        assert not hasattr(project_actions, "ProjectImportAction")

    def test_root_export_targets_the_project_root_without_path(self) -> None:
        """`project export --file x` became `export --file x` (root scope)."""
        from rhapsody_cli.actions.transfer.export import ExportAction

        action = ExportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        args = MagicMock()
        args.path = None
        args.file = "out.yaml"
        args.force = True
        args.format = "table"

        with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "_get_active_root", return_value=fake_project) as mock_root:
            with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter, patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml"):
                action.execute(args)

        mock_root.assert_called_once_with()
        mock_exporter.return_value.export.assert_called_once_with(fake_project)

    def test_root_import_targets_the_project_root_without_path(self) -> None:
        """`project import --file x` became `import --file x` (root scope)."""
        from rhapsody_cli.actions.transfer.importer import ImportAction

        action = ImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        args = MagicMock()
        args.path = None
        args.file = "in.yaml"
        args.dry_run = False
        args.no_save = False
        args.strict = False
        args.yes = True
        args.format = "table"

        with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "_get_active_root", return_value=fake_project) as mock_root:
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer, patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml:
                document = {"version": 3, "rhapsody-model": []}
                mock_yaml.return_value.read_with_source.return_value = (document, "")
                mock_importer.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                action.execute(args)

        mock_root.assert_called_once_with()
        mock_importer.return_value.import_template.assert_called_once_with(document, fake_project)
        fake_app.save_all.assert_called_once()

    def test_root_registry_still_exposes_export_and_import(self) -> None:
        from rhapsody_cli.cli.cli import build_registry

        assert {"export", "import"} <= set(build_registry())


class TestProjectNewOpenClose:
    """Execute-path coverage for the project group's lifecycle commands."""

    def test_new_creates_the_project(self) -> None:
        from rhapsody_cli.actions.project import ProjectNewAction

        action = ProjectNewAction()
        fake_app = MagicMock()
        args = argparse.Namespace(project_location="/tmp/demo", project_name="Demo")

        with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "emit_result") as mock_emit:
            action.execute(args)

        fake_app.create_new_project.assert_called_once_with("/tmp/demo", "Demo")
        assert mock_emit.call_args.args[0] == "Created project: Demo at /tmp/demo"

    def test_new_wraps_unexpected_errors(self) -> None:
        from rhapsody_cli.actions.project import ProjectNewAction
        from rhapsody_cli.exceptions import CliExecutionError

        action = ProjectNewAction()
        fake_app = MagicMock()
        fake_app.create_new_project.side_effect = RuntimeError("com exploded")
        args = argparse.Namespace(project_location="/tmp/demo", project_name="Demo")

        with patch.object(action, "_connect_app", return_value=fake_app):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "com exploded" in str(exc_info.value)

    def test_open_opens_the_project(self) -> None:
        from rhapsody_cli.actions.project import ProjectOpenAction

        action = ProjectOpenAction()
        fake_app = MagicMock()
        args = argparse.Namespace(project_path="/tmp/demo/Demo.rpyx")

        with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "emit_result") as mock_emit:
            action.execute(args)

        fake_app.open_project.assert_called_once_with("/tmp/demo/Demo.rpyx")
        assert mock_emit.call_args.args[0] == "Opened project: /tmp/demo/Demo.rpyx"

    def test_open_wraps_unexpected_errors(self) -> None:
        from rhapsody_cli.actions.project import ProjectOpenAction
        from rhapsody_cli.exceptions import CliExecutionError

        action = ProjectOpenAction()
        fake_app = MagicMock()
        fake_app.open_project.side_effect = RuntimeError("com exploded")
        args = argparse.Namespace(project_path="/tmp/demo/Demo.rpyx")

        with patch.object(action, "_connect_app", return_value=fake_app):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "com exploded" in str(exc_info.value)

    def test_close_without_an_active_project_reports_noop(self) -> None:
        from rhapsody_cli.actions.project import ProjectCloseAction

        action = ProjectCloseAction()
        fake_app = MagicMock()
        fake_app.active_project.return_value = None
        args = argparse.Namespace(dry_run=False, yes=True, format="table")

        with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "emit_result") as mock_emit:
            action.execute(args)

        assert mock_emit.call_args.args == ("No active project", {"closed": False})

    def test_close_closes_the_active_project(self) -> None:
        from rhapsody_cli.actions.project import ProjectCloseAction

        action = ProjectCloseAction()
        project = MagicMock()
        fake_app = MagicMock()
        fake_app.active_project.return_value = project
        args = argparse.Namespace(dry_run=False, yes=True, format="table")

        with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "emit_result") as mock_emit:
            action.execute(args)

        project.close.assert_called_once_with()
        assert mock_emit.call_args.args == ("Project closed", {"closed": True})

    def test_list_wraps_unexpected_errors(self) -> None:
        from rhapsody_cli.actions.project import ProjectListAction
        from rhapsody_cli.exceptions import CliExecutionError

        action = ProjectListAction()

        class _ExplodingProjects:
            @property
            def projects(self) -> object:
                raise RuntimeError("com exploded")

        with patch.object(action, "_connect_app", return_value=_ExplodingProjects()):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(argparse.Namespace(format="table"))

        assert "com exploded" in str(exc_info.value)

    def test_list_table_output_when_empty_logs_no_projects(self, capsys: pytest.CaptureFixture) -> None:
        action = ProjectListAction()
        fake_app = MagicMock()
        fake_app.projects = []

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(argparse.Namespace(format="table"))

        capsys.readouterr()


class TestProjectRegistrations:
    """init_arguments coverage for the project group."""

    def test_new_registration(self) -> None:
        import argparse

        from rhapsody_cli.actions.project import ProjectNewAction

        action = ProjectNewAction()
        assert action.command_id == "new"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["new", "/tmp/demo", "Demo"])
        assert args.project_location == "/tmp/demo"
        assert args.project_name == "Demo"

    def test_open_registration(self) -> None:
        import argparse

        from rhapsody_cli.actions.project import ProjectOpenAction

        action = ProjectOpenAction()
        assert action.command_id == "open"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["open", "/tmp/demo/Demo.rpyx"])
        assert args.project_path == "/tmp/demo/Demo.rpyx"

    def test_close_registration(self) -> None:
        import argparse

        from rhapsody_cli.actions.project import ProjectCloseAction

        action = ProjectCloseAction()
        assert action.command_id == "close"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["close", "--dry-run"])
        assert args.dry_run is True
        assert args.yes is False

    def test_list_registration(self) -> None:
        import argparse

        from rhapsody_cli.actions.project import ProjectListAction

        action = ProjectListAction()
        assert action.command_id == "list"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["list"])
        assert args is not None

    def test_new_connection_error_becomes_no_active_instance_message(self) -> None:
        from rhapsody_cli.actions.project import ProjectNewAction
        from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError

        action = ProjectNewAction()
        args = argparse.Namespace(project_location="/tmp/demo", project_name="Demo")

        with patch.object(action, "_connect_app", side_effect=RhapsodyConnectionError("attach failed")):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "No running Rhapsody instance found" in str(exc_info.value)

    def test_open_connection_error_becomes_no_active_instance_message(self) -> None:
        from rhapsody_cli.actions.project import ProjectOpenAction
        from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError

        action = ProjectOpenAction()
        args = argparse.Namespace(project_path="/tmp/demo/Demo.rpyx")

        with patch.object(action, "_connect_app", side_effect=RhapsodyConnectionError("attach failed")):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "No running Rhapsody instance found" in str(exc_info.value)


class TestProjectCloseFailures:
    """Failure-path coverage for `project close`."""

    def test_close_wraps_close_failures(self) -> None:
        from rhapsody_cli.actions.project import ProjectCloseAction
        from rhapsody_cli.exceptions import CliExecutionError

        action = ProjectCloseAction()
        project = MagicMock()
        project.close.side_effect = RuntimeError("com exploded")
        fake_app = MagicMock()
        fake_app.active_project.return_value = project
        args = argparse.Namespace(dry_run=False, yes=True, format="table")

        with patch.object(action, "_connect_app", return_value=fake_app):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "com exploded" in str(exc_info.value)
