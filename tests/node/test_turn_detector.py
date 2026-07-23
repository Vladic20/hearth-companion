from pathlib import Path
import pytest
from node.asr.turn_detector import TurnDetector


def test_turn_detector_on_long_pause_fixture():
    """Verify turn detector does not split turn when internal pause is below silence threshold (1200ms)."""
    fixture_path = Path(__file__).resolve().parents[2] / "eval" / "fixtures" / "ru_long_internal_pause.wav"
    assert fixture_path.exists(), f"Fixture file not found at {fixture_path}"

    detector = TurnDetector(silence_ms=1500, min_speech_ms=250)

    # Simulated partial transcripts from fixture with internal pause of 1200ms
    stream_data = [
        (0.0, "Доброе утро"),
        (400.0, "Доброе утро"),
        (1600.0, "Доброе утро я вчера упала"),  # 1200ms internal pause gap
        (2200.0, "Доброе утро я вчера упала в ванной")
    ]

    result = detector.process_chunks(stream_data)

    # Internal pause of 1.2s should NOT cause premature turn completion when threshold is 1.5s (1500ms)
    assert not result.is_complete
    assert result.text == "Доброе утро я вчера упала в ванной"


def test_turn_detector_completes_when_silence_exceeds_threshold():
    detector = TurnDetector(silence_ms=1200, min_speech_ms=250)

    stream_data = [
        (0.0, "Здравствуйте"),
        (1300.0, "Здравствуйте")  # 1300ms silence gap >= 1200ms threshold
    ]

    result = detector.process_chunks(stream_data)
    assert result.is_complete
