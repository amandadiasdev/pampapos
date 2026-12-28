"""Tests for adjustable program configuration storage and API."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.program_config import get_program_config_store, router
from data.program_config import DEFAULT_PROGRAM_CONFIG, ProgramConfigStore


def test_program_config_store_returns_default_values() -> None:
    store = ProgramConfigStore()
    config = store.get()
    assert config.get("min_total") == 24
    assert config.get("min_from_courses") == 12
    assert config.get("min_per_group") == {"I": 4, "II": 4}
    assert config.get("qualis_levels") == ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]
    assert config.get("qualifying_qualis") == ["A1", "A2", "A3", "A4"]
    assert config.get("research_lines") == [
        "Engenharia de Software Aplicada",
        "Metodologias e Tecnologias para Engenharia de Software",
    ]
    instructions = config.get("normative_instructions")
    assert isinstance(instructions, list)
    assert instructions[0].get("code") == "IN II"
    assert config.get("teaching_internship_credits") == {"min": 1, "max": 4}
    assert config.get("production_credit_limits", {}).get("max_total") == 12
    assert config.get("defense_requirements", {}).get("min_doctors") == 3
    assert config.get("progress_seminar", {}).get("hours_per_credit") == 15
    assert config.get("student_regimes", {}).get("special", {}).get("requires_advisor") is False
    assert config.get("faculty_accreditation", {}).get("best_outputs_count") == 4
    assert config.get("scholarship_committee", {}).get("min_members") == 3


def test_program_config_store_saves_overrides() -> None:
    store = ProgramConfigStore()
    saved_config = store.save(config={"min_total": 30})
    assert saved_config.get("min_total") == 30
    assert store.get().get("min_total") == 30


def test_program_config_api_updates_config() -> None:
    store = ProgramConfigStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_program_config_store] = lambda: store
    client = TestClient(app)
    response = client.put("/program-config", json={**DEFAULT_PROGRAM_CONFIG, "min_from_courses": 18})
    assert response.status_code == 200
    assert response.json().get("min_from_courses") == 18
