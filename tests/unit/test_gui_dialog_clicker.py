"""Tests for the modal-dialog clicker used by live tests."""

from typing import Callable, List
from unittest.mock import patch

from tests.gui_dialog_clicker import RhapsodyDialogClicker, choose_button


class _FakeGui:
    def __init__(self, buttons: List[str], message: str) -> None:
        self.buttons = buttons
        self.message = message
        self.sent: List[int] = []

    def IsWindowVisible(self, hwnd: int) -> bool:  # noqa: N802
        return True

    def GetClassName(self, hwnd: int) -> str:  # noqa: N802
        if hwnd == 1:
            return "#32770"
        return "Static" if hwnd < 100 else "Button"

    def GetWindowText(self, hwnd: int) -> str:  # noqa: N802
        if hwnd == 1:
            return "Rhapsody"
        if hwnd == 2:
            return self.message
        return self.buttons[hwnd - 100]

    def EnumWindows(self, callback: Callable[[int, object], None], param: object) -> None:  # noqa: N802
        callback(1, param)

    def EnumChildWindows(self, parent: int, callback: Callable[[int, object], None], param: object) -> None:  # noqa: N802
        callback(2, param)
        for index in range(len(self.buttons)):
            callback(100 + index, param)

    def SendMessage(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:  # noqa: N802
        self.sent.append(hwnd)
        return 0


def test_choose_button_prefers_no_for_regeneration() -> None:
    assert choose_button("code might be out-of-date, regenerate?", ["&Yes", "&No", "Cancel"]) == "No"


def test_choose_button_prefers_yes_for_save_prompt() -> None:
    assert choose_button("Save changes to project?", ["&Yes", "&No"]) == "Yes"


def test_choose_button_defaults_to_yes() -> None:
    assert choose_button("Continue?", ["OK", "&Yes"]) == "Yes"


def test_choose_button_with_no_buttons() -> None:
    assert choose_button("anything", []) is None


def test_poll_once_clicks_the_selected_button() -> None:
    gui = _FakeGui(["&Yes", "&No", "Cancel"], "The generated code might be out-of-date, regenerate?")
    clicker = RhapsodyDialogClicker()
    with patch("tests.gui_dialog_clicker._load_win32", return_value=(gui, 0x00F5)):
        clicker.poll_once()
    assert gui.sent == [101]  # the "&No" button
    assert clicker.clicks == [("Rhapsody", "No")]


def test_poll_once_is_noop_without_pywin32() -> None:
    clicker = RhapsodyDialogClicker()
    with patch("tests.gui_dialog_clicker._load_win32", return_value=None):
        clicker.poll_once()
    assert clicker.clicks == []


def test_poll_once_survives_a_dead_server() -> None:
    clicker = RhapsodyDialogClicker()
    with patch("tests.gui_dialog_clicker._load_win32", side_effect=RuntimeError("RPC server unavailable")):
        clicker.poll_once()
    assert clicker.clicks == []


def test_start_and_stop_without_pywin32() -> None:
    clicker = RhapsodyDialogClicker()
    with patch("tests.gui_dialog_clicker._load_win32", return_value=None):
        clicker.start()
        clicker.stop()
    assert clicker._thread is None
