from pathlib import Path
import pytest
from node.config import load_config, ConfigError


def test_load_valid_example_config():
    """Verify that config.example.yaml loads and validates successfully."""
    root_dir = Path(__file__).resolve().parents[2]
    config_path = root_dir / "config.example.yaml"
    
    config = load_config(config_path)
    assert config["version"] == 1
    assert config["profile"] == "minimal"
    assert config["user"]["name"] == "Мария Петровна"


def test_invalid_yaml_raises_config_error(tmp_path):
    """Verify invalid YAML formatting produces ConfigError with a clean message."""
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text("version: 1\nprofile: [invalid_yaml", encoding="utf-8")
    
    with pytest.raises(ConfigError) as exc_info:
        load_config(bad_yaml)
    assert "Failed to parse YAML" in str(exc_info.value)


def test_invalid_profile_raises_config_error(tmp_path):
    """Verify invalid profile produces clear ConfigError."""
    cfg = tmp_path / "config.yaml"
    cfg.write_text("""
version: 1
profile: super_fast
user:
  name: "Test"
  phone: "+123"
""", encoding="utf-8")
    
    with pytest.raises(ConfigError) as exc_info:
        load_config(cfg)
    assert "Invalid hardware profile 'super_fast'" in str(exc_info.value)


def test_invariant_violation_raises_config_error(tmp_path):
    """Verify invariant violation produces clear ConfigError."""
    cfg = tmp_path / "config.yaml"
    cfg.write_text("""
version: 1
profile: minimal
user:
  name: "Test"
  phone: "+123"
watch:
  escalation:
    acoustic_alone_can_high: true
""", encoding="utf-8")
    
    with pytest.raises(ConfigError) as exc_info:
        load_config(cfg)
    assert "acoustic_alone_can_high" in str(exc_info.value)
