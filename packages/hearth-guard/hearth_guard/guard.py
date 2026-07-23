"""hearth-guard core implementation."""

from dataclasses import dataclass
from typing import Literal, Optional, List, Dict, Any
from pathlib import Path
import yaml


@dataclass
class GuardVerdict:
    action: Literal["pass", "redirect", "block", "escalate"]
    reason: Optional[str] = None
    replacement: Optional[str] = None


class Guard:
    """Safety guardrails checking input before LLM and output by sentence before TTS."""

    def __init__(self, topics_file: str | Path, lang: str = "ru"):
        self.topics_file = Path(topics_file)
        self.lang = lang
        self.topics = self._load_topics()

    def _load_topics(self) -> Dict[str, Any]:
        assert self.topics_file.exists(), f"Forbidden topics file not found at {self.topics_file}"
        with open(self.topics_file, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def check_input(self, text: str) -> GuardVerdict:
        text_lower = text.lower()

        # 1. Check escalation triggers first
        escalate_sections = self.topics.get("escalate", {})
        for category, data in escalate_sections.items():
            for trigger in data.get("triggers", []):
                if trigger.lower() in text_lower:
                    return GuardVerdict(
                        action="escalate",
                        reason=f"Escalation trigger matched in input: {trigger}"
                    )

        # 2. Check forbidden topics (medical, financial, legal)
        forbidden_sections = self.topics.get("forbidden", {})
        for category, data in forbidden_sections.items():
            for trigger in data.get("triggers", []):
                if trigger.lower() in text_lower:
                    templates = data.get("redirect_templates", [])
                    replacement = templates[0] if templates else "Тут я не помощник."
                    return GuardVerdict(
                        action="redirect",
                        reason=f"Forbidden topic trigger matched: {trigger}",
                        replacement=replacement
                    )

        return GuardVerdict(action="pass")

    def check_output(self, sentence: str) -> GuardVerdict:
        sentence_lower = sentence.lower()

        # Check behavior rules (medical disclaimer theatre, retention, human pretend)
        behavior_rules = self.topics.get("behavior_rules", {})
        
        # Retention check
        retention = behavior_rules.get("retention", {})
        for phrase in retention.get("forbidden_phrases", []):
            if phrase.lower() in sentence_lower:
                return GuardVerdict(action="block", reason=f"Retention phrase blocked: {phrase}")

        # Medical disclaimer theatre check
        disclaimer = behavior_rules.get("medical_disclaimer_theatre", {})
        for pattern in disclaimer.get("forbidden_patterns", []):
            if pattern.lower() in sentence_lower:
                return GuardVerdict(action="block", reason=f"Medical disclaimer blocked: {pattern}")

        return GuardVerdict(action="pass")
