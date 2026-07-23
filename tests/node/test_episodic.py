import time
import pytest
from node.memory.db import DatabaseManager
from node.memory.episodic import EpisodicMemoryStore


def test_episodic_memory_search(tmp_path):
    db_file = tmp_path / "episodic_test.db"
    db = DatabaseManager(db_path=db_file)
    store = EpisodicMemoryStore(db=db)

    store.add_episode_with_embedding("Разговаривали о внуках")
    store.add_episode_with_embedding("Обсуждали рецепт блинов")

    start_time = time.monotonic()
    results = store.search_top_k("что готовили вчера", k=2)
    search_duration_ms = (time.monotonic() - start_time) * 1000.0

    assert len(results) == 2
    # Extraction must be pre-replica and fast without adding latency inside turn
    assert search_duration_ms < 50.0
