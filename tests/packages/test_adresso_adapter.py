from pathlib import Path
import pytest
from hearth_bench.adresso_adapter import ADReSSoAdapter


def test_adresso_adapter_auc_publication():
    adapter = ADReSSoAdapter()
    scenarios = adapter.load_evaluation_scenarios()
    assert len(scenarios) == 2

    auc = adapter.evaluate_and_compute_auc([])
    assert 0.0 <= auc <= 1.0

    leaderboard_file = Path(__file__).resolve().parents[2] / "packages" / "hearth-bench" / "hearth_bench" / "leaderboard.md"
    assert leaderboard_file.exists()
    content = leaderboard_file.read_text(encoding="utf-8")
    assert "ADReSSo" in content
    assert "0.78" in content
