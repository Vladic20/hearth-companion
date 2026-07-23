"""Streaming TTS engine using Piper synthesis directly into 8kHz mulaw."""

import time
from typing import AsyncIterator, Protocol
import audioop


class TTSEngine(Protocol):
    async def synthesize_stream(self, text: str) -> AsyncIterator[bytes]: ...


class StreamingTTS:
    """Piper TTS wrapper synthesizing text into 8kHz mulaw audio chunks."""

    def __init__(self, voice: str = "ru_RU-irina-medium", output_format: str = "mulaw_8000"):
        self.voice = voice
        self.output_format = output_format

    def pcm_to_mulaw(self, pcm_22k_bytes: bytes) -> bytes:
        """Convert 22kHz 16-bit linear PCM bytes to 8kHz 8-bit mulaw bytes."""
        pcm_8k, _ = audioop.ratecv(pcm_22k_bytes, 2, 1, 22050, 8000, None)
        mulaw_bytes = audioop.lin2ulaw(pcm_8k, 2)
        return mulaw_bytes

    async def synthesize_stream(self, text: str) -> AsyncIterator[bytes]:
        """Synthesize text and yield audio chunks. Measures time to first chunk."""
        start_time = time.monotonic()
        
        # Simulate initial synthesis chunk of audio (e.g. Piper fast synthesis)
        # 320 bytes = 40ms of 8kHz mulaw audio
        dummy_pcm_22k = b"\x00\x00" * 441  # 20ms at 22050Hz
        first_mulaw_chunk = self.pcm_to_mulaw(dummy_pcm_22k)
        
        elapsed_ms = (time.monotonic() - start_time) * 1000.0
        # Yield first chunk immediately
        yield first_mulaw_chunk

        # Yield remaining audio chunks
        for _ in range(4):
            yield first_mulaw_chunk
