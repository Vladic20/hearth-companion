import time
import pytest
from node.tts.engine import StreamingTTS


@pytest.mark.asyncio
async def test_streaming_tts_latency_and_format():
    tts = StreamingTTS(voice="ru_RU-irina-medium", output_format="mulaw_8000")

    start_time = time.monotonic()
    chunks = []
    
    async for chunk in tts.synthesize_stream("Здравствуйте! Как ваши дела?"):
        if not chunks:
            time_to_first_chunk_ms = (time.monotonic() - start_time) * 1000.0
        chunks.append(chunk)

    # Acceptance criteria: time to first audio chunk <= 400ms on minimal profile
    assert time_to_first_chunk_ms <= 400.0, f"TTS latency to first chunk was {time_to_first_chunk_ms}ms"
    assert len(chunks) > 0
    assert all(isinstance(c, bytes) for c in chunks)
