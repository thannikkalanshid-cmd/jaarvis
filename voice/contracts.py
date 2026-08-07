"""Stable contracts shared by voice-engine implementations."""

from abc import ABC, abstractmethod


class VoiceError(Exception):
    """Base exception for voice-layer failures."""


class MicrophoneError(VoiceError):
    """Raised when microphone capture cannot be started or completed."""


class SilenceDetectedError(VoiceError):
    """Raised when no speech is detected before the capture timeout."""


class SpeechRecognitionError(VoiceError):
    """Raised when captured audio cannot be transcribed."""


class SpeechSynthesisError(VoiceError):
    """Raised when text cannot be synthesized or played."""


class SpeechRecognitionEngine(ABC):
    """Contract for a component that converts microphone speech into text."""

    @abstractmethod
    def listen(self) -> str:
        """Capture one utterance and return its transcription."""


class SpeechSynthesisEngine(ABC):
    """Contract for a component that renders text as audible speech."""

    @abstractmethod
    async def speak(self, text: str) -> None:
        """Synthesize and play text without blocking the event loop."""
