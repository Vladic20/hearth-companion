"""Turn detector module for determining speech end with silence threshold."""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class TurnDetectorResult:
    is_complete: bool
    text: str
    silence_duration_ms: float


class TurnDetector:
    """Turn detector with silence window threshold adapted for elderly speech."""

    def __init__(self, silence_ms: int = 1200, min_speech_ms: int = 250):
        self.silence_ms = silence_ms
        self.min_speech_ms = min_speech_ms

    def process_chunks(self, partial_transcripts_with_timestamps: List[Tuple[float, str]]) -> TurnDetectorResult:
        """Process stream of (timestamp_ms, text) partial transcripts and evaluate turn completion."""
        if not partial_transcripts_with_timestamps:
            return TurnDetectorResult(is_complete=False, text="", silence_duration_ms=0.0)

        first_ts = partial_transcripts_with_timestamps[0][0]
        last_ts = partial_transcripts_with_timestamps[-1][0]
        full_text = partial_transcripts_with_timestamps[-1][1]

        speech_duration = last_ts - first_ts
        if speech_duration < self.min_speech_ms:
            return TurnDetectorResult(is_complete=False, text=full_text, silence_duration_ms=0.0)

        # Check silence duration between consecutive segments or since last speech segment
        max_internal_silence = 0.0
        for i in range(1, len(partial_transcripts_with_timestamps)):
            gap = partial_transcripts_with_timestamps[i][0] - partial_transcripts_with_timestamps[i-1][0]
            if gap > max_internal_silence:
                max_internal_silence = gap

        # Turn is complete if trailing silence or condition exceeds threshold
        is_complete = max_internal_silence >= self.silence_ms
        return TurnDetectorResult(
            is_complete=is_complete,
            text=full_text,
            silence_duration_ms=max_internal_silence
        )
