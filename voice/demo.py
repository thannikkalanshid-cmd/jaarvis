"""Manual end-to-end demo for the Jarvis voice layer."""

import asyncio
import logging

from core.config import get_settings
from core.logging import configure_logging
from voice import SilenceDetectedError, SpeechRecognizer, SpeechSynthesizer, VoiceError


logger = logging.getLogger(__name__)


async def run_demo() -> None:
    """Speak a greeting, transcribe one utterance, and repeat it aloud."""
    configure_logging(get_settings())
    recognizer = SpeechRecognizer()
    synthesizer = SpeechSynthesizer()

    greeting = "Hello, I am Jarvis."
    print(f"Jarvis: {greeting}")
    await synthesizer.speak(greeting)

    try:
        text = await asyncio.to_thread(recognizer.listen)
    except SilenceDetectedError:
        logger.info("Demo ended because no speech was detected.")
        return
    except VoiceError:
        logger.exception("Voice demo failed")
        return

    print(f"Recognized text: {text}")
    print(f"Jarvis: {text}")
    await synthesizer.speak(text)


if __name__ == "__main__":
    asyncio.run(run_demo())
