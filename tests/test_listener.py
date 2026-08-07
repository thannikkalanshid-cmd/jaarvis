"""Unit tests for wake-word-gated continuous listening."""

from listener.continuous import ContinuousListener
from wakeword.detector import WakeWordDetector


class SequenceRecognizer:
    """Recognition fake returning a fixed sequence of utterances."""

    def __init__(self, utterances: list[str]) -> None:
        self._utterances = utterances

    def listen(self) -> str:
        return self._utterances.pop(0)


def test_listener_ignores_speech_until_wake_word() -> None:
    """Only the wake-word utterance becomes an event for the engine."""
    listener = ContinuousListener(
        SequenceRecognizer(["background conversation", "hey jarvis calculate 2 + 2"]),
        WakeWordDetector(),
    )

    event = listener.next_activation()

    assert event is not None
    assert event.command == "calculate 2 + 2"
