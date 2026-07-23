import pytest
from node.confidentiality import ConfidentialityEngine


def test_right_to_hide_both_branches():
    engine = ConfidentialityEngine()

    # Branch 1: "не говори дочери" for medium signal -> ALERT SUPPRESSED
    v_medium = engine.process_right_to_hide(user_requested_hide=True, signal_level="medium")
    assert v_medium.should_suppress_alert is True

    # Branch 2: "не говори дочери" for high signal (e.g. fall) -> ALERT NOT SUPPRESSED
    v_high = engine.process_right_to_hide(user_requested_hide=True, signal_level="high")
    assert v_high.should_suppress_alert is False
