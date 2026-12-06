"""Best-effort dismissal of Rhapsody modal dialogs during live tests.

A modal "Save changes?" / "regenerate code?" prompt blocks COM automation
until a button is clicked. This helper watches top-level Rhapsody dialogs and
clicks a safe button so a long test session does not hang. It is a no-op when
pywin32 is unavailable (non-Windows machines).
"""

from __future__ import annotations

import importlib
import tempfile
import threading
from pathlib import Path
from typing import Callable, Protocol, cast

_DIALOG_TITLE = "Rhapsody"
_DIALOG_CLASS = "#32770"
_BUTTON_CLASS = "Button"


class _Win32Gui(Protocol):
    def IsWindowVisible(self, hwnd: int) -> bool: ...  # noqa: N802

    def GetWindowText(self, hwnd: int) -> str: ...  # noqa: N802

    def GetClassName(self, hwnd: int) -> str: ...  # noqa: N802

    def EnumWindows(self, callback: Callable[[int, object], None], param: object) -> None: ...  # noqa: N802

    def EnumChildWindows(self, parent: int, callback: Callable[[int, object], None], param: object) -> None: ...  # noqa: N802

    def SendMessage(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int: ...  # noqa: N802


def _load_win32() -> tuple[_Win32Gui, int] | None:
    """Return the win32gui module and BM_CLICK, or None off Windows."""
    try:
        gui = cast(_Win32Gui, importlib.import_module("win32gui"))
        con = importlib.import_module("win32con")
    except ImportError:
        return None
    return gui, int(con.BM_CLICK)


def choose_button(message: str, buttons: list[str]) -> str | None:
    """Pick which dialog button to click, based on the prompt text."""
    text = message.lower()
    normalized = [button.replace("&", "") for button in buttons]
    options: tuple[str, ...]
    if "regenerat" in text:
        options = ("No", "Cancel", "Yes", "OK")
    elif "save" in text or "changes" in text:
        options = ("Yes", "OK", "No")
    else:
        options = ("Yes", "OK", "No", "Cancel")
    for option in options:
        if option in normalized:
            return option
    return normalized[0] if normalized else None


class RhapsodyDialogClicker:
    """Poll for Rhapsody modal dialogs and click a safe button."""

    def __init__(self, interval: float = 0.2) -> None:
        self.interval = interval
        self.clicks: list[tuple[str, str]] = []
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()

    def start(self) -> None:
        """Start the background watcher (no-op when pywin32 is absent)."""
        if _load_win32() is None or self._thread is not None:
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, name="rhapsody-dialog-clicker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the watcher and wait briefly for it to exit."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
            self._thread = None

    def __enter__(self) -> RhapsodyDialogClicker:
        self.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.stop()

    def _run(self) -> None:
        while not self._stop_event.wait(self.interval):
            self.poll_once()

    def poll_once(self) -> None:
        """Scan visible dialogs once and click a button where appropriate."""
        try:
            self._poll_once_impl()
        except Exception:  # noqa: BLE001 - a dead COM server must not kill the watcher thread
            return

    def _poll_once_impl(self) -> None:
        loaded = _load_win32()
        if loaded is None:
            return
        gui, bm_click = loaded

        dialogs: list[int] = []

        def on_top(hwnd: int, _param: object) -> None:
            if gui.IsWindowVisible(hwnd) and gui.GetClassName(hwnd) == _DIALOG_CLASS and _DIALOG_TITLE in gui.GetWindowText(hwnd):
                dialogs.append(hwnd)

        gui.EnumWindows(on_top, None)
        for dialog in dialogs:
            buttons: list[tuple[int, str]] = []
            messages: list[str] = []

            def on_child(hwnd: int, _param: object, buttons: list[tuple[int, str]] = buttons, messages: list[str] = messages) -> None:
                class_name = gui.GetClassName(hwnd)
                text = gui.GetWindowText(hwnd)
                if class_name == _BUTTON_CLASS:
                    buttons.append((hwnd, text))
                elif class_name == "Static" and text:
                    messages.append(text)

            gui.EnumChildWindows(dialog, on_child, None)
            chosen = choose_button(" ".join(messages), [text for _, text in buttons])
            if chosen is None:
                continue
            for hwnd, text in buttons:
                if text.replace("&", "") == chosen:
                    gui.SendMessage(hwnd, bm_click, 0, 0)
                    with self._lock:
                        self.clicks.append((gui.GetWindowText(dialog), chosen))
                    self._log_click(gui.GetWindowText(dialog), " ".join(messages), chosen)
                    break

    @staticmethod
    def _log_click(title: str, message: str, chosen: str) -> None:
        """Append a click record so a later crash can be diagnosed."""
        from datetime import datetime

        path = Path(tempfile.gettempdir()) / "rhapsody-dialog-clicks.log"
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat()} {title!r} {chosen!r} {message[:200]!r}\n")
        except OSError:
            pass
