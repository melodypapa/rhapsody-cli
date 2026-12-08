"""Connection-default config: load, resolve and init (agent-UX Task 5).

Consolidates the pre-existing ``connect._get_timeout`` resolution chain —
CLI flag > ``~/.rhapsody-cli/config.json`` > ``RHAPSODY_CLI_TIMEOUT`` env
var > default 0 (no expiry) — verbatim, and generalizes it beyond ``timeout_minutes``.
Keys: ``attach_only``, ``timeout_minutes``, ``hidden_ui``,
``default_format``. There is deliberately no ``prog_id`` key: the
``RhapsodyApplication.connect`` facade has no plumbing for it.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Optional

from rhapsody_cli.exceptions import CliExecutionError


class ConnectionConfig:
    """Read, resolve and write the connection-default config."""

    logger: logging.Logger = logging.getLogger(__name__)

    DEFAULT_TIMEOUT_MINUTES = 0  # 0 means the session never expires
    VALID_FORMATS = ("table", "json", "csv")
    KNOWN_KEYS = ("attach_only", "timeout_minutes", "hidden_ui", "default_format")

    @staticmethod
    def path(session_dir: Path) -> Path:
        """Return the config file path inside the session directory."""
        return session_dir / "config.json"

    @staticmethod
    def load(session_dir: Path) -> Dict[str, object]:
        """Load the connection defaults; unknown keys are ignored.

        Args:
            session_dir: The session directory holding ``config.json``.

        Returns:
            The known config keys, or ``{}`` when the file is absent, malformed
            or not a JSON object (each logged as a warning).
        """
        path = ConnectionConfig.path(session_dir)
        if not path.exists():
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            ConnectionConfig.logger.warning("Failed to read config file: %s", e)
            return {}
        if not isinstance(data, dict):
            ConnectionConfig.logger.warning("Config file must contain a JSON object; ignoring")
            return {}
        return {key: value for key, value in data.items() if key in ConnectionConfig.KNOWN_KEYS}

    @staticmethod
    def resolve_timeout(flag_value: Optional[int], config: Dict[str, object], env_value: Optional[str]) -> int:
        """Resolve the session timeout. The verbatim four-tier chain.

        Priority: CLI flag > config file > ``RHAPSODY_CLI_TIMEOUT`` env var >
        default. Warnings match the extracted original; a non-numeric config
        value falls through to the environment tier (the original crashed on
        that edge — the fix is noted here deliberately).

        Args:
            flag_value: ``--timeout`` value, or None when the flag is absent.
            config: The loaded config mapping.
            env_value: ``RHAPSODY_CLI_TIMEOUT`` value, or None.

        Returns:
            Timeout in minutes (0 = no timeout).
        """
        # 1. CLI flag
        if flag_value is not None:
            if flag_value < 0:
                ConnectionConfig.logger.warning("Invalid timeout %d, using default (%d minutes)", flag_value, ConnectionConfig.DEFAULT_TIMEOUT_MINUTES)
                return ConnectionConfig.DEFAULT_TIMEOUT_MINUTES
            return int(flag_value)

        # 2. Config file
        if "timeout_minutes" in config:
            try:
                timeout = int(str(config["timeout_minutes"]))
            except (TypeError, ValueError):
                ConnectionConfig.logger.warning("Invalid timeout_minutes in config; trying environment")
            else:
                if timeout < 0:
                    ConnectionConfig.logger.warning("Invalid timeout in config, using default")
                    return ConnectionConfig.DEFAULT_TIMEOUT_MINUTES
                return timeout

        # 3. Environment variable
        if env_value:
            try:
                timeout = int(env_value)
            except ValueError:
                ConnectionConfig.logger.warning("Invalid RHAPSODY_CLI_TIMEOUT, using default")
            else:
                if timeout < 0:
                    ConnectionConfig.logger.warning("Invalid RHAPSODY_CLI_TIMEOUT, using default")
                    return ConnectionConfig.DEFAULT_TIMEOUT_MINUTES
                return timeout

        # 4. Default
        return ConnectionConfig.DEFAULT_TIMEOUT_MINUTES

    @staticmethod
    def init(
        session_dir: Path,
        *,
        attach_only: Optional[bool] = None,
        timeout_minutes: Optional[int] = None,
        hidden_ui: Optional[bool] = None,
        default_format: Optional[str] = None,
        force: bool = False,
    ) -> Path:
        """Write the connection defaults to ``config.json``.

        Args:
            session_dir: The session directory to write into.
            attach_only: Attach-only default (True written when set).
            timeout_minutes: Session timeout in minutes (0 = no timeout).
            hidden_ui: Hidden-GUI default (True written when set).
            default_format: Global ``--format`` default; must be a valid format.
            force: Overwrite an existing config file.

        Returns:
            The written config path.

        Raises:
            CliExecutionError: ``category="validation"``, ``exit_code=2`` when
                the file exists without ``--force`` or ``default_format`` is
                invalid.
        """
        path = ConnectionConfig.path(session_dir)
        if path.exists() and not force:
            raise CliExecutionError(
                f"Config file already exists: {path}",
                exit_code=2,
                category="validation",
                hint="Re-run with --force to overwrite.",
            )
        if default_format is not None and default_format not in ConnectionConfig.VALID_FORMATS:
            raise CliExecutionError(
                f"Invalid default_format '{default_format}'",
                exit_code=2,
                category="validation",
                hint=f"Valid values: {', '.join(ConnectionConfig.VALID_FORMATS)}",
            )
        data: Dict[str, object] = {}
        if attach_only is not None:
            data["attach_only"] = attach_only
        if timeout_minutes is not None:
            data["timeout_minutes"] = timeout_minutes
        if hidden_ui is not None:
            data["hidden_ui"] = hidden_ui
        if default_format is not None:
            data["default_format"] = default_format
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return path
