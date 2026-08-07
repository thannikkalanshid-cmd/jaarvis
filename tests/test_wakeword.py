"""Unit tests for conservative local wake-word detection."""

from wakeword.detector import WakeWordDetector


def test_detector_accepts_case_insensitive_wake_word_with_command() -> None:
    """Wake phrase at utterance start returns the trailing command."""
    detection = WakeWordDetector("Hey Jarvis").detect("HEY jarvis open notepad")

    assert detection.detected is True
    assert detection.command == "open notepad"


def test_detector_ignores_unrelated_or_embedded_speech() -> None:
    """Phrase embedded after other speech is not treated as explicit activation."""
    detection = WakeWordDetector().detect("I said hey jarvis earlier")

    assert detection.detected is False
