"""Continuous microphone listener gated by a local wake-word detector."""

import logging
import threading
from dataclasses import dataclass

from voice.contracts import (
    SilenceDetectedError,
    SpeechRecognitionEngine,
    VoiceError,
)
from wakeword.detector import WakeWordDetector

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ListenerEvent:
    """An explicitly activated command or wake-only activation."""

    command: str | None


class ContinuousListener:
    """Keep listening locally while sending only wake-word activations upward."""

    def __init__(
        self,
        recognizer: SpeechRecognitionEngine,
        detector: WakeWordDetector,
    ) -> None:
        self._recognizer = recognizer
        self._detector = detector
        self._stop_event = threading.Event()

    def next_activation(self) -> ListenerEvent | None:
        """Block until wake activation, an explicit stop, or a recoverable voice error."""

        while not self._stop_event.is_set():
            try:
                text = self._recognizer.listen()

                # ---------------- DEBUG ----------------
                logger.info("Recognized speech: %s", text)
                print(f"\nRecognized: {text}\n")
                # ---------------------------------------

            except SilenceDetectedError:
                continue

            except VoiceError:
                logger.exception("Continuous listening failed")
                return None

            detection = self._detector.detect(text)

            if detection.detected:
                logger.info("Wake word detected")
                return ListenerEvent(detection.command)

            logger.info("Wake word NOT detected. Ignoring: %s", text)

        return None

    def stop(self) -> None:
        """Request listener shutdown after the active recognition call returns."""
        self._stop_event.set()

    def resume(self) -> None:
        """Allow future activation listening after a prior stop request."""
        self._stop_event.clear()