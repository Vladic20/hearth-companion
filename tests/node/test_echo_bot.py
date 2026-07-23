from pathlib import Path
import pytest
from node.echo_bot import EchoBot


@pytest.mark.asyncio
async def test_echo_bot_pipeline():
    fixture_path = Path(__file__).resolve().parents[2] / "eval" / "fixtures" / "ru_sample.wav"
    assert fixture_path.exists(), f"Fixture file not found at {fixture_path}"

    echo_bot = EchoBot(fixture_path=fixture_path)
    latencies = []

    for _ in range(5):
        latency_ms, text = await echo_bot.run_echo_cycle()
        latencies.append(latency_ms)
        assert len(text) > 0

    avg_latency = sum(latencies) / len(latencies)
    assert avg_latency < 500.0, f"Echo bot latency too high: {avg_latency}ms"
