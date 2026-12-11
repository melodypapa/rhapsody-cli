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
