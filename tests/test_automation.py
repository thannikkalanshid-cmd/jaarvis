"""Mocked unit tests for explicit desktop automation services."""

from automation.clipboard import ClipboardAutomation
from automation.desktop import AutomationSafetyError, DesktopAutomation, ProcessInfo
from automation.keyboard import KeyboardAutomation
from automation.mouse import MouseAutomation
from automation.screenshots import ScreenshotAutomation
from automation.windows import WindowAutomation


def test_desktop_opens_explicit_application(monkeypatch) -> None:
    """Application launch delegates to a non-shell subprocess."""
    calls: list[list[str]] = []

    class FakeProcess:
        pid = 42

    def fake_popen(command, shell):
        calls.append(command)
        assert shell is False
        return FakeProcess()

    monkeypatch.setattr("automation.desktop.subprocess.Popen", fake_popen)

    assert DesktopAutomation().open_application("notepad") == 42
    assert calls == [["notepad"]]


def test_desktop_checks_running_process(monkeypatch) -> None:
    """Process lookup compares process names case-insensitively."""
    desktop = DesktopAutomation()
    monkeypatch.setattr(desktop, "list_running_processes", lambda: [ProcessInfo(1, "notepad.exe")])

    assert desktop.is_application_running("Notepad.exe") is True


def test_keyboard_rejects_ctrl_alt_delete() -> None:
    """Unsupported secure-attention shortcut is blocked before input occurs."""
    try:
        KeyboardAutomation().hotkey("ctrl", "alt", "delete")
    except AutomationSafetyError:
        return
    raise AssertionError("Ctrl+Alt+Delete must be blocked")


def test_mouse_rejects_coordinates_outside_primary_screen(monkeypatch) -> None:
    """Mouse clicks require caller coordinates inside primary-screen bounds."""
    monkeypatch.setattr("automation.mouse.pyautogui.size", lambda: (100, 100))

    try:
        MouseAutomation().click(100, 10)
    except ValueError:
        return
    raise AssertionError("Out-of-bounds click must be rejected")


def test_clipboard_reads_and_clears_text(monkeypatch) -> None:
    """Clipboard methods delegate to the clipboard provider without keyboard input."""
    state = {"text": "initial"}
    monkeypatch.setattr("automation.clipboard.pyperclip.copy", lambda value: state.update(text=value))
    monkeypatch.setattr("automation.clipboard.pyperclip.paste", lambda: state["text"])
    clipboard = ClipboardAutomation()

    clipboard.copy("Jarvis")
    assert clipboard.read() == "Jarvis"
    clipboard.clear()
    assert clipboard.read() == ""


def test_screenshot_rejects_invalid_monitor_index(tmp_path) -> None:
    """Selected monitor captures require a one-based monitor index."""
    try:
        ScreenshotAutomation(tmp_path).capture_monitor(0)
    except ValueError:
        return
    raise AssertionError("Zero monitor index must be rejected")


def test_window_lookup_requires_exactly_one_match(monkeypatch) -> None:
    """Window actions reject ambiguous titles instead of selecting at random."""
    monkeypatch.setattr("automation.windows.gw.getWindowsWithTitle", lambda title: [])

    try:
        WindowAutomation().bring_to_front("Untitled")
    except Exception as error:
        assert "exactly one" in str(error)
        return
    raise AssertionError("Ambiguous window title must be rejected")
