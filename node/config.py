"""Config loader and validation for Hearth node."""

from pathlib import Path
from typing import Any, Dict
import yaml


class ConfigError(Exception):
    """Configuration error with clear user-facing message."""
    pass


def load_config(config_path: str | Path) -> Dict[str, Any]:
    """Load and validate config.yaml."""
    path = Path(config_path)
    if not path.exists():
        raise ConfigError(f"Config file does not exist: {path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConfigError(f"Failed to parse YAML in {path}: {e}")

    if not isinstance(data, dict):
        raise ConfigError(f"Invalid config structure in {path}: expected a dictionary/mapping")

    validate_config(data, root_dir=path.parent)
    return data


def validate_config(data: Dict[str, Any], root_dir: Path) -> None:
    """Validate configuration fields and invariants."""
    # 1. Version check
    if data.get("version") != 1:
        raise ConfigError(f"Unsupported config version: {data.get('version')}. Expected version: 1")

    # 2. Hardware Profile
    profile = data.get("profile")
    if profile not in ("minimal", "target"):
        raise ConfigError(f"Invalid hardware profile '{profile}'. Allowed values: 'minimal', 'target'")

    # 3. User section
    user = data.get("user")
    if not isinstance(user, dict) or not user.get("name") or not user.get("phone"):
        raise ConfigError("Config section 'user' must be a dictionary containing 'name' and 'phone'")

    # 4. Invariants check: Watch escalation
    watch = data.get("watch", {})
    escalation = watch.get("escalation", {})
    if escalation.get("acoustic_alone_can_high") is True:
        raise ConfigError("Invariant violation: 'watch.escalation.acoustic_alone_can_high' MUST be false (ADR-004)")

    # 5. Check referenced files if path provided
    rules_file = watch.get("rules_file")
    if rules_file:
        rules_path = root_dir / rules_file
        if not rules_path.exists():
            raise ConfigError(f"Watch rules file specified in config does not exist: {rules_path}")

    guard = data.get("guard", {})
    topics_file = guard.get("topics_file")
    if topics_file:
        topics_path = root_dir / topics_file
        if not topics_path.exists():
            raise ConfigError(f"Forbidden topics file specified in config does not exist: {topics_path}")

    # 6. Cloud adapter check (ADR-002 / PRIVACY.md)
    llm = data.get("llm", {})
    cloud_adapter = llm.get("cloud_adapter", {})
    if cloud_adapter.get("enabled") is True and cloud_adapter.get("user_informed") is not True:
        raise ConfigError("Privacy violation: 'llm.cloud_adapter.enabled' is true but 'user_informed' is false")
