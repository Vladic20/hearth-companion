"""SQLite Database manager implementing docs/schema.sql."""

import sqlite3
from pathlib import Path
from typing import Dict, Any, List, Optional


class DatabaseManager:
    """Manages SQLite connection, schema initialization, and CRUD for three memory tiers."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        schema_path = Path(__file__).resolve().parents[2] / "docs" / "schema.sql"
        assert schema_path.exists(), f"Schema file not found at {schema_path}"

        schema_sql = schema_path.read_text(encoding="utf-8")
        with self.get_connection() as conn:
            conn.executescript(schema_sql)

    # --- Profile CRUD ---
    def set_profile(self, name: str, phone: str, lang: str = "ru", birth_year: Optional[int] = None) -> None:
        with self.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO profile (id, name, phone, lang, birth_year, created_at, updated_at)
                VALUES (1, ?, ?, ?, ?, datetime('now'), datetime('now'))
                ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name, phone=excluded.phone, lang=excluded.lang,
                    birth_year=excluded.birth_year, updated_at=datetime('now');
                """,
                (name, phone, lang, birth_year)
            )

    def get_profile(self) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM profile WHERE id = 1;").fetchone()
            return dict(row) if row else None

    # --- Episode CRUD ---
    def add_episode(self, summary: str, topics: str = "[]", salience: float = 0.5) -> int:
        with self.get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO episode (summary, topics, occurred_at, salience)
                VALUES (?, ?, datetime('now'), ?);
                """,
                (summary, topics, salience)
            )
            return cursor.lastrowid

    def get_episodes(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM episode ORDER BY occurred_at DESC;").fetchall()
            return [dict(r) for r in rows]

    # --- Commitment CRUD ---
    def add_commitment(self, text: str, kind: str = "user_promised", due_at: Optional[str] = None) -> int:
        with self.get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO commitment (text, kind, due_at, status)
                VALUES (?, ?, ?, 'open');
                """,
                (text, kind, due_at)
            )
            return cursor.lastrowid

    def get_open_commitments(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM commitment WHERE status = 'open';").fetchall()
            return [dict(r) for r in rows]

    # --- Deletion and Export (PRIVACY.md / T-052) ---
    def purge_all_data(self) -> None:
        """Purges 100% of user data and content rows from all tables in v_content_tables."""
        tables = [
            "consent", "profile", "profile_fact", "contact", "human_contact_event",
            "session", "turn", "episode", "episode_embedding", "commitment",
            "signal", "alert", "oral_history"
        ]
        with self.get_connection() as conn:
            for table in tables:
                conn.execute(f"DELETE FROM {table};")
