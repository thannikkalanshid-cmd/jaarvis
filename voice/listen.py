"""Microphone capture and faster-whisper speech recognition."""

import logging
import threading
import time
from dataclasses import dataclass

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

from voice.contracts import (
    MicrophoneError,
    SilenceDetectedError,
    SpeechRecognitionEngine,
    SpeechRecognitionError,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RecognitionConfig:
    """Tunable parameters for one microphone recognition session."""

    model_size: str = "small"

    # Force CPU instead of CUDA
    device: str = "cpu"

    # Best compute type for CPU
    compute_type: str = "int8"

    sample_rate: int = 16_000
    channels: int = 1
    block_duration_seconds: float = 0.1
    silence_threshold: float = 0.015
    silence_duration_seconds: float = 1.2
    timeout_seconds: float = 12.0

    # Force English recognition
    language: str | None = "en"


class SpeechRecognizer(SpeechRecognitionEngine):
    """Capture a single spoken utterance and transcribe it with faster-whisper."""

    def __init__(self, config: RecognitionConfig | None = None) -> None:
        self._config = config or RecognitionConfig()
        self._model: WhisperModel | None = None
        self._model_lock = threading.Lock()

    def listen(self) -> str:
        """Record until speech ends, then return a non-empty transcription."""
        audio = self._record_utterance()
        return self._transcribe(audio)

    def _record_utterance(self) -> np.ndarray:
        config = self._config
        block_size = int(config.sample_rate * config.block_duration_seconds)

        captured_blocks: list[np.ndarray] = []
        silence_frames = 0
        speech_detected = False
        started_at = time.monotonic()

        logger.info("Listening for speech")

        try:
            with sd.InputStream(
                samplerate=config.sample_rate,
                channels=config.channels,
                dtype="float32",
                blocksize=block_size,
            ) as stream:
                while time.monotonic() - started_at < config.timeout_seconds:
                    block, _ = stream.read(block_size)

                    mono_block = np.mean(block, axis=1, dtype=np.float32)
                    captured_blocks.append(mono_block)

                    volume = float(np.sqrt(np.mean(np.square(mono_block))))

                    if volume >= config.silence_threshold:
                        speech_detected = True
                        silence_frames = 0
                        continue

                    if speech_detected:
                        silence_frames += block_size

                        if (
                            silence_frames / config.sample_rate
                            >= config.silence_duration_seconds
                        ):
                            break

        except sd.PortAudioError as error:
            logger.exception("Microphone capture failed")
            raise MicrophoneError(
                "Unable to capture audio from the microphone."
            ) from error

        if not speech_detected:
            logger.info("No speech detected before timeout")
            raise SilenceDetectedError(
                "No speech was detected before the listening timeout."
            )

        logger.info("Speech capture completed")

        return np.concatenate(captured_blocks)

    def _transcribe(self, audio: np.ndarray) -> str:
        try:
            segments, info = self._get_model().transcribe(
                audio,
                beam_size=8,
                language=self._config.language,
                vad_filter=True,
            )

            logger.info(
                "Detected language: %s (%.2f)",
                info.language,
                info.language_probability,
            )

            text = " ".join(
                segment.text.strip()
                for segment in segments
            ).strip()

            logger.info("Recognized text: %s", text)
            print(f"\nRecognized: {text}\n")

        except Exception as error:
            logger.exception("Speech transcription failed")
            raise SpeechRecognitionError(
                "Unable to transcribe the recorded audio."
            ) from error

        if not text:
            logger.info("Speech transcription returned no text")
            raise SilenceDetectedError(
                "No intelligible speech was recognized."
            )

        logger.info("Speech transcription completed")

        return text

    def _get_model(self) -> WhisperModel:
        with self._model_lock:
            if self._model is None:
                logger.info(
                    "Loading faster-whisper model: %s",
                    self._config.model_size,
                )

                self._model = WhisperModel(
                    self._config.model_size,
                    device="cpu",
                    compute_type="int8",
                )

        return self._model