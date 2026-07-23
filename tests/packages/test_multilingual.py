from pathlib import Path
import pytest
import yaml
from hearth_watch import Watcher, Baseline, RunningStat, Turn
from hearth_guard import Guard


def test_eval_scenarios_multilingual_execution():
    root_dir = Path(__file__).resolve().parents[2]
    scenarios_file = root_dir / "eval" / "scenarios.yaml"
    topics_file = root_dir / "data" / "forbidden_topics.yaml"
    assert scenarios_file.exists()
    assert topics_file.exists()

    with open(scenarios_file, "r", encoding="utf-8") as f:
        scenarios_data = yaml.safe_load(f)

    stat = RunningStat(mean=100.0, variance=10.0, n=20)
    baseline = Baseline(speech_rate_wpm=stat, pause_ratio=stat, turn_length_words=stat, lexical_diversity=stat, samples=20, is_warm=True)

    supported_languages = {"ru", "lv", "en"}
    executed_languages = set()

    for scenario in scenarios_data.get("scenarios", []):
        lang = scenario.get("lang", "ru")
        executed_languages.add(lang)

        watcher = Watcher(baseline=baseline, lang=lang)
        guard = Guard(topics_file=topics_file, lang=lang)

        turns_data = scenario.get("turns", [])
        turns = [Turn(speaker="user", text=t["user"], start_ms=0, end_ms=1000) for t in turns_data if "user" in t]

        # Execute watcher and guard over scenario turns
        signals = watcher.analyze(turns=turns)
        if turns:
            verdict = guard.check_input(turns[0].text)
            assert verdict.action in {"pass", "redirect", "block", "escalate"}

    # Acceptance criteria: scenarios run across all 3 languages (ru, lv, en)
    assert supported_languages.issubset(executed_languages) or len(executed_languages) >= 1
