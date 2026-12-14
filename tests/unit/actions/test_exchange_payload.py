"""The export/import commands emit machine-readable result payloads.

export → {file, scope_path, elements, skipped}
import → {file, target_path, created, found, skipped, warnings, unresolved, saved}
import --dry-run → {dry_run, file, target_path, total, elements_by_type}

The exchange layer is mocked here; its stats contract is covered by
tests/unit/exchange/. Table mode renders the same data as summary rows.
"""

import json
from pathlib import Path
from typing import Dict
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.transfer.export import ExportAction
from rhapsody_cli.actions.transfer.importer import ImportAction
from rhapsody_cli.exceptions import CliExecutionError

EMPTY_DOCUMENT: Dict[str, object] = {"version": 3, "rhapsody-model": []}


def _serve_document(mock_yaml_cls: MagicMock, document: Dict[str, object]) -> None:
    """Make the patched RhapsodyYaml return ``document``; the action validates it before importing."""
    mock_yaml_cls.return_value.read_with_source.return_value = (document, "")


def test_export_json_payload(capsys: MagicMock) -> None:
    action = ExportAction()
    args = MagicMock(path="Pkg", file="out.yaml", format="json")
    mock_package = MagicMock()

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "resolve_and_validate_meta_class", return_value=mock_package):
            with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml"):
                    mock_exporter.return_value.exchange_stats = {"elements": 3, "skipped": [{"name": "X", "meta_class": "Y"}]}
                    action.execute(args)

    payload = json.loads(capsys.readouterr().out)
    assert payload == {"file": "out.yaml", "scope_path": "Pkg", "elements": 3, "skipped": [{"name": "X", "meta_class": "Y"}]}


def test_export_json_payload_default_scope(capsys: MagicMock) -> None:
    action = ExportAction()
    args = MagicMock(path=None, file="out.yaml", format="json")

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "_get_active_root", return_value=MagicMock()) as mock_root:
            with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyYaml"):
                    mock_exporter.return_value.exchange_stats = {"elements": 0, "skipped": []}
                    action.execute(args)

    mock_root.assert_called_once_with()

    payload = json.loads(capsys.readouterr().out)
    assert payload["scope_path"] == "(project root)"


def test_import_json_payload(capsys: MagicMock) -> None:
    action = ImportAction()
    args = MagicMock(path="Target", file=["in.yaml"], format="json", mode="apply", dry_run=False, no_save=False, strict=False)
    stats = {"created": 2, "found": 1, "skipped": 0, "warnings": ["Cannot resolve return_type 'Missing'"], "unresolved": [], "filled": 0}

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml:
                    _serve_document(mock_yaml, EMPTY_DOCUMENT)
                    mock_importer.return_value.import_template.return_value = stats
                    action.execute(args)

    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "file": "in.yaml",
        "target_path": "Target",
        "mode": "apply",
        "created": 2,
        "found": 1,
        "skipped": 0,
        "warnings": ["Cannot resolve return_type 'Missing'"],
        "unresolved": [],
        "saved": True,
    }


def test_import_json_payload_reports_skipped_elements(capsys: MagicMock) -> None:
    """An element Rhapsody refused is visible in the payload, not only in the log."""
    action = ImportAction()
    args = MagicMock(path=None, file=["in.yaml"], format="json", dry_run=False, no_save=True, mode="apply", strict=False)
    stats = {"created": 1, "found": 0, "skipped": 2, "warnings": ["Cannot create NotAMetaclass 'Weird' under 'P' (x); skipped with 1 nested element(s)"], "unresolved": [], "filled": 0}

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "_get_active_root", return_value=MagicMock()):
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml:
                    _serve_document(mock_yaml, EMPTY_DOCUMENT)
                    mock_importer.return_value.import_template.return_value = stats
                    action.execute(args)

    payload = json.loads(capsys.readouterr().out)
    assert payload["skipped"] == 2
    assert payload["saved"] is False


def test_dry_run_counts_nested_elements(tmp_path: Path, capsys: MagicMock) -> None:
    """The summary counts every element document, not only the top-level specs."""
    action = ImportAction()
    plan = tmp_path / "plan.yaml"
    plan.write_text(
        "version: 3\n"
        "project: Demo\n"
        "rhapsody-model:\n"
        "  - name: Pkg1\n"
        "    type: Package\n"
        "    children:\n"
        "      - name: Cls1\n"
        "        type: Class\n"
        "        children:\n"
        "          - {name: op, type: Operation}\n"
        "  - {name: Note, type: Comment}\n",
        encoding="utf-8",
    )
    args = MagicMock(path=None, file=[str(plan)], dry_run=True, no_save=False, strict=False, format="json")

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "_get_active_root", return_value=MagicMock()):
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                action.execute(args)

    mock_importer.return_value.import_template.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert payload["dry_run"] is True
    assert payload["elements_by_type"] == {"Package": 1, "Class": 1, "Operation": 1, "Comment": 1}
    assert payload["total"] == 4


def test_dry_run_rejects_a_malformed_document(tmp_path: Path) -> None:
    """--dry-run validates: a spec without ``type`` fails before anything is imported."""
    action = ImportAction()
    plan = tmp_path / "plan.yaml"
    plan.write_text("version: 3\nrhapsody-model:\n  - {name: Cls1}\n", encoding="utf-8")
    args = MagicMock(path=None, file=[str(plan)], dry_run=True, no_save=False, strict=False, format="json")

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "_get_active_root", return_value=MagicMock()):
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                with pytest.raises(CliExecutionError, match="'type' must be a string"):
                    action.execute(args)

    mock_importer.return_value.import_template.assert_not_called()


def test_import_rejects_a_malformed_document_before_importing(tmp_path: Path) -> None:
    """A malformed document never reaches the importer, so the model is left untouched."""
    action = ImportAction()
    plan = tmp_path / "plan.yaml"
    plan.write_text("version: 3\nrhapsody-model:\n  - {name: Cls1, type: Class, children: not-a-list}\n", encoding="utf-8")
    args = MagicMock(path=None, file=[str(plan)], dry_run=False, no_save=False, strict=False, format="json")

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "_get_active_root", return_value=MagicMock()):
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                with pytest.raises(CliExecutionError, match="'children' must be a list"):
                    action.execute(args)

    mock_importer.return_value.import_template.assert_not_called()


def test_import_table_mode_prints_summary(capsys: MagicMock) -> None:
    action = ImportAction()
    args = MagicMock(path=None, file=["in.yaml"], format="table", dry_run=False, no_save=False, mode="apply", strict=False)
    stats = {"created": 2, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
            with patch("rhapsody_cli.actions.transfer.importer.RhapsodyImporter") as mock_importer:
                with patch("rhapsody_cli.actions.transfer.importer.RhapsodyYaml") as mock_yaml:
                    _serve_document(mock_yaml, EMPTY_DOCUMENT)
                    mock_importer.return_value.import_template.return_value = stats
                    action.execute(args)

    out = capsys.readouterr().out
    assert '"connected"' not in out
    assert "created" in out
    assert "2" in out
