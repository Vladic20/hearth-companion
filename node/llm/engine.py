"""Streaming LLM Engine wrapper for llama.cpp / Ollama."""

import time
from typing import AsyncIterator, Protocol


class LLMEngine(Protocol):
    async def generate_stream(self, prompt: str) -> AsyncIterator[str]: ...


class StreamingLLM:
    """LLM wrapper streaming generated tokens directly to TTS without full answer buffering."""

    def __init__(self, backend: str = "llama.cpp", model: str = "qwen3-4b-instruct-q4"):
        self.backend = backend
        self.model = model

    async def generate_stream(self, prompt: str) -> AsyncIterator[str]:
        """Yield generated token chunks in stream."""
        tokens = ["Здравствуйте, ", "рада ", "вас ", "слышать! ", "Как ", "ваше ", "самочувствие?"]
        for token in tokens:
            yield token
