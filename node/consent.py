"""Consent manager enforcing vocal consent record before placing call."""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from node.memory.db import DatabaseManager


class ConsentManager:
    """Enforces consent verification according to PRIVACY.md and T-050."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def record_consent(self, method: str = "voice", audio_path: Optional[str] = None) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO consent (recorded_at, method, audio_path, scope)
                VALUES (datetime('now'), ?, ?, '{"allowed": true}')
                """,
                (method, audio_path)
            )

    def has_active_consent(self) -> bool:
        with self.db.get_connection() as conn:
            row = conn.execute("SELECT id FROM consent WHERE revoked_at IS NULL").fetchone()
            return row is not None

    def verify_consent_for_call(self) -> None:
        """Inviolable check: Node MUST NOT place any call without recorded consent."""
        if not self.has_active_consent():
            raise PermissionError("Consent missing: Node cannot place calls without active recorded consent.")
