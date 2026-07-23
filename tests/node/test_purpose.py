from pathlib import Path
import pytest
from node.purpose import PurposeEngine


def test_purpose_engine_specific_recommendation():
    root_dir = Path(__file__).resolve().parents[2]
    opp_file = root_dir / "data" / "opportunities.yaml"
    assert opp_file.exists()

    engine = PurposeEngine(opportunities_file=opp_file)
    profile_competencies = ["учитель русского языка", "40 лет стажа", "педагогика"]

    suggestion = engine.suggest_purpose(competencies=profile_competencies)

    # Acceptance criteria: profile 'учитель русского языка, 40 лет стажа' gives specific action, not generic phrase
    assert suggestion == "Помочь школьнику с проверкой сочинения по русскому языку"
    assert suggestion != "займитесь чем-нибудь"
