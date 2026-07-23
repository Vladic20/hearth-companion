import pytest
from hearth_reach import Reach, ReachMetrics


def test_reach_metrics_unhealthy_trend():
    reach = Reach()

    # Scenario: companion minutes going UP while human contacts going DOWN
    metrics: ReachMetrics = reach.metrics(companion_minutes_trend="up", human_contact_trend="down")

    # Acceptance criteria: trend is 'unhealthy'
    assert metrics.ratio_trend == "unhealthy"
