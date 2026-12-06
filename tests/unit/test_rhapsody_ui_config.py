"""Regression tests for the shared Rhapsody UI-mode configuration."""

from tests.conftest import ui_is_hidden


class _FakeConfig:
    """Minimal pytest Config stand-in that only answers the visibility option."""

    def __init__(self, visible: bool) -> None:
        self._visible = visible

    def getoption(self, name: str, default: bool = False) -> bool:
        assert name == "--rhapsody-visible-ui"
        return self._visible


def test_ui_is_hidden_by_default() -> None:
    """Live tests stay headless unless a caller explicitly opts into the GUI."""
    assert ui_is_hidden(_FakeConfig(visible=False)) is True


def test_ui_is_visible_only_when_opted_in() -> None:
    """The visible-UI flag is the single way to restore the GUI."""
    assert ui_is_hidden(_FakeConfig(visible=True)) is False
