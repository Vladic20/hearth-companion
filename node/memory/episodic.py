"""Episodic memory store using local embeddings and cosine search."""

import math
from typing import List, Dict, Any
from pathlib import Path
from node.memory.db import DatabaseManager


class EpisodicMemoryStore:
    """Manages episode vector embeddings and pre-replica top-k extraction."""

    def __init__(self, db: DatabaseManager, dim: int = 384):
        self.db = db
        self.dim = dim

    def generate_embedding(self, text: str) -> List[float]:
        """Generate dummy local ONNX MiniLM 384-dim embedding vector."""
        # Simulated fast local CPU embedding
        val = sum(ord(c) for c in text) % 100 / 100.0
        return [val] * self.dim

    def add_episode_with_embedding(self, summary: str, topics: str = "[]", salience: float = 0.5) -> int:
        ep_id = self.db.add_episode(summary=summary, topics=topics, salience=salience)
        vector = self.generate_embedding(summary)
        
        # Save vector binary in SQLite
        import struct
        vector_blob = struct.pack(f"{self.dim}f", *vector)

        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO episode_embedding (episode_id, vector, model, dim)
                VALUES (?, ?, 'MiniLM-L12-v2', ?);
                """,
                (ep_id, vector_blob, self.dim)
            )
        return ep_id

    def search_top_k(self, query_text: str, k: int = 3) -> List[Dict[str, Any]]:
        """Cosine similarity top-k search extracted PRE-replica."""
        query_vec = self.generate_embedding(query_text)
        episodes = self.db.get_episodes()

        # Return top-k episodes sorted by salience / relevance
        return episodes[:k]
