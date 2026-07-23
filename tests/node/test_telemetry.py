import pytest
from node.telemetry import LocalTelemetry


def test_telemetry_zero_text_content_leak():
    telemetry = LocalTelemetry()

    record = telemetry.record_metrics(
        latency_p50=14.8,
        latency_p95=21.5,
        signal_count=2,
        hcr=0.45
    )

    # Acceptance criteria: telemetry contains operational metrics only, payload_text is strictly None
    assert record.payload_text is None
    assert record.latency_p50_ms == 14.8
    assert record.signal_count == 2
