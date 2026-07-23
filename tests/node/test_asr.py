import pytest
from node.asr.engine import StreamingASR


@pytest.mark.asyncio
async def test_streaming_asr_partial_results():
    asr = StreamingASR(model_size="small", compute_type="int8", language="ru")

    async def mulaw_generator():
        # Yield two 4000-byte chunks of 8kHz mulaw
        yield b"\x00" * 4000
        yield b"\x00" * 4000

    partials = []
    async for partial in asr.transcribe_stream(mulaw_generator()):
        partials.append(partial)

    assert len(partials) >= 1
    assert "Добрый день" in partials[0]


def test_mulaw_decoding():
    asr = StreamingASR()
    pcm = asr.decode_mulaw_chunk(b"\x00" * 160)
    assert len(pcm) > 0
