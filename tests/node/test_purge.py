import pytest
from node.memory.db import DatabaseManager


def test_purge_all_data_zero_rows_remaining(tmp_path):
    db_file = tmp_path / "purge_test.db"
    db = DatabaseManager(db_path=db_file)

    # Populate DB with test data
    db.set_profile(name="Мария Ивановна", phone="+37100000000")
    db.add_episode(summary="Обсуждали внуков")
    db.add_commitment(text="Позвонить сестре")

    assert db.get_profile() is not None
    assert len(db.get_episodes()) == 1
    assert len(db.get_open_commitments()) == 1

    # Perform full purge
    db.purge_all_data()

    # Acceptance criteria: zero content rows remain in DB after deletion
    assert db.get_profile() is None
    assert len(db.get_episodes()) == 0
    assert len(db.get_open_commitments()) == 0
