"""Full-screen and monitor-specific PNG screenshot capture."""

import logging
import time
from datetime import datetime
from pathlib import Path

import mss
import mss.tools


logger = logging.getLogger(__name__)


class ScreenshotAutomation:
    """Capture explicit monitors to timestamped PNG files."""

    def __init__(self, output_directory: Path) -> None:
        self._output_directory = output_directory

    def capture_full_screen(self) -> Path:
        """Capture all monitors as one PNG and return its saved path."""
        return self._capture(monitor_index=0)

    def capture_monitor(self, monitor_index: int) -> Path:
        """Capture one one-based monitor index and return its saved path."""
        if monitor_index < 1:
            raise ValueError("Monitor index must be at least 1.")
        return self._capture(monitor_index)

    def _capture(self, monitor_index: int) -> Path:
        started_at = time.perf_counter()
        self._output_directory.mkdir(parents=True, exist_ok=True)
        output_path = self._output_directory / f"screenshot_{datetime.now():%Y%m%d_%H%M%S_%f}.png"
        try:
            with mss.mss() as capture:
                if monitor_index >= len(capture.monitors):
                    raise ValueError("Requested monitor does not exist.")
                image = capture.grab(capture.monitors[monitor_index])
                mss.tools.to_png(image.rgb, image.size, output=str(output_path))
        except Exception:
            logger.exception("Screenshot capture failed: monitor=%s", monitor_index)
            raise
        logger.info("Captured screenshot: path=%s duration=%.3fs", output_path, time.perf_counter() - started_at)
        return output_path
