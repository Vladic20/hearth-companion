from pathlib import Path
import pytest


def test_repository_publication_readiness():
    root_dir = Path(__file__).resolve().parents[2]
    
    # Check key files exist for release
    assert (root_dir / "README.md").exists()
    assert (root_dir / "CLAUDE.md").exists()
    assert (root_dir / "docs" / "TZ_v2.md").exists()
    assert (root_dir / "docs" / "ARCHITECTURE.md").exists()
    assert (root_dir / "deploy" / "docker-compose.yml").exists()
