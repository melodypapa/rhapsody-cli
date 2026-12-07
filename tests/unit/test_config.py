"""Task 5: connection-default config — load, resolve, init.

Consolidates the pre-existing ``connect._get_timeout`` chain
(CLI flag > ``~/.rhapsody-cli/config.json`` > ``RHAPSODY_CLI_TIMEOUT`` >
default 0) into ``rhapsody_cli.config``. Keys: ``attach_only``,
``timeout_minutes``, ``hidden_ui``, ``default_format`` — no ``prog_id``
(the facade has no plumbing for it).
"""

import json
from pathlib import Path

import pytest

from rhapsody_cli.config import DEFAULT_TIMEOUT_MINUTES, ConnectionConfig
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
        assert DEFAULT_TIMEOUT_MINUTES == 0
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
