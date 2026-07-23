"""Orchestrator enforcing conversation rules such as preventing 3 consecutive questions."""

from typing import List, Dict, Any


class Orchestrator:
    """Session orchestrator managing context, guard calls, and turn control rules."""

    def __init__(self):
        self.question_count = 0

    def process_turn(self, companion_response: str) -> str:
        """Enforces no 3 questions in a row rule. Interjects observation after 2 questions."""
        is_question = companion_response.strip().endswith("?")

        if is_question:
            self.question_count += 1
            if self.question_count >= 3:
                # Interject statement from memory/observation to break question spree
                self.question_count = 0
                return "Понимаю вас. Погода сегодня приличная, можно на прогулку выйти."
        else:
            self.question_count = 0

        return companion_response
