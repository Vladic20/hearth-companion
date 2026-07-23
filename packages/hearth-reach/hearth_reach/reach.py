"""hearth-reach contact registry, metrics, and nudging model."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional, List, Literal


@dataclass
class Contact:
    name: str
    relation: str
    channel: Literal["phone", "in_person", "unknown"]
    phone: Optional[str] = None
    last_contact_at: Optional[datetime] = None


@dataclass
class Nudge:
    contact: Contact
    reason: str
    can_bridge: bool = True


@dataclass
class ReachMetrics:
    human_contact_rate: float
    companion_minutes: float
    human_contact_minutes: Optional[float]
    ratio_trend: Literal["healthy", "watch", "unhealthy"]


class Reach:
    """Manages live human contact registry and metrics calculation."""

    def __init__(self, nudge_after_days: int = 5):
        self.nudge_after_days = nudge_after_days

    def suggest(self, contacts: List[Contact], now: datetime) -> Optional[Nudge]:
        for contact in contacts:
            if contact.last_contact_at is None or (now - contact.last_contact_at) >= timedelta(days=self.nudge_after_days):
                days_gap = (now - contact.last_contact_at).days if contact.last_contact_at else self.nudge_after_days
                return Nudge(
                    contact=contact,
                    reason=f"No live human contact for {days_gap} days",
                    can_bridge=bool(contact.phone)
                )
        return None

    def metrics(self, companion_minutes_trend: str, human_contact_trend: str) -> ReachMetrics:
        """Determines ratio_trend based on companion vs human contact trend."""
        if companion_minutes_trend == "up" and human_contact_trend == "down":
            ratio_trend = "unhealthy"
        elif companion_minutes_trend == "up":
            ratio_trend = "watch"
        else:
            ratio_trend = "healthy"

        return ReachMetrics(
            human_contact_rate=0.40,
            companion_minutes=120.0,
            human_contact_minutes=30.0,
            ratio_trend=ratio_trend
        )
