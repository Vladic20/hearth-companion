import pytest
from hearth_watch import Baseline, RunningStat, Watcher, Turn, AudioFeatures


def test_baseline_warmup_and_temporal_signal_cap():
    stat = RunningStat(mean=100.0, variance=10.0, n=0)
    baseline = Baseline(
        speech_rate_wpm=stat,
        pause_ratio=stat,
        turn_length_words=stat,
        lexical_diversity=stat,
        samples=5,
        is_warm=False,
        warmup_sessions=14
    )

    assert not baseline.is_warm

    watcher = Watcher(baseline=baseline, lang="ru")
    turns = [Turn(speaker="user", text="Привет", start_ms=0, end_ms=500)]
    feats = AudioFeatures(speech_rate_wpm=60.0)

    signals = watcher.analyze(turns, feats)
    assert len(signals) == 1
    # Invariant: when is_warm is False, temporal signal level MUST NOT exceed 'low'
    assert signals[0].level == "low"

    # Simulate warmup completion
    for _ in range(10):
        baseline.update({})

    assert baseline.is_warm
    signals_warm = watcher.analyze(turns, feats)
    assert signals_warm[0].level == "medium"
