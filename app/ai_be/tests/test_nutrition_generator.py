from src.agent.nutrition_generator import generate_nutrition_plan
from src.model import ClientProfile, ProgramType


def test_generate_nutrition_plan_asks_for_missing_fields():
    profile = ClientProfile(name="Alex")
    result = generate_nutrition_plan(profile, context="")
    assert "need a few more details" in result
    assert "height_cm" in result
    assert "weight_kg" in result
    assert "planned_intensity" in result
