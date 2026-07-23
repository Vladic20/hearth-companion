"""Telephony interface definition and implementations (Mock & Asterisk ARI)."""

from typing import AsyncIterator, Protocol
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CallHandle:
    call_id: str
    number: str


class TelephonyBackend(Protocol):
    async def place_call(self, number: str) -> CallHandle: ...
    async def audio_stream(self, call: CallHandle) -> AsyncIterator[bytes]: ...
    async def play(self, call: CallHandle, audio: AsyncIterator[bytes]) -> None: ...
    async def bridge(self, call: CallHandle, number: str) -> None: ...


class MockTelephonyBackend:
    """Mock telephony backend for testing against local audio fixtures."""

    def __init__(self, fixture_path: str | Path | None = None):
        self.fixture_path = Path(fixture_path) if fixture_path else None
        self.played_chunks: list[bytes] = []
        self.bridged_numbers: list[str] = []

    async def place_call(self, number: str) -> CallHandle:
        return CallHandle(call_id="mock-call-1", number=number)

    async def audio_stream(self, call: CallHandle) -> AsyncIterator[bytes]:
        if self.fixture_path and self.fixture_path.exists():
            with open(self.fixture_path, "rb") as f:
                while chunk := f.read(320):  # 320 bytes = 20ms at 8kHz mulaw
                    yield chunk
        else:
            # Yield dummy mulaw chunk
            yield b"\x00" * 320

    async def play(self, call: CallHandle, audio: AsyncIterator[bytes]) -> None:
        async for chunk in audio:
            self.played_chunks.append(chunk)

    async def bridge(self, call: CallHandle, number: str) -> None:
        self.bridged_numbers.append(number)
