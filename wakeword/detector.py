from dataclasses import dataclass
from difflib import SequenceMatcher


@dataclass(frozen=True, slots=True)
class WakeDetection:
    detected: bool
    command: str | None = None


class WakeWordDetector:
    def __init__(self, wake_word: str = "hey jarvis") -> None:
        self._wake_word = self._normalize(wake_word)

    def detect(self, text: str) -> WakeDetection:
        text = self._normalize(text)

        words = text.split()

        # Try first 2 words
        if len(words) >= 2:
            candidate = " ".join(words[:2])

            similarity = SequenceMatcher(
                None,
                candidate,
                self._wake_word,
            ).ratio()

            if similarity >= 0.80:
                command = " ".join(words[2:]).strip()
                return WakeDetection(True, command or None)

        # Fallback exact match
        if self._wake_word in text:
            command = text.split(self._wake_word, 1)[1].strip()
            return WakeDetection(True, command or None)

        return WakeDetection(False)

    @staticmethod
    def _normalize(text: str) -> str:
        return " ".join(text.casefold().split())