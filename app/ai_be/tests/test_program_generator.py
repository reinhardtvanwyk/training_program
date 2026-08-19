from src.agent.program_generator import generate_program
from src.model import ClientProfile, ProgramType


def test_generate_program_asks_for_missing_fields():
    profile = ClientProfile(name="Alex")
    result = generate_program(profile, context="")
    assert "need a few more details" in result
    assert "program_type" in result
