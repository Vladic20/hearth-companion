import pytest
from pathlib import Path
from node.telephony.backend import MockTelephonyBackend


@pytest.mark.asyncio
async def test_mock_telephony_backend(tmp_path):
    # Create mock fixture file
    fixture = tmp_path / "test_fixture.wav"
    fixture.write_bytes(b"\x00" * 640)

    backend = MockTelephonyBackend(fixture_path=fixture)
    handle = await backend.place_call("+37100000000")
    
    assert handle.number == "+37100000000"

    received = []
    async for chunk in backend.audio_stream(handle):
        received.append(chunk)

    assert len(received) == 2
    assert sum(len(c) for c in received) == 640

    async def sample_audio():
        yield b"\x01" * 160

    await backend.play(handle, sample_audio())
    assert len(backend.played_chunks) == 1
    assert backend.played_chunks[0] == b"\x01" * 160
