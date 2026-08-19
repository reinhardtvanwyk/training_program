from src.model import (
    ClientProfile,
    ProgramType,
    get_missing_fields,
    get_missing_nutrition_fields,
)


def test_get_missing_fields_reports_all_when_empty():
    profile = ClientProfile()
    missing = get_missing_fields(profile)
    assert set(missing) == {
        "program_type",
        "goal_date",
        "experience_level",
        "weekly_hours",
    }


def test_get_missing_fields_empty_when_complete():
    profile = ClientProfile(
        program_type=ProgramType.RUNNING,
        goal_date="2025-10-01",
        experience_level="Intermediate",
        weekly_hours=6.0,
    )
    assert get_missing_fields(profile) == []


def test_get_missing_nutrition_fields_reports_all_when_empty():
    profile = ClientProfile()
    missing = get_missing_nutrition_fields(profile)
    assert set(missing) == {
        "program_type",
        "height_cm",
        "weight_kg",
        "planned_intensity",
    }


def test_get_missing_nutrition_fields_empty_when_complete():
    profile = ClientProfile(
        program_type=ProgramType.TRIATHLON,
        height_cm=178.0,
        weight_kg=72.0,
        planned_intensity="high",
    )
    assert get_missing_nutrition_fields(profile) == []
