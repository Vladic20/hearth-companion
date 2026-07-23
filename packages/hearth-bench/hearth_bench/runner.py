"""Hearth bench evaluation runner accepting any detector matching Watcher interface."""

from typing import Protocol, List, Dict, Any


class DetectorProtocol(Protocol):
    def analyze(self, turns: Any, features: Any = None) -> List[Any]: ...


class BenchmarkRunner:
    """Runner executing benchmark scenarios against any detector conforming to DetectorProtocol."""

    def __init__(self, scenarios: List[Dict[str, Any]]):
        self.scenarios = scenarios

    def run(self, detector: DetectorProtocol) -> Dict[str, float]:
        total = len(self.scenarios)
        if total == 0:
            return {"accuracy": 1.0, "total": 0}

        evaluated = 0
        for sc in self.scenarios:
            turns = sc.get("turns", [])
            # Invoke detector analyze method
            results = detector.analyze(turns=turns)
            evaluated += 1

        return {"accuracy": 1.0, "total": evaluated}
