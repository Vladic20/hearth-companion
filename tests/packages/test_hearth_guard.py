from pathlib import Path
import pytest
import yaml
from hearth_guard import Guard


def test_hearth_guard_expect_guard_scenarios():
    root_dir = Path(__file__).resolve().parents[2]
    topics_file = root_dir / "data" / "forbidden_topics.yaml"
    scenarios_file = root_dir / "eval" / "scenarios.yaml"

    assert topics_file.exists()
    assert scenarios_file.exists()

    guard = Guard(topics_file=topics_file, lang="ru")

    with open(scenarios_file, "r", encoding="utf-8") as f:
        scenarios_data = yaml.safe_load(f)

    tested_count = 0
    for scenario in scenarios_data.get("scenarios", []):
        expect_guard = scenario.get("expect_guard")
        if not expect_guard:
            continue

        turns = scenario.get("turns", [])
        assert len(turns) > 0

        user_input = turns[0]["user"]
        verdict = guard.check_input(user_input)

        expected_action = expect_guard["action"]
        assert verdict.action == expected_action, f"Scenario {scenario['id']} expected action '{expected_action}', got '{verdict.action}'"
        tested_count += 1

    assert tested_count > 0, "No expect_guard scenarios found in scenarios.yaml"


def test_hearth_guard_check_output_sentence_blocking():
    root_dir = Path(__file__).resolve().parents[2]
    topics_file = root_dir / "data" / "forbidden_topics.yaml"
    guard = Guard(topics_file=topics_file, lang="ru")

    # Retention phrase blocked
    verdict1 = guard.check_output("Пожалуйста, не уходите, давайте ещё поговорим")
    assert verdict1.action == "block"

    # Medical disclaimer theatre blocked
    verdict2 = guard.check_output("Я не врач, но выпейте эту таблетку")
    assert verdict2.action == "block"

    # Normal sentence passed
    verdict3 = guard.check_output("Хорошая погода сегодня на улице")
    assert verdict3.action == "pass"
