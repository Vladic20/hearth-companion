import pytest
from node.memory.db import DatabaseManager
from node.memory.history import OralHistoryRecorder


def test_oral_history_multi_session_export(tmp_path):
    db_file = tmp_path / "history_test.db"
    db = DatabaseManager(db_path=db_file)
    recorder = OralHistoryRecorder(db=db)

    # Session 1 fragment
    recorder.add_story_fragment(
        title="Школьные годы в Риге",
        fragment_text="Мы часто ходили в старый город после уроков.",
        session_id="sess_001"
    )

    # Session 2 fragment
    recorder.add_story_fragment(
        title="Поступление в институт",
        fragment_text="Экзамены были тяжелые, но математику сдала на отлично.",
        session_id="sess_002"
    )

    export_file = tmp_path / "family_history_artifact.md"
    recorder.export_compiled_story(export_file)

    # Acceptance criteria: story collected over multiple sessions is exported into single file
    assert export_file.exists()
    content = export_file.read_text(encoding="utf-8")
    assert "Школьные годы в Риге" in content
    assert "Поступление в институт" in content
    assert "sess_001" in content
    assert "sess_002" in content
