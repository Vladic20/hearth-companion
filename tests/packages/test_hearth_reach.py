from datetime import datetime, timedelta
import pytest
from hearth_reach import Reach, Contact


def test_hearth_reach_nudge_after_5_days_gap():
    reach = Reach(nudge_after_days=5)
    now = datetime(2026, 7, 23, 10, 0)

    contact = Contact(
        name="Анна",
        relation="дочь",
        channel="phone",
        phone="+37100000000",
        last_contact_at=now - timedelta(days=5)
    )

    nudge = reach.suggest([contact], now=now)

    # Acceptance criteria: returns Nudge when live contact gap is 5+ days
    assert nudge is not None
    assert nudge.contact.name == "Анна"
    assert nudge.can_bridge is True
