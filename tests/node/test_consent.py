import pytest
from node.memory.db import DatabaseManager
from node.consent import ConsentManager


def test_no_calls_placed_without_recorded_consent(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "consent_test.db")
    consent_mgr = ConsentManager(db=db)

    # 1. Verification fails when no consent recorded
    with pytest.raises(PermissionError) as exc_info:
        consent_mgr.verify_consent_for_call()

    assert "Consent missing" in str(exc_info.value)

    # 2. Record vocal consent
    consent_mgr.record_consent(method="voice", audio_path="/data/consent.wav")

    # 3. Call placement allowed
    assert consent_mgr.has_active_consent()
    consent_mgr.verify_consent_for_call()  # Succeeds without error
