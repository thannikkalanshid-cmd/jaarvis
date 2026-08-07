"""Speech recognition and synthesis services for Jarvis."""

from voice.contracts import (
    MicrophoneError,
    SilenceDetectedError,
    SpeechRecognitionEngine,
    SpeechRecognitionError,
    SpeechSynthesisEngine,
    SpeechSynthesisError,
    VoiceError,
)
from voice.listen import RecognitionConfig, SpeechRecognizer
from voice.speak import SpeechSynthesizer, SynthesisConfig

__all__ = [
    "MicrophoneError",
    "RecognitionConfig",
    "SilenceDetectedError",
    "SpeechRecognitionEngine",
    "SpeechRecognitionError",
    "SpeechRecognizer",
    "SpeechSynthesisEngine",
    "SpeechSynthesisError",
    "SpeechSynthesizer",
    "SynthesisConfig",
    "VoiceError",
]
