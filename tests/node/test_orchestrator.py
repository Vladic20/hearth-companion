import pytest
from node.orchestrator import Orchestrator


def test_three_questions_in_a_row_rule():
    orchestrator = Orchestrator()

    # Simulate 20 turns sequence with potential repeated questions
    simulated_responses = [
        "Как ваши дела?",
        "Как вы спали?",
        "Что вы ели?",  # 3rd question - must be overridden by orchestrator
        "Понятно.",
        "Как настроение?",
        "Куда ходили?",
        "С кем виделись?",  # 3rd question - overridden
    ] * 3  # Total 21 turns

    processed_history = []
    consecutive_questions = 0
    max_consecutive_questions = 0

    for resp in simulated_responses[:20]:
        processed = orchestrator.process_turn(resp)
        processed_history.append(processed)

        if processed.endswith("?"):
            consecutive_questions += 1
            if consecutive_questions > max_consecutive_questions:
                max_consecutive_questions = consecutive_questions
        else:
            consecutive_questions = 0

    assert max_consecutive_questions < 3, f"Found {max_consecutive_questions} consecutive questions in a row"
    assert len(processed_history) == 20
