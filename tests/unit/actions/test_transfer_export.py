"""Tests for the root ``export`` action's connection behaviour.

Window-flash regression: export used the shared ``_connect_app()`` default,
which launches a full visible Rhapsody instance whenever attach fails — for a
read-only command. Export must connect attach-only and fail fast instead; the
explicit way to launch remains ``rhapsody connect``.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.transfer.export import ExportAction
from rhapsody_cli.exceptions import RhapsodyConnectionError


class TestExportConnectsAttachOnly:
    """Export never launches Rhapsody: a read-only command attaches or fails."""

    def test_connect_app_passes_attach_only(self) -> None:
        action = ExportAction()
        fake_app = MagicMock()

        with patch("rhapsody_cli.actions.transfer.export.RhapsodyApplication.connect", return_value=fake_app) as mock_connect:
            app = action._connect_app()

        mock_connect.assert_called_once_with(attach_only=True)
        assert app is fake_app

    def test_connection_is_cached_across_calls(self) -> None:
        action = ExportAction()
        fake_app = MagicMock()

        with patch("rhapsody_cli.actions.transfer.export.RhapsodyApplication.connect", return_value=fake_app) as mock_connect:
            first = action._connect_app()
            second = action._connect_app()

        mock_connect.assert_called_once()
        assert first is fake_app
        assert second is fake_app

    def test_attach_failure_raises_connection_error_without_launching(self) -> None:
        action = ExportAction()

        with patch(
            "rhapsody_cli.actions.transfer.export.RhapsodyApplication.connect",
            side_effect=RhapsodyConnectionError("No running Rhapsody instance found"),
        ) as mock_connect:
            with pytest.raises(RhapsodyConnectionError):
                action._connect_app()

        mock_connect.assert_called_once()  # exactly one attach attempt; no launch fallback


class TestExportCompletionLine:
    """The export action logs a completion summary."""

    def test_completion_line(self, caplog: pytest.LogCaptureFixture, tmp_path: Path) -> None:
        action = ExportAction()
        args = MagicMock()
        args.path = "Sensors"
        args.force = True  # the log line is the subject; skip the overwrite guard
        args.format = "table"
        args.file = str(tmp_path / "sensors.yaml")
        args.file_format = None
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                    mock_exporter.return_value.export.return_value = {"version": 3, "project": "P", "rhapsody-model": []}
                    mock_exporter.return_value.exchange_stats = {"elements": 7, "skipped": []}
                    with caplog.at_level("INFO", logger="rhapsody_cli.actions.abstract_action"):
                        action.execute(args)
        assert f"Exported 7 elements to {args.file} (0 skipped)" in caplog.text


class TestReadableExportResult:
    """Default table output shows the element/skipped counts."""

    def test_grouped_export_result(self, capsys: pytest.CaptureFixture, tmp_path: Path) -> None:
        action = ExportAction()
        args = MagicMock()
        args.path = "Sensors"
        args.force = True
        args.format = "table"
        args.file = str(tmp_path / "sensors.yaml")
        args.file_format = None
        with patch.object(action, "_connect_app", return_value=MagicMock()):
            with patch.object(action, "resolve_and_validate_meta_class", return_value=MagicMock()):
                with patch("rhapsody_cli.actions.transfer.export.RhapsodyExporter") as mock_exporter:
                    mock_exporter.return_value.export.return_value = {"version": 3, "project": "P", "rhapsody-model": []}
                    mock_exporter.return_value.exchange_stats = {"elements": 7, "skipped": [{"name": "Broken", "meta_class": "Comment", "error": "boom"}]}
                    action.execute(args)
        out = capsys.readouterr().out
        assert "elements" in out and "7" in out
        assert "skipped" in out and "Broken" in out
