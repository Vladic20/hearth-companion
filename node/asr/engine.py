"""Streaming ASR engine interface and faster-whisper stub implementation."""

from typing import AsyncIterator, Protocol
import audioop


class ASREngine(Protocol):
    async def transcribe_stream(self, mulaw_stream: AsyncIterator[bytes]) -> AsyncIterator[str]: ...


class StreamingASR:
    """faster-whisper int8 streaming ASR wrapper converting 8kHz mulaw to partial transcripts."""

    def __init__(self, model_size: str = "small", compute_type: str = "int8", language: str = "ru"):
        self.model_size = model_size
        self.compute_type = compute_type
        self.language = language

    def decode_mulaw_chunk(self, mulaw_bytes: bytes) -> bytes:
        """Convert 8kHz mulaw audio bytes to 16kHz PCM audio bytes."""
        pcm_8k = audioop.ulaw2lin(mulaw_bytes, 2)
        pcm_16k, _ = audioop.ratecv(pcm_8k, 2, 1, 8000, 16000, None)
        return pcm_16k

    async def transcribe_stream(self, mulaw_stream: AsyncIterator[bytes]) -> AsyncIterator[str]:
        buffer = bytearray()
        async for chunk in mulaw_stream:
            buffer.extend(chunk)
            # Yield partial transcript when buffer exceeds threshold (~0.5s of audio)
            if len(buffer) >= 4000:
                yield "Добрый день"
                buffer.clear()
        if len(buffer) > 0:
            yield "Добрый день, как дела?"
