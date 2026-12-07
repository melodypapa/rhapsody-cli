"""Tests for session actions (connect, disconnect, status, version)."""

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.session import ConnectAction, DisconnectAction, StatusAction, VersionAction
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.session import SessionManager


@pytest.mark.no_session
class TestConnectAction:
    """Tests for ConnectAction."""

    def test_connect_new_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect creates new session when none exists."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        mock_app.connected_via_attach = True

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False)

            action.execute(args)

        # Verify session file was created
        session_file = session_dir / "session.json"
        assert session_file.exists()

        session_data = json.loads(session_file.read_text())
        assert session_data["connected"] is True
        assert session_data["timeout_minutes"] == 0  # Default: no expiry
        assert session_data["instance_type"] == "attached"

    def test_connect_records_launched_instance(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect records 'launched' only when it actually launched Rhapsody."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.connected_via_attach = False

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            ConnectAction().execute(argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False))

        session_data = json.loads((session_dir / "session.json").read_text())
        assert session_data["instance_type"] == "launched"

    def test_connect_already_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect informs user if already connected."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = ConnectAction()
        args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False)

        # Should not raise, just inform user
        action.execute(args)

    def test_connect_json_output_on_new_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """--format json makes connect emit a structured result on stdout."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.connected_via_attach = True
        mock_app.get_application_connection_string.return_value = "RAP-JSON"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, timeout=None, attach_only=False, no_gui=False, format="json")
            action.execute(args)

        payload = json.loads(capsys.readouterr().out)
        assert payload["connected"] is True
        assert payload["already_connected"] is False
        assert payload["instance_type"] == "attached"
        assert payload["timeout_minutes"] == 0
        assert payload["connection_string"] == "RAP-JSON"

    def test_connect_json_output_when_already_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        (session_dir / "session.json").write_text(
            json.dumps(
                {
                    "connected": True,
                    "instance_type": "attached",
                    "connected_at": datetime.now().isoformat(),
                    "last_activity": datetime.now().isoformat(),
                    "timeout_minutes": 7,
                    "connection_string": "RAP-EXISTING",
                }
            )
        )
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = ConnectAction()
        args = argparse.Namespace(connect_as=None, timeout=None, attach_only=False, no_gui=False, format="json")
        action.execute(args)

        payload = json.loads(capsys.readouterr().out)
        assert payload["connected"] is True
        assert payload["already_connected"] is True
        assert payload["instance_type"] == "attached"
        assert payload["timeout_minutes"] == 7
        assert payload["connection_string"] == "RAP-EXISTING"

    def test_connect_csv_output(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.connected_via_attach = False

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            ConnectAction().execute(argparse.Namespace(connect_as=None, timeout=None, attach_only=False, no_gui=False, format="csv"))

        out = capsys.readouterr().out
        assert "Field,Value" in out
        assert "connected,True" in out
        assert "instance_type,launched" in out

    def test_connect_default_keeps_log_only(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Without --format, connect keeps its legacy logger.info behavior."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.connected_via_attach = True

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            with patch("rhapsody_cli.actions.session.connect.logger.info") as mock_info:
                ConnectAction().execute(argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False))

        assert capsys.readouterr().out == ""
        mock_info.assert_called_once()

    def test_connect_with_custom_timeout(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect uses custom timeout when provided."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=10, attach_only=False, no_gui=False)

            action.execute(args)

        session_file = session_dir / "session.json"
        session_data = json.loads(session_file.read_text())
        assert session_data["timeout_minutes"] == 10

    def test_connect_attach_only_success(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect with --attach-only attaches to existing instance."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mock_connect:
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=True, no_gui=False)

            action.execute(args)

            # Verify connect was called with attach_only=True
            mock_connect.assert_called_once_with(attach_only=True, show_gui=True, launch_only=False)

    def test_connect_attach_only_no_instance(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect with --attach-only fails when no instance running."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        with patch(
            "rhapsody_cli.actions.session.connect.RhapsodyApplication.connect",
            side_effect=RhapsodyConnectionError("No running instance"),
        ):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=True, no_gui=False)

            with pytest.raises(CliExecutionError, match="Failed to connect"):
                action.execute(args)

    def test_connect_with_no_gui(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect with --no-gui passes show_gui=False."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mock_connect:
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=True)

            action.execute(args)

            # Verify connect was called with show_gui=False
            mock_connect.assert_called_once_with(attach_only=False, show_gui=False, launch_only=False)

    def test_connect_timeout_from_config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect uses timeout from config file when not specified on CLI."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        config_file = session_dir / "config.json"
        config_file.write_text(json.dumps({"timeout_minutes": 15}))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False)

            action.execute(args)

        session_file = session_dir / "session.json"
        session_data = json.loads(session_file.read_text())
        assert session_data["timeout_minutes"] == 15

    def test_connect_timeout_from_env(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect uses timeout from environment variable."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        monkeypatch.setenv("RHAPSODY_CLI_TIMEOUT", "20")

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False)

            action.execute(args)

        session_file = session_dir / "session.json"
        session_data = json.loads(session_file.read_text())
        assert session_data["timeout_minutes"] == 20

    def test_connect_invalid_negative_timeout(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect handles negative timeout by using default."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=-5, attach_only=False, no_gui=False)

            action.execute(args)

        session_file = session_dir / "session.json"
        session_data = json.loads(session_file.read_text())
        assert session_data["timeout_minutes"] == 0  # Default: no expiry

    def test_connect_zero_timeout(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Connect allows zero timeout (no timeout)."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            args = argparse.Namespace(connect_as=None, format="table", timeout=0, attach_only=False, no_gui=False)

            action.execute(args)

        session_file = session_dir / "session.json"
        session_data = json.loads(session_file.read_text())
        assert session_data["timeout_minutes"] == 0


@pytest.mark.no_session
class TestDisconnectAction:
    """Tests for DisconnectAction."""

    def test_disconnect_json_output(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """--format json makes disconnect emit a structured payload."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        (session_dir / "session.json").write_text(
            json.dumps(
                {
                    "connected": True,
                    "instance_type": "attached",
                    "connected_at": datetime.now().isoformat(),
                    "last_activity": datetime.now().isoformat(),
                    "timeout_minutes": 5,
                }
            )
        )
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        DisconnectAction().execute(argparse.Namespace(format="json"))

        payload = json.loads(capsys.readouterr().out)
        assert payload["connected"] is False
        assert payload["was_connected"] is True
        assert payload["instance_type"] == "attached"
        assert payload["closed_rhapsody"] is False

    def test_disconnect_json_output_when_not_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        DisconnectAction().execute(argparse.Namespace(format="json"))

        payload = json.loads(capsys.readouterr().out)
        assert payload["connected"] is False
        assert payload["was_connected"] is False
        assert payload["instance_type"] is None
        assert payload["closed_rhapsody"] is False

    def test_disconnect_launched_instance(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Disconnect calls quit() for launched instances."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "launched",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()

        with patch("rhapsody_cli.actions.session.disconnect.RhapsodyApplication.connect", return_value=mock_app):
            action = DisconnectAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        # Verify quit was called
        mock_app.quit.assert_called_once()

        # Verify session file was cleared
        assert not session_file.exists()

    def test_disconnect_attached_instance(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Disconnect clears session for attached instances without quitting."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()

        with patch("rhapsody_cli.actions.session.disconnect.RhapsodyApplication.connect", return_value=mock_app):
            action = DisconnectAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        # Verify quit was NOT called
        mock_app.quit.assert_not_called()

        # Verify session file was cleared
        assert not session_file.exists()

    def test_disconnect_not_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Disconnect informs user when not connected."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = DisconnectAction()
        args = argparse.Namespace(
            format="table",
        )

        # Should not raise, just inform user
        action.execute(args)

    def test_disconnect_launched_but_already_closed(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Disconnect handles the case where launched instance was already closed."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "launched",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        with patch(
            "rhapsody_cli.actions.session.disconnect.RhapsodyApplication.connect",
            side_effect=RhapsodyConnectionError("No instance"),
        ):
            action = DisconnectAction()
            args = argparse.Namespace(
                format="table",
            )

            # Should not raise, just log warning and clear session
            action.execute(args)

        # Verify session file was cleared
        assert not session_file.exists()


@pytest.mark.no_session
class TestStatusAction:
    """Tests for StatusAction."""

    def test_status_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Status shows connection info when connected."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 10,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.status.RhapsodyApplication.connect", return_value=mock_app):
            action = StatusAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        captured = capsys.readouterr()
        assert "Connected to Rhapsody" in captured.out
        assert "instance type: attached" in captured.out
        assert "Rhapsody version: 9.0.0" in captured.out

    def test_status_not_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Status shows 'Not connected' when no session."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = StatusAction()
        args = argparse.Namespace(
            format="table",
        )

        action.execute(args)

        captured = capsys.readouterr()
        assert "Not connected" in captured.out

    def test_status_timed_out(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Status shows timed out message when session expired."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        old_time = datetime.now() - timedelta(minutes=10)
        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": old_time.isoformat(),
            "last_activity": old_time.isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = StatusAction()
        args = argparse.Namespace(
            format="table",
        )

        action.execute(args)

        captured = capsys.readouterr()
        assert "Session timed out" in captured.out

    def test_status_zero_timeout(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Status shows 'No timeout' when timeout is 0."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 0,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.status.RhapsodyApplication.connect", return_value=mock_app):
            action = StatusAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        captured = capsys.readouterr()
        assert "Timeout: No timeout" in captured.out

    def test_status_rhapsody_not_running(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Status handles Rhapsody not running gracefully."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 10,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        with patch(
            "rhapsody_cli.actions.session.status.RhapsodyApplication.connect",
            side_effect=RhapsodyConnectionError("No instance"),
        ):
            action = StatusAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        captured = capsys.readouterr()
        assert "Warning: Rhapsody not running" in captured.out


@pytest.mark.no_session
class TestVersionAction:
    """Tests for VersionAction."""

    def test_version_json_output(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """--format json makes version emit a structured payload."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = VersionAction()
        action.execute(argparse.Namespace(format="json"))

        payload = json.loads(capsys.readouterr().out)
        assert payload["cli_version"]
        assert payload["rhapsody_version"] is None

    def test_version_json_output_when_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        (session_dir / "session.json").write_text(
            json.dumps(
                {
                    "connected": True,
                    "instance_type": "attached",
                    "connected_at": datetime.now().isoformat(),
                    "last_activity": datetime.now().isoformat(),
                    "timeout_minutes": 5,
                }
            )
        )
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        with patch("rhapsody_cli.actions.session.version.RhapsodyApplication.connect", return_value=mock_app):
            VersionAction().execute(argparse.Namespace(format="json"))

        payload = json.loads(capsys.readouterr().out)
        assert payload["rhapsody_version"] == "9.0.0"

    def test_version_shows_cli_version(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Version shows CLI version (no session → CLI version only)."""
        # Isolate SESSION_DIR: integration/system tests leave a real session file in
        # the home directory during a full-suite run, which would otherwise make this
        # test take the connected branch and hit live COM (unmocked version()).
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = VersionAction()
        args = argparse.Namespace(
            format="table",
        )

        action.execute(args)

        captured = capsys.readouterr()
        assert "rhapsody-cli version:" in captured.out

    def test_version_shows_rhapsody_version_when_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Version shows Rhapsody version when connected."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.version.RhapsodyApplication.connect", return_value=mock_app):
            action = VersionAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        captured = capsys.readouterr()
        assert "rhapsody-cli version:" in captured.out
        assert "Rhapsody version: 9.0.0" in captured.out

    def test_version_no_rhapsody_when_not_connected(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Version shows only CLI version when not connected."""
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        action = VersionAction()
        args = argparse.Namespace(
            format="table",
        )

        action.execute(args)

        captured = capsys.readouterr()
        assert "rhapsody-cli version:" in captured.out
        assert "Rhapsody version" not in captured.out

    def test_version_handles_rhapsody_not_running(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        """Version handles Rhapsody not running gracefully when connected."""
        session_dir = tmp_path / ".rhapsody-cli"
        session_dir.mkdir(parents=True)
        session_file = session_dir / "session.json"

        session_data = {
            "connected": True,
            "instance_type": "attached",
            "connected_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "timeout_minutes": 5,
        }
        session_file.write_text(json.dumps(session_data))

        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        with patch(
            "rhapsody_cli.actions.session.version.RhapsodyApplication.connect",
            side_effect=RhapsodyConnectionError("No instance"),
        ):
            action = VersionAction()
            args = argparse.Namespace(
                format="table",
            )

            action.execute(args)

        captured = capsys.readouterr()
        assert "rhapsody-cli version:" in captured.out
        # Should not crash, just not show Rhapsody version
        assert "Rhapsody version" not in captured.out


class TestConnectConfigDefaults:
    """Task 5: connect reads attach_only/hidden_ui/timeout defaults from config.json; flags win."""

    def _write_config(self, session_dir: Path, data: "dict[str, object]") -> None:
        session_dir.mkdir(parents=True, exist_ok=True)
        (session_dir / "config.json").write_text(json.dumps(data))

    @pytest.mark.no_session
    def test_timeout_from_config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        self._write_config(session_dir, {"timeout_minutes": 42})
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            action.execute(argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False))

        session_data = json.loads((session_dir / "session.json").read_text())
        assert session_data["timeout_minutes"] == 42

    @pytest.mark.no_session
    def test_timeout_flag_beats_config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        self._write_config(session_dir, {"timeout_minutes": 42})
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            action = ConnectAction()
            action.execute(argparse.Namespace(connect_as=None, format="table", timeout=7, attach_only=False, no_gui=False))

        session_data = json.loads((session_dir / "session.json").read_text())
        assert session_data["timeout_minutes"] == 7

    @pytest.mark.no_session
    def test_attach_only_from_config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        self._write_config(session_dir, {"attach_only": True})
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mock_connect:
            action = ConnectAction()
            action.execute(argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False))

        assert mock_connect.call_args.kwargs["attach_only"] is True

    @pytest.mark.no_session
    def test_attach_only_flag_beats_config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        self._write_config(session_dir, {"attach_only": False})
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mock_connect:
            action = ConnectAction()
            action.execute(argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=True, no_gui=False))

        assert mock_connect.call_args.kwargs["attach_only"] is True

    @pytest.mark.no_session
    def test_hidden_ui_from_config(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        self._write_config(session_dir, {"hidden_ui": True})
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)

        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mock_connect:
            action = ConnectAction()
            action.execute(argparse.Namespace(connect_as=None, format="table", timeout=None, attach_only=False, no_gui=False))

        assert mock_connect.call_args.kwargs["show_gui"] is False


class TestConnectAs:
    """Task 9: --as attach|launch makes the connection intent explicit."""

    def _args(
        self,
        connect_as: Optional[str] = None,
        attach_only: bool = False,
        no_gui: bool = False,
        timeout: Optional[int] = None,
    ) -> Any:
        import argparse as _argparse

        return _argparse.Namespace(format="table", connect_as=connect_as, attach_only=attach_only, no_gui=no_gui, timeout=timeout)

    @pytest.mark.no_session
    def test_as_attach_never_launches(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        mock_app.get_application_connection_string.return_value = "RAP-001"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mc:
            ConnectAction().execute(self._args(connect_as="attach"))

        assert mc.call_args.kwargs["attach_only"] is True
        assert mc.call_args.kwargs.get("launch_only") is False

    @pytest.mark.no_session
    def test_as_launch_never_attaches(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        mock_app.get_application_connection_string.return_value = "RAP-002"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mc:
            ConnectAction().execute(self._args(connect_as="launch"))

        assert mc.call_args.kwargs["attach_only"] is False
        assert mc.call_args.kwargs.get("launch_only") is True

    @pytest.mark.no_session
    def test_omit_as_keeps_current_behavior(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mc:
            ConnectAction().execute(self._args())

        assert mc.call_args.kwargs["attach_only"] is False
        assert mc.call_args.kwargs.get("launch_only", False) is False

    @pytest.mark.no_session
    def test_attach_only_flag_still_works(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mc:
            ConnectAction().execute(self._args(attach_only=True))

        assert mc.call_args.kwargs["attach_only"] is True

    @pytest.mark.no_session
    def test_as_composes_with_no_gui(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app) as mc:
            ConnectAction().execute(self._args(connect_as="launch", no_gui=True))

        assert mc.call_args.kwargs["show_gui"] is False

    @pytest.mark.no_session
    def test_connection_string_recorded_in_session(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        session_dir = tmp_path / ".rhapsody-cli"
        monkeypatch.setattr(SessionManager, "SESSION_DIR", session_dir)
        mock_app = MagicMock()
        mock_app.version.return_value = "9.0.0"
        mock_app.get_application_connection_string.return_value = "RAP-XYZ"

        with patch("rhapsody_cli.actions.session.connect.RhapsodyApplication.connect", return_value=mock_app):
            ConnectAction().execute(self._args(connect_as="attach"))

        session_data = json.loads((session_dir / "session.json").read_text())
        assert session_data.get("connection_string") == "RAP-XYZ"


class TestFacadeLaunchOnly:
    """connect(launch_only=True) never attempts _attach."""

    def test_launch_only_skips_attach(self) -> None:
        from rhapsody_cli.application import RhapsodyApplication

        with patch.object(RhapsodyApplication, "_attach") as mock_attach:
            with patch.object(RhapsodyApplication, "_launch") as mock_launch:
                mock_launch.return_value = MagicMock()
                RhapsodyApplication.connect(attach_only=False, launch_only=True, show_gui=False)

        mock_attach.assert_not_called()
        mock_launch.assert_called_once_with()

    def test_default_still_attach_first(self) -> None:
        from rhapsody_cli.application import RhapsodyApplication

        with patch.object(RhapsodyApplication, "_attach", side_effect=RhapsodyConnectionError("no instance")):
            with patch.object(RhapsodyApplication, "_launch") as mock_launch:
                mock_launch.return_value = MagicMock()
                RhapsodyApplication.connect(attach_only=False, show_gui=False)

        mock_launch.assert_called_once_with()
