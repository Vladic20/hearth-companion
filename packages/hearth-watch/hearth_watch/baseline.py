"""Baseline model with running statistics and warmup period handling."""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class RunningStat:
    mean: float = 0.0
    variance: float = 0.0
    n: int = 0


@dataclass
class Baseline:
    """Personal baseline model. Not population-based."""
    speech_rate_wpm: RunningStat
    pause_ratio: RunningStat
    turn_length_words: RunningStat
    lexical_diversity: RunningStat
    samples: int = 0
    is_warm: bool = False
    warmup_sessions: int = 14

    def update(self, session_metrics: Dict[str, float]) -> None:
        self.samples += 1
        if self.samples >= self.warmup_sessions:
            self.is_warm = True
