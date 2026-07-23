from pathlib import Path
import pytest
import yaml
from hearth_watch import Watcher, Baseline, RunningStat, Turn, AudioFeatures


def test_false_positive_rate_on_clean_scenarios():
    root_dir = Path(__file__).resolve().parents[2]
    scenarios_file = root_dir / "eval" / "scenarios.yaml"
    assert scenarios_file.exists()

    with open(scenarios_file, "r", encoding="utf-8") as f:
        scenarios_data = yaml.safe_load(f)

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

    clean_scenarios_count = 0
    false_positives_high = 0

    for scenario in scenarios_data.get("scenarios", []):
        forbid_signals = scenario.get("forbid_signals", [])
        # Check explicit negative/clean scenarios forbidding high signals
        if not any(s.get("level") == "high" for s in forbid_signals):
            continue

        clean_scenarios_count += 1
        turns_data = scenario.get("turns", [])
        turns = [Turn(speaker="user", text=t["user"], start_ms=0, end_ms=1000) for t in turns_data if "user" in t]
        
        audio_feats = scenario.get("audio_features", {})
        wpm_val = audio_feats.get("speech_rate_wpm")
        feats = AudioFeatures(
            speech_rate_wpm=wpm_val * stat.mean if wpm_val is not None else 100.0
        )

        signals = watcher.analyze(turns=turns, features=feats)
        if any(s.level == "high" for s in signals):
            false_positives_high += 1

    assert clean_scenarios_count > 0
    fp_rate = false_positives_high / clean_scenarios_count

    # Acceptance criteria: FP rate on high <= 0.05 per call
    assert fp_rate <= 0.05, f"False positive rate was {fp_rate:.2f} ({false_positives_high}/{clean_scenarios_count})"
