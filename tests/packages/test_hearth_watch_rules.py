from pathlib import Path
import pytest
from hearth_watch import Baseline, RunningStat, Watcher, Turn, AudioFeatures, WatchRules, WatchRulesError


def test_acoustic_alone_never_gives_high_invariant():
    stat = RunningStat(mean=100.0, variance=10.0, n=20)
    baseline = Baseline(
        speech_rate_wpm=stat,
        pause_ratio=stat,
        turn_length_words=stat,
        lexical_diversity=stat,
        samples=20,
        is_warm=True
    )

    watcher = Watcher(baseline=baseline, lang="ru")
    turns = [Turn(speaker="user", text="Да всё в порядке", start_ms=0, end_ms=1000)]
    acoustic_feats = AudioFeatures(voice_tremor=0.95, voice_fatigue=0.90)

    signals = watcher.analyze(turns=turns, features=acoustic_feats)

    # Acceptance criteria: single acoustic signal NEVER yields 'high'
    assert len(signals) == 1
    assert signals[0].source == "acoustic"
    assert signals[0].level != "high"
    assert signals[0].level == "medium"


def test_watch_rules_invariant_validation(tmp_path):
    bad_rules = tmp_path / "bad_rules.yaml"
    bad_rules.write_text("""
invariants:
  acoustic_alone_can_high: true
  require_two_independent_for_high: true
""", encoding="utf-8")

    with pytest.raises(WatchRulesError) as exc_info:
        WatchRules.load(bad_rules)

    assert "acoustic_alone_can_high" in str(exc_info.value)
