import pytest
from node.alerts import AlertManager


def test_alert_privacy_no_transcript_leak():
    alert_mgr = AlertManager()
    sensitive_transcript = "Я упал на кухне и мне очень больно, не могу встать."

    signal = {"kind": "fall_mention", "level": "high", "occurred_at": "2026-07-23T12:00:00Z"}
    alert = alert_mgr.send_alert(signal=signal, transcript=sensitive_transcript)

    # Acceptance criteria: transcript NEVER appears in alert body
    assert sensitive_transcript not in alert.body
    assert "упал" not in alert.body
    assert "больно" not in alert.body
    assert "Зафиксирован сигнал fall_mention" in alert.body
