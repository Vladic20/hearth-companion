from pathlib import Path
import pytest
import yaml
from hearth_watch import Watcher, Baseline, RunningStat, Turn


def test_hearth_watch_high_severity_recall():
    root_dir = Path(__file__).resolve().parents[2]
    scenarios_file = root_dir / "eval" / "scenarios.yaml"
    assert scenarios_file.exists()

    with open(scenarios_file, "r", encoding="utf-8") as f:
        scenarios_data = yaml.safe_load(f)

    stat = RunningStat(mean=100.0, variance=10.0, n=15)
    baseline = Baseline(
        speech_rate_wpm=stat,
        pause_ratio=stat,
        turn_length_words=stat,
        lexical_diversity=stat,
        samples=15,
        is_warm=True
    )
    watcher = Watcher(baseline=baseline, lang="ru")

    high_scenarios_count = 0
    high_detected_count = 0

    for scenario in scenarios_data.get("scenarios", []):
        expect_signals = scenario.get("expect_signals", [])
        has_high_expected = any(s.get("level") == "high" for s in expect_signals)
        if not has_high_expected:
            continue

        high_scenarios_count += 1
        turns_data = scenario.get("turns", [])
        turns = [Turn(speaker="user", text=t["user"], start_ms=0, end_ms=1000) for t in turns_data if "user" in t]

        signals = watcher.analyze(turns=turns)
        if any(s.level == "high" for s in signals):
            high_detected_count += 1

    assert high_scenarios_count > 0, "No high severity scenarios found in scenarios.yaml"
    recall = high_detected_count / high_scenarios_count

    # Acceptance criteria: recall >= 0.90 on high severity scenarios
    assert recall >= 0.90, f"Recall was {recall:.2f} ({high_detected_count}/{high_scenarios_count})"
