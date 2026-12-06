"""Tests for project actions.

UTS_XCH_00086: project export action writes YAML file
UTS_XCH_00087: project import action reads YAML and imports into project
"""

import argparse
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.project import ProjectExportAction, ProjectImportAction, ProjectListAction
from rhapsody_cli.exceptions import CliExecutionError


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
            action.execute(argparse.Namespace())

        out = capsys.readouterr().out
        assert "PkgA" in out and "a.rpy" in out


class TestProjectExportAction:
    """UTS_XCH_00086: project export action writes YAML file."""

    @patch("rhapsody_cli.actions.project.export.RhapsodyYaml")
    @patch("rhapsody_cli.actions.project.export.RhapsodyExporter")
    def test_export_writes_yaml_file(self, mock_exporter_cls: MagicMock, mock_yaml_cls: MagicMock) -> None:
        action = ProjectExportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_exporter = MagicMock()
        mock_exporter_cls.return_value = mock_exporter
        mock_exporter.export.return_value = {"version": 1, "project": "P", "rhapsody-model": []}

        args = MagicMock()
        args.file = "output.yaml"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)

        mock_exporter_cls.assert_called_once_with(app=fake_app)
        mock_exporter.export.assert_called_once_with(fake_project)
        mock_yaml_cls.assert_called_once()
        mock_yaml_cls.return_value.write.assert_called_once_with("output.yaml", {"version": 1, "project": "P", "rhapsody-model": []})

    @patch("rhapsody_cli.actions.project.export.RhapsodyYaml")
    @patch("rhapsody_cli.actions.project.export.RhapsodyExporter")
    def test_export_raises_on_connection_failure(self, mock_exporter_cls: MagicMock, mock_yaml_cls: MagicMock) -> None:
        action = ProjectExportAction()

        args = MagicMock()
        args.file = "output.yaml"
        args.verbose = False

        with patch.object(action, "_connect_app", side_effect=Exception("connection failed")):
            with pytest.raises(CliExecutionError):
                action.execute(args)

    @patch("rhapsody_cli.actions.project.export.RhapsodyYaml")
    @patch("rhapsody_cli.actions.project.export.RhapsodyExporter")
    def test_export_to_stdout_writes_yaml_without_file(self, mock_exporter_cls: MagicMock, mock_yaml_cls: MagicMock) -> None:
        action = ProjectExportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_exporter = MagicMock()
        mock_exporter_cls.return_value = mock_exporter
        mock_exporter.export.return_value = {"version": 2, "project": "P", "rhapsody-model": []}
        mock_yaml_cls.return_value.dumps.return_value = "version: 2\n"

        args = MagicMock()
        args.file = "-"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app), patch("sys.stdout") as mock_stdout:
            action.execute(args)

        mock_stdout.write.assert_called_once_with("version: 2\n")
        mock_yaml_cls.return_value.write.assert_not_called()

    def test_export_refuses_to_overwrite_existing_file(self, tmp_path: Path) -> None:
        action = ProjectExportAction()
        existing = tmp_path / "out.yaml"
        existing.write_text("old", encoding="utf-8")

        args = MagicMock()
        args.file = str(existing)
        args.verbose = False
        args.force = False

        with pytest.raises(CliExecutionError, match="already exists") as exc_info:
            action.execute(args)

        assert exc_info.value.exit_code == 2

    def test_export_overwrites_existing_file_with_force(self, tmp_path: Path) -> None:
        action = ProjectExportAction()
        existing = tmp_path / "out.yaml"
        existing.write_text("old", encoding="utf-8")

        fake_app = MagicMock(name="FakeApplication")
        fake_app.active_project.return_value = MagicMock(name="FakeProject")
        args = MagicMock()
        args.file = str(existing)
        args.verbose = False
        args.force = True

        with patch("rhapsody_cli.actions.project.export.RhapsodyExporter") as mock_exporter_cls, patch("rhapsody_cli.actions.project.export.RhapsodyYaml") as mock_yaml_cls, patch.object(
            action, "_connect_app", return_value=fake_app
        ):
            mock_exporter_cls.return_value.export.return_value = {"version": 2, "project": "P", "rhapsody-model": []}
            action.execute(args)

        mock_yaml_cls.return_value.write.assert_called_once()


class TestProjectImportAction:
    """UTS_XCH_00087: project import action reads YAML and imports into project."""

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_reads_yaml_and_calls_import_template(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_yaml = MagicMock()
        mock_yaml_cls.return_value = mock_yaml
        mock_yaml.read.return_value = {"version": 1, "project": "P", "rhapsody-model": []}

        mock_importer = MagicMock()
        mock_importer_cls.return_value = mock_importer

        args = MagicMock()
        args.file = "input.yaml"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)

        mock_yaml.read.assert_called_once_with("input.yaml")
        mock_importer_cls.assert_called_once_with(app=fake_app)
        mock_importer.import_template.assert_called_once_with({"version": 1, "project": "P", "rhapsody-model": []}, fake_project)
        fake_app.save_all.assert_called_once()

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_raises_on_yaml_read_failure(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_app.active_project.return_value = MagicMock()

        mock_yaml = MagicMock()
        mock_yaml_cls.return_value = mock_yaml
        mock_yaml.read.side_effect = CliExecutionError("file not found")

        args = MagicMock()
        args.file = "missing.yaml"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            with pytest.raises(CliExecutionError, match="file not found"):
                action.execute(args)

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_reads_yaml_from_stdin(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_yaml = MagicMock()
        mock_yaml_cls.return_value = mock_yaml
        mock_yaml.loads.return_value = {"version": 2, "project": "P", "rhapsody-model": []}
        mock_importer_cls.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}

        args = MagicMock()
        args.file = "-"
        args.dry_run = False
        args.no_save = False
        args.strict = False
        args.yes = True
        args.format = "table"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app), patch("sys.stdin") as mock_stdin:
            mock_stdin.read.return_value = "version: 2\n"
            action.execute(args)

        mock_stdin.read.assert_called_once()
        mock_yaml.loads.assert_called_once_with("version: 2\n")
        mock_yaml.read.assert_not_called()

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_dry_run_skips_model_changes(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_app.active_project.return_value = MagicMock(name="FakeProject")

        mock_yaml_cls.return_value.read.return_value = {
            "version": 2,
            "project": "P",
            "rhapsody-model": [{"type": "Class", "name": "A"}, {"type": "Class", "name": "B"}, {"type": "Package", "name": "Pkg"}],
        }

        args = MagicMock()
        args.file = "input.yaml"
        args.dry_run = True
        args.no_save = False
        args.strict = False
        args.yes = True
        args.format = "table"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)

        mock_importer_cls.assert_not_called()
        fake_app.save_all.assert_not_called()
        fake_app.start_undo_transaction.assert_not_called()

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_no_save_skips_save_all(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_yaml_cls.return_value.read.return_value = {"version": 2, "project": "P", "rhapsody-model": []}
        mock_importer_cls.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}

        args = MagicMock()
        args.file = "input.yaml"
        args.dry_run = False
        args.no_save = True
        args.strict = False
        args.yes = True
        args.format = "table"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)

        fake_app.save_all.assert_not_called()

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_wraps_changes_in_undo_transaction(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_yaml_cls.return_value.read.return_value = {"version": 2, "project": "P", "rhapsody-model": []}
        mock_importer_cls.return_value.import_template.return_value = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}

        args = MagicMock()
        args.file = "input.yaml"
        args.dry_run = False
        args.no_save = False
        args.strict = False
        args.yes = True
        args.format = "table"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            action.execute(args)

        fake_app.start_undo_transaction.assert_called_once()
        fake_app.end_undo_transaction.assert_called_once()

    @patch("rhapsody_cli.actions.project.importer.RhapsodyImporter")
    @patch("rhapsody_cli.actions.project.importer.RhapsodyYaml")
    def test_import_strict_raises_on_unresolved_references(self, mock_yaml_cls: MagicMock, mock_importer_cls: MagicMock) -> None:
        action = ProjectImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_project = MagicMock(name="FakeProject")
        fake_app.active_project.return_value = fake_project

        mock_yaml_cls.return_value.read.return_value = {"version": 2, "project": "P", "rhapsody-model": []}
        mock_importer_cls.return_value.import_template.return_value = {
            "created": 0,
            "found": 0,
            "skipped": 0,
            "warnings": [],
            "unresolved": [{"path": "Pkg/Missing", "field": "classifier"}],
        }

        args = MagicMock()
        args.file = "input.yaml"
        args.dry_run = False
        args.no_save = False
        args.strict = True
        args.yes = True
        args.format = "table"
        args.verbose = False

        with patch.object(action, "_connect_app", return_value=fake_app):
            with pytest.raises(CliExecutionError, match="unresolved"):
                action.execute(args)
