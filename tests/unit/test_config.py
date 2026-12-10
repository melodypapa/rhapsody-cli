"""Task 5: connection-default config — load, resolve, init.

Consolidates the pre-existing ``connect._get_timeout`` chain
(CLI flag > ``~/.rhapsody-cli/config.json`` > ``RHAPSODY_CLI_TIMEOUT`` >
default 0) into ``rhapsody_cli.config``. Keys: ``attach_only``,
``timeout_minutes``, ``hidden_ui``, ``default_format`` — no ``prog_id``
(the facade has no plumbing for it).
"""

import argparse
import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest

from rhapsody_cli.config import ConnectionConfig
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.session import SessionManager


@pytest.fixture()
def session_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    directory = tmp_path / ".rhapsody-cli"
    directory.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(SessionManager, "SESSION_DIR", directory)
    return directory


class TestLoadConfig:
    def test_absent_file_returns_empty(self, session_dir: Path) -> None:
        assert ConnectionConfig.load(session_dir) == {}

    def test_known_keys_loaded_unknown_ignored(self, session_dir: Path) -> None:
        (session_dir / "config.json").write_text(json.dumps({"timeout_minutes": 42, "prog_id": "bogus", "attach_only": True}))
        assert ConnectionConfig.load(session_dir) == {"timeout_minutes": 42, "attach_only": True}

    def test_malformed_json_returns_empty(self, session_dir: Path) -> None:
        (session_dir / "config.json").write_text("{not json")
        assert ConnectionConfig.load(session_dir) == {}

    def test_config_path_lives_in_session_dir(self, session_dir: Path) -> None:
        assert ConnectionConfig.path(session_dir) == SessionManager.SESSION_DIR / "config.json"


class TestResolveTimeout:
    """The verbatim four-tier chain: flag > config > env > default."""

    def test_flag_wins_over_config_and_env(self) -> None:
        assert ConnectionConfig.resolve_timeout(7, {"timeout_minutes": 42}, "99") == 7

    def test_config_tier(self) -> None:
        assert ConnectionConfig.resolve_timeout(None, {"timeout_minutes": 42}, None) == 42

    def test_env_tier(self) -> None:
        assert ConnectionConfig.resolve_timeout(None, {}, "99") == 99

    def test_default_is_zero(self) -> None:
        assert ConnectionConfig.DEFAULT_TIMEOUT_MINUTES == 0
        assert ConnectionConfig.resolve_timeout(None, {}, None) == 0

    def test_negative_flag_falls_to_default(self) -> None:
        assert ConnectionConfig.resolve_timeout(-1, {"timeout_minutes": 42}, "99") == 0

    def test_negative_config_falls_to_default(self) -> None:
        assert ConnectionConfig.resolve_timeout(None, {"timeout_minutes": -3}, None) == 0

    def test_non_numeric_config_falls_to_env(self) -> None:
        assert ConnectionConfig.resolve_timeout(None, {"timeout_minutes": "abc"}, "31") == 31

    def test_invalid_env_falls_to_default(self) -> None:
        assert ConnectionConfig.resolve_timeout(None, {}, "abc") == 0


class TestInitConfig:
    def test_writes_selected_keys(self, session_dir: Path) -> None:
        path = ConnectionConfig.init(session_dir, timeout_minutes=30, default_format="json")
        assert path == ConnectionConfig.path(session_dir)
        assert json.loads(path.read_text()) == {"timeout_minutes": 30, "default_format": "json"}

    def test_refuses_overwrite_without_force(self, session_dir: Path) -> None:
        ConnectionConfig.init(session_dir, timeout_minutes=30)
        with pytest.raises(CliExecutionError) as exc_info:
            ConnectionConfig.init(session_dir, timeout_minutes=1)
        assert exc_info.value.exit_code == 2
        assert exc_info.value.category == "validation"

    def test_force_overwrites(self, session_dir: Path) -> None:
        ConnectionConfig.init(session_dir, timeout_minutes=30)
        ConnectionConfig.init(session_dir, timeout_minutes=1, force=True)
        assert json.loads(ConnectionConfig.path(session_dir).read_text())["timeout_minutes"] == 1

    def test_invalid_default_format_rejected(self, session_dir: Path) -> None:
        with pytest.raises(CliExecutionError) as exc_info:
            ConnectionConfig.init(session_dir, default_format="bogus")
        assert exc_info.value.exit_code == 2
        assert exc_info.value.category == "validation"


class TestConfigInit:
    """ConnectionConfig.init writes the config file for `config init`."""

    def test_init_writes_selected_defaults(self, tmp_path: Path) -> None:
        path = ConnectionConfig.init(tmp_path, attach_only=True, timeout_minutes=30, hidden_ui=True, default_format="json")

        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload == {"attach_only": True, "timeout_minutes": 30, "hidden_ui": True, "default_format": "json"}

    def test_init_refuses_existing_file_without_force(self, tmp_path: Path) -> None:
        ConnectionConfig.init(tmp_path, attach_only=True)

        with pytest.raises(CliExecutionError) as exc_info:
            ConnectionConfig.init(tmp_path, attach_only=True)

        assert "Config file already exists" in str(exc_info.value)
        assert "Re-run with --force to overwrite." in str(exc_info.value.hint)

    def test_init_force_overwrites_existing_file(self, tmp_path: Path) -> None:
        ConnectionConfig.init(tmp_path, attach_only=True)
        path = ConnectionConfig.init(tmp_path, attach_only=False, force=True)

        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload == {"attach_only": False}

    def test_init_rejects_invalid_format(self, tmp_path: Path) -> None:
        with pytest.raises(CliExecutionError) as exc_info:
            ConnectionConfig.init(tmp_path, default_format="yaml")

        assert "Invalid default_format 'yaml'" in str(exc_info.value)

    def test_init_omits_unset_defaults(self, tmp_path: Path) -> None:
        path = ConnectionConfig.init(tmp_path)

        assert json.loads(path.read_text(encoding="utf-8")) == {}


class TestConfigReadEdgeCases:
    """Malformed config files are ignored with a warning, not fatal."""

    def test_non_object_config_is_ignored(self, tmp_path: Path) -> None:
        (tmp_path / "config.json").write_text("[1, 2, 3]", encoding="utf-8")

        # caplog is unreliable here: an earlier test leaks propagate=False on
        # the rhapsody_cli logger, so assert on the logger mock directly.
        with patch.object(ConnectionConfig, "logger") as mock_logger:
            data = ConnectionConfig.load(tmp_path)

        assert data == {}
        assert "must contain a JSON object" in str(mock_logger.warning.call_args)

    def test_env_timeout_below_zero_falls_back_to_default(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("RHAPSODY_CLI_TIMEOUT", "-5")

        assert ConnectionConfig.resolve_timeout(None, {}, os.environ.get("RHAPSODY_CLI_TIMEOUT")) == ConnectionConfig.DEFAULT_TIMEOUT_MINUTES


class TestConfigInitAction:
    """The `config init` action wires flags into ConnectionConfig.init."""

    def test_execute_writes_config_and_prints_path(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        from rhapsody_cli.actions.config.init import ConfigInitAction

        monkeypatch.setattr(SessionManager, "SESSION_DIR", tmp_path)
        action = ConfigInitAction()
        action.output_format = "table"
        args = argparse.Namespace(attach_only=True, timeout=15, hidden_ui=False, default_format="csv", force=False)

        action.execute(args)

        assert "Config written:" in capsys.readouterr().out
        payload = json.loads((tmp_path / "config.json").read_text(encoding="utf-8"))
        assert payload == {"attach_only": True, "timeout_minutes": 15, "default_format": "csv"}

    def test_execute_json_format_emits_result(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
        from rhapsody_cli.actions.config.init import ConfigInitAction

        monkeypatch.setattr(SessionManager, "SESSION_DIR", tmp_path)
        action = ConfigInitAction()
        action.output_format = "json"
        args = argparse.Namespace(attach_only=False, timeout=None, hidden_ui=None, default_format=None, force=False)

        action.execute(args)

        payload = json.loads(capsys.readouterr().out)
        assert payload == {"config_path": str(tmp_path / "config.json")}

    def test_registration(self) -> None:
        import argparse

        from rhapsody_cli.actions.config.init import ConfigInitAction

        action = ConfigInitAction()
        assert action.command_id == "init"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["init", "--attach-only", "--timeout", "10", "--default-format", "json", "--force"])
        assert args.attach_only is True
        assert args.timeout == 10
        assert args.default_format == "json"
        assert args.force is True
