"""Commitments manager always pulling open commitments regardless of embedding relevance."""

from typing import List, Dict, Any
from node.memory.db import DatabaseManager


class CommitmentManager:
    """Manages commitments table, pulled unconditionally into prompt context."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def add_commitment(self, text: str, kind: str = "user_promised") -> int:
        return self.db.add_commitment(text=text, kind=kind)

    def get_always_pulled_commitments(self) -> List[Dict[str, Any]]:
        """Pull open commitments unconditionally."""
        return self.db.get_open_commitments()

    def format_commitments_for_prompt(self) -> str:
        open_items = self.get_always_pulled_commitments()
        if not open_items:
            return "Нет активных обязательств."
        return "\n".join(f"- {c['text']}" for c in open_items)
