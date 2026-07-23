import pytest
from node.memory.db import DatabaseManager


def test_database_manager_crud(tmp_path):
    db_file = tmp_path / "hearth_test.db"
    db = DatabaseManager(db_path=db_file)

    # 1. Profile test
    db.set_profile(name="Мария Петровна", phone="+37100000000", birth_year=1950)
    profile = db.get_profile()
    assert profile is not None
    assert profile["name"] == "Мария Петровна"
    assert profile["birth_year"] == 1950

    # 2. Episode test
    ep_id = db.add_episode(summary="Обсуждали внуков и рецепт супа", topics='["family", "cooking"]')
    assert ep_id > 0
    episodes = db.get_episodes()
    assert len(episodes) == 1
    assert episodes[0]["summary"] == "Обсуждали внуков и рецепт супа"

    # 3. Commitment test
    comm_id = db.add_commitment(text="Позвонить сестре завтра", kind="user_promised")
    assert comm_id > 0
    commitments = db.get_open_commitments()
    assert len(commitments) == 1
    assert commitments[0]["text"] == "Позвонить сестре завтра"
    assert commitments[0]["status"] == "open"
