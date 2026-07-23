"""Local telemetry engine recording operational metrics without content."""

from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class TelemetryRecord:
    latency_p50_ms: float
    latency_p95_ms: float
    signal_count: int
    human_contact_rate: float
    payload_text: Optional[str] = None


class LocalTelemetry:
    """Records local operational metrics ensuring zero text leakage to telemetry (PRIVACY.md / T-061)."""

    def record_metrics(self, latency_p50: float, latency_p95: float, signal_count: int, hcr: float) -> TelemetryRecord:
        record = TelemetryRecord(
            latency_p50_ms=latency_p50,
            latency_p95_ms=latency_p95,
            signal_count=signal_count,
            human_contact_rate=hcr,
            payload_text=None
        )
        return record
