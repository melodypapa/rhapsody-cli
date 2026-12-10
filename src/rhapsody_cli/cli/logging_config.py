"""Class-based logging configuration for the rhapsody_cli CLI."""

import logging
from pathlib import Path


class CliLoggingConfigurator:
    """Configures console + file logging for the rhapsody_cli package logger.

    The log file lives in LOG_DIR (``~/.rhapsody-cli``, alongside the session
    state file) so diagnostics stay findable regardless of the working
    directory the command ran from. It is written as UTF-8 so non-ASCII model
    element names survive on every platform locale.
    """

    LOGGER_NAME = "rhapsody_cli"
    LOG_DIR: Path = Path.home() / ".rhapsody-cli"
    LOG_FILE_NAME = "rhapsody-cli.log"
    LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

    def __init__(self, verbose: bool = False) -> None:
        """Store the desired verbosity for the next configure() call."""
        self.verbose = verbose

    def configure(self) -> None:
        """Apply console + file logging configuration to the rhapsody_cli logger."""
        logger = logging.getLogger(CliLoggingConfigurator.LOGGER_NAME)
        logger.handlers.clear()
        logger.setLevel(logging.DEBUG if self.verbose else logging.INFO)
        logger.propagate = False

        formatter = logging.Formatter(self.LOG_FORMAT)
        logger.addHandler(self._build_stream_handler(formatter))
        logger.addHandler(self._build_file_handler(formatter))

    def _build_stream_handler(self, formatter: logging.Formatter) -> logging.Handler:
        """Build the stderr console handler."""
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        return handler

    def _build_file_handler(self, formatter: logging.Formatter) -> logging.Handler:
        """Build the append-mode UTF-8 file handler writing to the LOG_DIR log file."""
        self.LOG_DIR.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(str(self.LOG_DIR / self.LOG_FILE_NAME), mode="a", encoding="utf-8")
        handler.setFormatter(formatter)
        return handler
