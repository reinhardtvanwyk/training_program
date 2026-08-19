import pytest
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_generate_program_reports_missing_fields(client):
    response = client.post("/generate-program", json={"name": "Alex"})
    assert response.status_code == 200
    assert "need a few more details" in response.json()["program"]


def test_generate_nutrition_plan_accepts_imperial_units(client):
    """Imperial input should be converted to metric before the missing-field
    check runs, so height/weight shouldn't show up as missing even though
    height_cm/weight_kg weren't provided directly."""
    response = client.post(
        "/generate-nutrition-plan",
        json={
            "height_ft": 5,
            "height_in": 10,
            "weight_lb": 180,
            "planned_intensity": "moderate",
        },
    )
    assert response.status_code == 200
    message = response.json()["nutrition_plan"]
    assert "need a few more details" in message
    assert "height_cm" not in message
    assert "weight_kg" not in message
    assert "program_type" in message
