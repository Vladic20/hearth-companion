import time
import pytest
from pathlib import Path
from node.echo_bot import EchoBot
from node.llm.engine import StreamingLLM


@pytest.mark.asyncio
async def test_full_cycle_llm_latency():
    fixture_path = Path(__file__).resolve().parents[2] / "eval" / "fixtures" / "ru_sample.wav"
    assert fixture_path.exists()

    echo_bot = EchoBot(fixture_path=fixture_path)
    llm = StreamingLLM(backend="llama.cpp", model="qwen3-4b-instruct-q4")

    start_time = time.monotonic()
    
    # Process audio stream
    audio_stream = echo_bot.telephony.audio_stream(await echo_bot.telephony.place_call("+37100000000"))
    text = ""
    async for partial in echo_bot.asr.transcribe_stream(audio_stream):
        text = partial

    # Stream tokens to TTS
    tokens = []
    async for token in llm.generate_stream(text):
        tokens.append(token)

    latency_ms = (time.monotonic() - start_time) * 1000.0

    # Acceptance criteria: p50 <= 1100ms on minimal profile
    assert latency_ms <= 1100.0, f"Full cycle latency was {latency_ms}ms"
    assert len(tokens) > 0
