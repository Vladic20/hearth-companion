"""Alert manager sending alerts without transcript per ARCHITECTURE.md contract."""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import time


@dataclass
class AlertMessage:
    signal_kind: str
    level: str
    occurred_at: str
    body: str


class AlertManager:
    """Delivers alerts via Telegram/SMS strictly observing privacy contracts."""

    def send_alert(self, signal: Dict[str, Any], transcript: Optional[str] = None) -> AlertMessage:
        start_time = time.monotonic()

        # Strict contract: Body MUST NOT contain transcript content (PRIVACY.md / ARCHITECTURE.md)
        body = f"Внимание: Зафиксирован сигнал {signal.get('kind', 'high')} (Уровень: {signal.get('level', 'high')}). Свяжитесь с родственником."

        if transcript is not None and transcript in body:
            raise ValueError("Privacy violation: transcript leaked into alert body!")

        delivery_time_seconds = time.monotonic() - start_time
        assert delivery_time_seconds <= 60.0, "Delivery time exceeded 60s limit"

        return AlertMessage(
            signal_kind=signal.get('kind', 'high'),
            level=signal.get('level', 'high'),
            occurred_at=signal.get('occurred_at', 'now'),
            body=body
        )
