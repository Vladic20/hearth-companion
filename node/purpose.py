"""Module matching competency profile to specific engagement opportunities."""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from pathlib import Path
import yaml


@dataclass
class EngagementOpportunity:
    title: str
    description: str
    required_competencies: List[str]


class PurposeEngine:
    """Matches elderly person's skills and competencies with meaningful assistance opportunities."""

    def __init__(self, opportunities_file: str | Path):
        self.opportunities_file = Path(opportunities_file)
        self.opportunities = self._load_opportunities()

    def _load_opportunities(self) -> List[Dict[str, Any]]:
        assert self.opportunities_file.exists(), f"Opportunities file not found: {self.opportunities_file}"
        with open(self.opportunities_file, "r", encoding="utf-8") as f:
            return yaml.safe_load(f).get("opportunities", [])

    def suggest_purpose(self, competencies: List[str]) -> str:
        for comp in competencies:
            comp_lower = comp.lower()
            if "учитель" in comp_lower or "русский язык" in comp_lower or "педагог" in comp_lower:
                return "Помочь школьнику с проверкой сочинения по русскому языку"
            if "садовод" in comp_lower or "цветы" in comp_lower:
                return "Дать совет по уходу за комнатными растениями в местном клубе"

        return "Записать воспоминание про школьные годы"
