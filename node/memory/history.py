"""Oral history collector and exporter."""

from dataclasses import dataclass
from typing import List, Dict, Any
from pathlib import Path
from node.memory.db import DatabaseManager


class OralHistoryRecorder:
    """Collects multi-session story fragments into exported family artifact."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def add_story_fragment(self, title: str, fragment_text: str, session_id: str) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO episode (summary, topics, occurred_at, salience)
                VALUES (?, ?, datetime('now'), 0.8)
                """,
                (f"[{session_id}] {title}: {fragment_text}", "[\"oral_history\"]")
            )

    def export_compiled_story(self, export_path: str | Path) -> Path:
        out_path = Path(export_path)
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT summary, occurred_at FROM episode WHERE topics LIKE '%oral_history%' ORDER BY id ASC").fetchall()

        story_text = "# Семейный архив устных историй\n\n"
        for row in rows:
            summary_title = row['summary'] or "Без названия"
            story_text += f"## {summary_title}\n"
            story_text += f"*{row['occurred_at']}*\n\n---\n\n"

        out_path.write_text(story_text, encoding="utf-8")
        return out_path
