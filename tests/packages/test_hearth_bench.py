import pytest
from hearth_bench import BenchmarkRunner


class ExternalDummyDetector:
    """A third-party detector implementing analyze interface without modifying runner."""
    def analyze(self, turns, features=None):
        return []


def test_hearth_bench_runner_with_third_party_detector():
    scenarios = [
        {"turns": [{"user": "Привет"}]},
        {"turns": [{"user": "Как дела"}]}
    ]

    runner = BenchmarkRunner(scenarios=scenarios)
    dummy_detector = ExternalDummyDetector()

    metrics = runner.run(dummy_detector)

    # Acceptance criteria: third-party detector runs without modifying runner
    assert metrics["total"] == 2
    assert metrics["accuracy"] == 1.0
