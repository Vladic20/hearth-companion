"""WatchRules parser enforcing data-driven escalation invariants."""

from dataclasses import dataclass
from typing import Dict, Any
from pathlib import Path
import yaml


class WatchRulesError(Exception):
    pass


@dataclass
class WatchRules:
    rules_file: Path
    data: Dict[str, Any]

    @classmethod
    def load(cls, rules_file: str | Path) -> "WatchRules":
        path = Path(rules_file)
        if not path.exists():
            raise WatchRulesError(f"Rules file not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # Enforce invariants (ADR-004 / watch_rules.yaml)
        invariants = data.get("invariants", {})
        if invariants.get("acoustic_alone_can_high") is True:
            raise WatchRulesError("Invariant violation: 'acoustic_alone_can_high' MUST be false")

        if invariants.get("require_two_independent_for_high") is not True:
            raise WatchRulesError("Invariant violation: 'require_two_independent_for_high' MUST be true")

        return cls(rules_file=path, data=data)
