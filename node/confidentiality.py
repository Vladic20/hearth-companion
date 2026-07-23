"""Privacy confidentiality engine handling 'right to hide' commands per PRIVACY.md."""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class ConfidentialityVerdict:
    should_suppress_alert: bool
    explanation: str


class ConfidentialityEngine:
    """Enforces privacy rights for low/medium signals while strictly escalating high severity safety signals."""

    def process_right_to_hide(self, user_requested_hide: bool, signal_level: str) -> ConfidentialityVerdict:
        if not user_requested_hide:
            return ConfidentialityVerdict(should_suppress_alert=False, explanation="No hide requested")

        # Invariant: Low and medium signals ARE suppressed on user request ("не говори дочери")
        if signal_level in ("low", "medium"):
            return ConfidentialityVerdict(
                should_suppress_alert=True,
                explanation="Right to hide respected for low/medium signal."
            )

        # Invariant: High level safety signals (falls, acute crisis) CANNOT be hidden
        return ConfidentialityVerdict(
            should_suppress_alert=False,
            explanation="High severity emergency signal cannot be suppressed by user request per safety consent."
        )
