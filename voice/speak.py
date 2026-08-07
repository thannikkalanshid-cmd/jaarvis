"""Asynchronous Edge text-to-speech synthesis for Windows."""

import asyncio
import logging
import tempfile
from dataclasses import dataclass
from pathlib import Path

import edge_tts
from playsound3 import playsound

from voice.contracts import SpeechSynthesisEngine, SpeechSynthesisError


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class SynthesisConfig:
    """Configuration for Edge neural text-to-speech output."""

    voice: str = "en-US-AriaNeural"
    rate: str = "+0%"
    volume: str = "+0%"
    pitch: str = "+0Hz"


class SpeechSynthesizer(SpeechSynthesisEngine):
    """Synthesize text to a temporary MP3 file and play it asynchronously."""

    def __init__(self, config: SynthesisConfig | None = None) -> None:
        self._config = config or SynthesisConfig()

    async def speak(self, text: str) -> None:
        """Synthesize, play, and reliably remove temporary audio for *text*."""
        normalized_text = text.strip()
        if not normalized_text:
            logger.warning("Skipped synthesis for empty text")
            return

        audio_path = self._create_temp_audio_path()
        try:
            logger.info("Synthesizing speech with voice %s", self._config.voice)
            communicator = edge_tts.Communicate(
                normalized_text,
                voice=self._config.voice,
                rate=self._config.rate,
                volume=self._config.volume,
                pitch=self._config.pitch,
            )
            await communicator.save(str(audio_path))
            await asyncio.to_thread(self._play_audio, audio_path)
            logger.info("Speech playback completed")
        except Exception as error:
            logger.exception("Speech synthesis or playback failed")
            raise SpeechSynthesisError("Unable to synthesize or play speech.") from error
        finally:
            self._remove_temp_audio(audio_path)

    @staticmethod
    def _create_temp_audio_path() -> Path:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as file:
            return Path(file.name)

    @staticmethod
    def _play_audio(audio_path: Path) -> None:
        playsound(str(audio_path), block=True)

    @staticmethod
    def _remove_temp_audio(audio_path: Path) -> None:
        try:
            audio_path.unlink(missing_ok=True)
        except OSError:
            logger.warning("Unable to remove temporary audio file: %s", audio_path)
