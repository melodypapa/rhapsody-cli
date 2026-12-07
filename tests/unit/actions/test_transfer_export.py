"""Tests for the root ``export`` action's connection behaviour.

Window-flash regression: export used the shared ``_connect_app()`` default,
which launches a full visible Rhapsody instance whenever attach fails — for a
read-only command. Export must connect attach-only and fail fast instead; the
explicit way to launch remains ``rhapsody connect``.
"""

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
