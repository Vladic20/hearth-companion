"""Echo bot pipeline for full call cycle without LLM (Telephony -> ASR -> TTS -> Telephony)."""

import time
from pathlib import Path
from typing import Tuple
from node.telephony.backend import MockTelephonyBackend, CallHandle
from node.asr.engine import StreamingASR
from node.tts.engine import StreamingTTS


class EchoBot:
    """Pipeline executing phone call echo cycle and measuring turn latency."""

    def __init__(self, fixture_path: str | Path):
        self.fixture_path = Path(fixture_path)
        self.telephony = MockTelephonyBackend(fixture_path=self.fixture_path)
        self.asr = StreamingASR(model_size="small", compute_type="int8", language="ru")
        self.tts = StreamingTTS(voice="ru_RU-irina-medium", output_format="mulaw_8000")

    async def run_echo_cycle(self) -> Tuple[float, str]:
        """Runs call cycle and returns (latency_ms, transcribed_text)."""
        handle = await self.telephony.place_call("+37100000000")

        # Stream audio from telephony into ASR
        audio_stream = self.telephony.audio_stream(handle)
        
        start_time = time.monotonic()
        transcribed_text = ""
        async for partial_text in self.asr.transcribe_stream(audio_stream):
            transcribed_text = partial_text

        # Synthesize transcribed text back via TTS into Telephony
        tts_stream = self.tts.synthesize_stream(transcribed_text)
        await self.telephony.play(handle, tts_stream)
        
        latency_ms = (time.monotonic() - start_time) * 1000.0
        return latency_ms, transcribed_text
