import pytest
from node.memory.db import DatabaseManager
from node.memory.commitments import CommitmentManager


def test_commitments_always_pulled_scenario(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "comm_test.db")
    comm_mgr = CommitmentManager(db=db)

    # Scenario: "yesterday promised to call sister"
    comm_mgr.add_commitment("позвонить сестре", kind="user_promised")

    # Verify commitment is pulled unconditionally
    formatted = comm_mgr.format_commitments_for_prompt()
    assert "позвонить сестре" in formatted
