"""Explicit Windows process and application automation services."""

import logging
import subprocess
import time
from dataclasses import dataclass

import psutil


logger = logging.getLogger(__name__)
_PROTECTED_PROCESSES = {"csrss.exe", "lsass.exe", "services.exe", "smss.exe", "wininit.exe", "winlogon.exe"}
_SAFE_TERMINAL_COMMANDS = {
    "python --version": ("python", "--version"),
    "git --version": ("git", "--version"),
    "dir": ("cmd", "/c", "dir"),
}


class AutomationError(Exception):
    """Base exception raised when an automation action cannot complete."""


class AutomationSafetyError(AutomationError):
    """Raised when a requested automation action violates a safety rule."""


@dataclass(frozen=True, slots=True)
class ProcessInfo:
    """Safe process metadata exposed by the desktop automation service."""

    pid: int
    name: str


class DesktopAutomation:
    """Launch, inspect, close, and explicitly terminate Windows processes."""

    def open_application(self, executable: str, arguments: tuple[str, ...] = ()) -> int:
        """Launch an explicitly supplied executable and return its process ID."""
        started_at = time.perf_counter()
        try:
            process = subprocess.Popen([executable, *arguments], shell=False)
        except OSError as error:
            logger.exception("Application launch failed: executable=%s", executable)
            raise AutomationError(f"Unable to open application: {executable}") from error
        logger.info("Application opened: executable=%s pid=%s duration=%.3fs", executable, process.pid, time.perf_counter() - started_at)
        return process.pid

    def close_application(self, process_name: str) -> int:
        """Request graceful termination for all matching non-protected processes."""
        return self._terminate_by_name(process_name, force=False)

    def is_application_running(self, process_name: str) -> bool:
        """Return whether a process name is currently present."""
        return any(info.name.lower() == process_name.lower() for info in self.list_running_processes())

    def list_running_processes(self) -> list[ProcessInfo]:
        """List visible process identifiers and names without exposing command lines."""
        processes = [
            ProcessInfo(process.info["pid"], process.info["name"] or "unknown")
            for process in psutil.process_iter(["pid", "name"])
        ]
        logger.info("Listed running processes: count=%s", len(processes))
        return processes

    def kill_process(self, process_name: str) -> int:
        """Force terminate matching non-protected processes after an explicit request."""
        return self._terminate_by_name(process_name, force=True)

    def run_safe_terminal_command(self, command: str) -> subprocess.CompletedProcess[str]:
        """Run one fixed read-only terminal command from the automation allowlist."""
        executable = _SAFE_TERMINAL_COMMANDS.get(command.lower().strip())
        if executable is None:
            raise AutomationSafetyError("Terminal command is not in the automation allowlist.")
        started_at = time.perf_counter()
        try:
            completed = subprocess.run(
                executable,
                capture_output=True,
                check=False,
                text=True,
                timeout=15,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            logger.exception("Safe terminal command failed: command=%s", command)
            raise AutomationError("The terminal command could not be completed.") from error
        logger.info("Safe terminal command completed: command=%s return_code=%s duration=%.3fs", command, completed.returncode, time.perf_counter() - started_at)
        return completed

    def _terminate_by_name(self, process_name: str, force: bool) -> int:
        normalized_name = process_name.lower().strip()
        if normalized_name in _PROTECTED_PROCESSES:
            raise AutomationSafetyError(f"Refusing to terminate protected process: {process_name}")

        started_at = time.perf_counter()
        matching_processes = [
            process
            for process in psutil.process_iter(["name"])
            if (process.info["name"] or "").lower() == normalized_name
        ]
        for process in matching_processes:
            try:
                process.kill() if force else process.terminate()
            except (psutil.AccessDenied, psutil.NoSuchProcess) as error:
                logger.warning("Unable to terminate process: name=%s error=%s", process_name, type(error).__name__)
        _, still_running = psutil.wait_procs(matching_processes, timeout=5)
        terminated_count = len(matching_processes) - len(still_running)
        logger.info("Process termination completed: name=%s force=%s count=%s duration=%.3fs", process_name, force, terminated_count, time.perf_counter() - started_at)
        return terminated_count
