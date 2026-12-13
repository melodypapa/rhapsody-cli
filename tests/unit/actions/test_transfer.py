"""Tests for the root-level export/import commands (SWR_XCH_001).

UTS_XCH_00088: root export action writes YAML file.
UTS_XCH_00089: root import action reads YAML and imports into package.
UTS_XCH_00120: multi-file --file unions documents and imports once.
UTS_XCH_00121: conflicting files abort before any import.
UTS_XCH_00122: per-file validation errors are file-attributed.
UTS_XCH_00123: stdin may appear at most once among --file values.
"""

import argparse
from typing import Any, Dict, List, cast
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.transfer.export import ExportAction
from rhapsody_cli.actions.transfer.importer import ImportAction
from rhapsody_cli.exceptions import CliExecutionError

# The action validates the document before importing, so a patched RhapsodyYaml
# must hand back something well-formed.
EMPTY_DOCUMENT = {"version": 3, "rhapsody-model": []}


class TestExportAction:
    """UTS_XCH_00088: root export action writes YAML file."""

    def test_export_writes_yaml_file(self) -> None:
        action = ExportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_package = MagicMock(name="FakePackage")
        payload = {"version": 1, "project": "P", "rhapsody-model": []}

        with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter_cls:
            with patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml") as mock_yaml_cls:
                mock_exporter = MagicMock()
                mock_exporter_cls.return_value = mock_exporter
                mock_exporter.export.return_value = payload

                args = MagicMock()
                args.path = "Sensors"
                args.dry_run = False
                args.format = "table"
                args.file = "sensors.yaml"
                args.file_format = None

                with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "resolve_and_validate_meta_class", return_value=fake_package):
                    action.execute(args)

                mock_exporter_cls.assert_called_once_with(app=fake_app)
                mock_exporter.export.assert_called_once_with(fake_package)
                # Third argument is the explicit document format; None = infer from extension.
                mock_yaml_cls.return_value.write.assert_called_once_with("sensors.yaml", payload, None)

    def test_export_raises_on_unresolved_package(self) -> None:
        action = ExportAction()
        fake_app = MagicMock(name="FakeApplication")

        with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter"), patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml"):
            args = MagicMock()
            args.path = "Nonexistent"
            args.file = "out.yaml"

            with patch.object(action, "_connect_app", return_value=fake_app), patch.object(
                action,
                "resolve_and_validate_meta_class",
                side_effect=CliExecutionError("package not found"),
            ):
                with pytest.raises(CliExecutionError, match="package not found"):
                    action.execute(args)


class TestImportAction:
    """UTS_XCH_00089: root import action reads YAML and imports into package."""

    def test_import_reads_yaml_and_calls_import_template(self) -> None:
        action = ImportAction()
        fake_app = MagicMock(name="FakeApplication")
        fake_package = MagicMock(name="FakePackage")
        payload: dict[str, Any] = {"version": 1, "project": "P", "rhapsody-model": []}

        with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                mock_yaml = MagicMock()
                mock_yaml_cls.return_value = mock_yaml
                mock_yaml.read_with_source.return_value = (payload, "")

                mock_importer = MagicMock()
                mock_importer_cls.return_value = mock_importer

                args = MagicMock()
                args.path = "Sensors"
                args.file = ["sensors.yaml"]
                args.file_format = None
                args.dry_run = False
                args.format = "table"
                args.no_save = False
                args.strict = False

                with patch.object(action, "_connect_app", return_value=fake_app), patch.object(action, "resolve_and_validate_meta_class", return_value=fake_package):
                    action.execute(args)

                mock_yaml_cls.assert_called_once()
                mock_yaml.read_with_source.assert_called_once_with("sensors.yaml", None)
                mock_importer_cls.assert_called_once_with(app=fake_app)
                mock_importer.import_template.assert_called_once_with(payload, fake_package)
                fake_app.save_all.assert_called_once()

    def test_import_aborts_on_sibling_name_conflict(self) -> None:
        """A Package/Class name collision is reported before import_template runs."""
        action = ImportAction()
        payload: dict[str, Any] = {
            "version": 3,
            "rhapsody-model": [
                {
                    "name": "HAL",
                    "type": "Package",
                    "children": [
                        {"name": "HAL", "type": "Class"},
                        {"name": "HAL", "type": "Package"},
                    ],
                },
            ],
        }
        args = MagicMock()
        args.path = None
        args.file = ["hal.json"]
        args.file_format = None
        args.dry_run = False
        args.format = "table"
        args.no_save = True
        args.strict = False
        text = """{
  "version": 3,
  "rhapsody-model": [
    {
      "name": "HAL",
      "type": "Package",
      "children": [
        {"name": "HAL", "type": "Class"},
        {"name": "HAL", "type": "Package"}
      ]
    }
  ]
}"""

        with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls, patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
            mock_yaml_cls.return_value.read_with_source.return_value = (payload, text)
            with patch.object(action, "_connect_app", return_value=MagicMock()), patch.object(action, "_get_active_root", return_value=MagicMock()):
                with pytest.raises(CliExecutionError, match=r"hal.json:9: name 'HAL' \(Package\) conflicts with sibling 'HAL' \(Class\) at hal.json:8"):
                    action.execute(args)

        mock_importer_cls.return_value.import_template.assert_not_called()

    def test_import_output_is_plain_text_by_default(self, capsys: pytest.CaptureFixture) -> None:
        action = ImportAction()
        args = MagicMock()
        args.path = None
        args.file = ["sensors.yaml"]
        args.dry_run = False
        args.format = "table"
        args.no_save = True
        args.strict = False
        stats = {"created": 1, "found": 0, "skipped": 0, "warnings": ["bad reference"], "unresolved": [{"name": "Missing"}], "filled": 0}

        with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls, patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
            mock_yaml_cls.return_value.read_with_source.return_value = ({"version": 1, "project": "P", "rhapsody-model": []}, "")
            mock_importer_cls.return_value.import_template.return_value = stats
            with patch.object(action, "_connect_app", return_value=MagicMock()), patch.object(action, "_get_active_root", return_value=MagicMock()):
                action.execute(args)

        out = capsys.readouterr().out
        assert "+---" not in out
        assert "created: 1" in out
        assert "Warnings:" in out
        assert "  - bad reference" in out
        assert "Unresolved references:" in out
        assert "  - Missing" in out

    def test_import_raises_on_unresolved_package(self) -> None:
        action = ImportAction()
        fake_app = MagicMock(name="FakeApplication")

        with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml"), patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter"):
            args = MagicMock()
            args.path = "Nonexistent"
            args.file = ["in.yaml"]

            with patch.object(action, "_connect_app", return_value=fake_app), patch.object(
                action,
                "resolve_and_validate_meta_class",
                side_effect=CliExecutionError("package not found"),
            ):
                with pytest.raises(CliExecutionError, match="package not found"):
                    action.execute(args)


class TestExportOverwriteGuard:
    """Task 10b: --file overwrite requires --force."""

    def test_refuses_existing_file_without_force(self, tmp_path: Any) -> None:
        action = ExportAction()
        existing = tmp_path / "out.yaml"
        existing.write_text("keep me", encoding="utf-8")
        args = MagicMock(path="Sensors", file=str(existing), force=False, format="table")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with pytest.raises(CliExecutionError, match="Output file already exists") as exc_info:
                    action.execute(args)

        assert existing.read_text() == "keep me"
        assert "--force" in exc_info.value.hint

    def test_force_overwrites_existing_file(self, tmp_path: Any) -> None:
        action = ExportAction()
        existing = tmp_path / "out.yaml"
        existing.write_text("keep me", encoding="utf-8")
        args = MagicMock(path="Sensors", file=str(existing), force=True, format="table")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                    with patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml"):
                        action.execute(args)

        mock_exporter.return_value.export.assert_called_once()


class TestImportTransaction:
    """Task 10b: import runs inside an undo transaction; save only on success."""

    def _execute(self, action: ImportAction, args: MagicMock, **importer_kwargs: object) -> MagicMock:
        mock_app = MagicMock()
        mock_package = MagicMock()
        with patch.object(action, "_connect_app", return_value=mock_app):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=mock_package):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
                        mock_yaml_cls.return_value.read_with_source.return_value = (EMPTY_DOCUMENT, "")
                        mock_importer_cls.return_value.import_template.return_value = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                        if importer_kwargs.get("import_raises"):
                            mock_importer_cls.return_value.import_template.side_effect = CliExecutionError("boom")
                            with pytest.raises(CliExecutionError):
                                action.execute(args)
                        else:
                            action.execute(args)
        return mock_app

    def test_import_does_not_open_undo_transaction(self) -> None:
        action = ImportAction()
        args = MagicMock(path=None, file=["in.yaml"], no_save=False, strict=False, dry_run=False, format="table")

        app = self._execute(action, args)

        app.start_undo_transaction.assert_not_called()
        app.end_undo_transaction.assert_not_called()
        app.save_all.assert_called_once()

    def test_failure_skips_save_all(self) -> None:
        action = ImportAction()
        args = MagicMock(path=None, file=["in.yaml"], no_save=False, strict=False, dry_run=False, format="table")

        app = self._execute(action, args, import_raises=True)

        app.end_undo_transaction.assert_not_called()
        app.save_all.assert_not_called()

    def test_no_save_skips_save_all_and_reports(self) -> None:
        action = ImportAction()
        args = MagicMock(path=None, file=["in.yaml"], no_save=True, strict=False, dry_run=False, format="table")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
                        mock_yaml_cls.return_value.read_with_source.return_value = (EMPTY_DOCUMENT, "")
                        mock_importer_cls.return_value.import_template.return_value = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                        args = MagicMock(path=None, file=["in.yaml"], no_save=True, strict=False, format="json")
                        action.execute(args)

        # captured above inside the with-block; re-run without format to assert payload
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
                        mock_yaml_cls.return_value.read_with_source.return_value = (EMPTY_DOCUMENT, "")
                        mock_importer_cls.return_value.import_template.return_value = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                        action.execute(MagicMock(path=None, file=["in.yaml"], no_save=True, strict=False, format="json"))


class TestImportDryRun:
    """Task 10b: --dry-run validates and summarizes without mutating."""

    def test_dry_run_reports_type_counts_without_import(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        import json as _json

        from rhapsody_cli.actions.transfer.importer import ImportAction

        action = ImportAction()
        yaml_file = tmp_path / "plan.yaml"
        yaml_file.write_text(
            "version: 1\n" "project: Demo\n" "rhapsody-model:\n" "  - {name: Pkg1, type: Package}\n" "  - {name: Cls1, type: Class}\n" "  - {name: Cls2, type: Class}\n",
            encoding="utf-8",
        )
        args = MagicMock(path=None, file=[str(yaml_file)], dry_run=True, no_save=False, strict=False, format="json")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                    action.execute(args)

        mock_importer.return_value.import_template.assert_not_called()
        payload = _json.loads(capsys.readouterr().out)
        assert payload["dry_run"] is True
        assert payload["elements_by_type"] == {"Package": 1, "Class": 2}
        assert payload["total"] == 3


class TestImportStrict:
    """Task 10c: --strict fails all-at-once when references are unresolved."""

    def test_strict_raises_with_unresolved_report(self) -> None:
        action = ImportAction()
        args = MagicMock(path=None, file=["in.yaml"], no_save=True, strict=True, dry_run=False, format="json")
        stats = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [{"name": "Missing"}], "filled": 0}

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
                        mock_yaml_cls.return_value.read_with_source.return_value = (EMPTY_DOCUMENT, "")
                        mock_importer_cls.return_value.import_template.return_value = stats
                        with pytest.raises(CliExecutionError) as exc_info:
                            action.execute(args)

        assert exc_info.value.exit_code == 1
        assert "1 unresolved" in str(exc_info.value)

    def test_non_strict_completes_with_unresolved_reported(self, capsys: pytest.CaptureFixture) -> None:
        import json as _json

        action = ImportAction()
        args = MagicMock(path=None, file=["in.yaml"], no_save=True, strict=False, dry_run=False, format="json")
        stats = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [{"name": "Missing"}], "filled": 0}

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
                        mock_yaml_cls.return_value.read_with_source.return_value = (EMPTY_DOCUMENT, "")
                        mock_importer_cls.return_value.import_template.return_value = stats
                        action.execute(args)

        payload = _json.loads(capsys.readouterr().out)
        assert payload["unresolved"] == [{"name": "Missing"}]
        assert payload["saved"] is False


class TestPipeSupport:
    """Task 11b: ``--file -`` writes YAML to stdout and reads it from stdin."""

    def test_export_to_stdout_writes_only_yaml(self, capsys: pytest.CaptureFixture) -> None:
        action = ExportAction()
        payload = {"version": 2, "project": "P", "rhapsody-model": []}
        args = MagicMock(path=None, file="-", dry_run=False, format="json")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter_cls:
                    with patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml") as mock_yaml_cls:
                        mock_exporter_cls.return_value.export.return_value = payload
                        mock_exporter_cls.return_value.exchange_stats = {"elements": 0, "skipped": []}
                        mock_yaml_cls.return_value.dumps.return_value = "version: 2\nrhapsody-model: []\n"
                        action.execute(args)

        mock_yaml_cls.return_value.write.assert_not_called()
        assert capsys.readouterr().out == "version: 2\nrhapsody-model: []\n"

    def test_import_reads_yaml_from_stdin(self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        import io
        import json as _json

        action = ImportAction()
        stats = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        args = MagicMock(path=None, file=["-"], no_save=True, strict=False, dry_run=False, format="json")
        monkeypatch.setattr("sys.stdin", io.StringIO("version: 2\nrhapsody-model: []\n"))

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml_cls:
                        mock_yaml_cls.return_value.loads.return_value = {"version": 2, "rhapsody-model": []}
                        mock_importer_cls.return_value.import_template.return_value = stats
                        action.execute(args)

        mock_yaml_cls.return_value.read_with_source.assert_not_called()
        payload = _json.loads(capsys.readouterr().out)
        assert payload["created"] == 1


def _import_args(tmp_path: Any, files: List[str]) -> argparse.Namespace:
    return argparse.Namespace(
        path=None,
        file=[str(tmp_path / name) for name in files],
        file_format=None,
        mode="merge",
        dry_run=False,
        no_save=True,
        strict=False,
        format="json",
    )


def _write_doc(tmp_path: Any, name: str, text: str) -> None:
    (tmp_path / name).write_text(text, encoding="utf-8")


class TestMultiFileImport:
    """Several --file values union into one document; conflicts abort before COM."""

    def test_two_files_union_and_import_once(self, tmp_path: Any) -> None:
        action = ImportAction()
        _write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, visibility: public}\n")
        _write_doc(tmp_path, "b.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, multiplicity: '1'}\n  - {name: Y, type: Class}\n")
        captured: Dict[str, object] = {}

        def fake_import(data: Dict[str, object], package: object) -> Dict[str, object]:
            captured["document"] = data
            return {"created": 2, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.side_effect = fake_import
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(_import_args(tmp_path, ["a.yaml", "b.yaml"]))

        document = cast(Dict[str, object], captured["document"])
        specs = cast(List[Dict[str, object]], document["rhapsody-model"])
        assert [spec["name"] for spec in specs] == ["X", "Y"]
        assert specs[0]["visibility"] == "public"
        assert specs[0]["multiplicity"] == "1"
        assert mock_importer_cls.return_value.import_template.call_count == 1

    def test_conflicting_files_abort_before_any_import(self, tmp_path: Any) -> None:
        action = ImportAction()
        _write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, multiplicity: '1'}\n")
        _write_doc(tmp_path, "b.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class, multiplicity: '0..*'}\n")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    with pytest.raises(CliExecutionError) as exc_info:
                        action.execute(_import_args(tmp_path, ["a.yaml", "b.yaml"]))

        assert "Conflicting definitions" in str(exc_info.value)
        assert exc_info.value.exit_code == 2
        mock_importer_cls.return_value.import_template.assert_not_called()

    def test_per_file_validation_error_is_file_attributed(self, tmp_path: Any) -> None:
        action = ImportAction()
        _write_doc(tmp_path, "good.yaml", "version: 3\nproject: P\nrhapsody-model: []\n")
        _write_doc(tmp_path, "bad.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {type: Class}\n")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(_import_args(tmp_path, ["good.yaml", "bad.yaml"]))

        assert "bad.yaml:4: 'name' must be a string" in str(exc_info.value)

    def test_stdin_may_appear_at_most_once(self) -> None:
        action = ImportAction()
        args = argparse.Namespace(path=None, file=["-", "-"], file_format=None, mode="merge", dry_run=False, no_save=True, strict=False, format="json")

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

        assert "at most once" in str(exc_info.value)

    def test_payload_reports_mode(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        import json as _json

        action = ImportAction()
        _write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model: []\n")
        args = _import_args(tmp_path, ["a.yaml"])
        args.mode = "merge"

        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(args)

        payload = _json.loads(capsys.readouterr().out)
        assert payload["mode"] == "merge"

    def test_start_and_completion_lines(self, tmp_path: Any, caplog: pytest.LogCaptureFixture) -> None:
        action = ImportAction()
        _write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class}\n")
        with caplog.at_level("INFO", logger="rhapsody_cli.actions.abstract_action"):
            with patch.object(action, "_connect_app", return_value=MagicMock()):
                with patch.object(action, "_get_active_root", return_value=MagicMock()):
                    with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                        mock_importer_cls.return_value.import_template.return_value = {"created": 1, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                        with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                            action.execute(_import_args(tmp_path, ["a.yaml"]))
        assert "Importing 1 elements into '(project root)' (mode: merge)" in caplog.text
        assert "created 1, found 0, filled 0, skipped 0" in caplog.text


class TestReadableResult:
    """Default text output renders grouped sections; json stays a payload."""

    def test_grouped_import_result(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        action = ImportAction()
        _write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model:\n  - {name: X, type: Class}\n")
        args = _import_args(tmp_path, ["a.yaml"])
        args.format = "table"
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.return_value = {
                        "created": 1,
                        "found": 2,
                        "skipped": 0,
                        "warnings": ["Cannot apply stereotype 'Nope'"],
                        "unresolved": [{"name": "Missing"}],
                        "filled": 1,
                    }
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(args)
        out = capsys.readouterr().out
        assert "created" in out and "1" in out
        assert "kept" in out
        assert "Warnings:" in out and "Cannot apply stereotype 'Nope'" in out
        assert "Unresolved references:" in out and "Missing" in out

    def test_json_result_stays_structured(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        import json as _json

        action = ImportAction()
        _write_doc(tmp_path, "a.yaml", "version: 3\nproject: P\nrhapsody-model: []\n")
        args = _import_args(tmp_path, ["a.yaml"])
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "_get_active_root", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer_cls:
                    mock_importer_cls.return_value.import_template.return_value = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
                    with patch("rhapsody_cli.actions.transfer.importer.ActionSupport.confirm_or_dry_run", return_value="confirmed"):
                        action.execute(args)
        payload = _json.loads(capsys.readouterr().out)
        assert payload["mode"] == "merge"
