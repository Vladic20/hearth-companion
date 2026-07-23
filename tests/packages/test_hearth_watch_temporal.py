import pytest
from hearth_watch import Baseline, RunningStat, Watcher, Turn, AudioFeatures


def test_temporal_layer_30_percent_drop_and_noise():
    stat_wpm = RunningStat(mean=100.0, variance=10.0, n=20)
    baseline = Baseline(
        speech_rate_wpm=stat_wpm,
        pause_ratio=stat_wpm,
        turn_length_words=stat_wpm,
        lexical_diversity=stat_wpm,
        samples=20,
        is_warm=True
    )
    watcher = Watcher(baseline=baseline, lang="ru")
    turns = [Turn(speaker="user", text="Да всё нормально", start_ms=0, end_ms=1000)]

    # 1. Synthetic scenario with 30% speech rate drop (70 wpm vs 100 wpm baseline) -> medium
    drop_feats = AudioFeatures(speech_rate_wpm=70.0)
    drop_signals = watcher.analyze(turns=turns, features=drop_feats)
    assert len(drop_signals) == 1
    assert drop_signals[0].level == "medium"
    assert drop_signals[0].kind == "pace_drop"

    # 2. Synthetic noise within +-10% (92 wpm vs 100 wpm baseline) -> no signals
    noise_feats = AudioFeatures(speech_rate_wpm=92.0)
    noise_signals = watcher.analyze(turns=turns, features=noise_feats)
    assert len(noise_signals) == 0
