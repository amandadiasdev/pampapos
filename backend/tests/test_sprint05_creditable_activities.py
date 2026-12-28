"""Tests creditable activity eligibility, scoring, credits, and checklist output."""

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.validation import get_validation_store
from api.program_config import get_program_config
from api.students import get_checklist_store, get_requirement_store, get_student_store
from data.program_config import DEFAULT_PROGRAM_CONFIG

class FakeValidationStoreForSprint05:
    def __init__(self):
        self.activities = {
            "activity-1": {
                "activity_id": "activity-1",
                "student_id": "student-1",
                "type": "publication",
                "title": "Ineligible Activity",
                "year": 2026,
                "proof_path": "",  # Missing proof
                "observation": "",
                "assessments": {},
                "status": "pending",
            },
            "production-1": {
                "activity_id": "production-1",
                "student_id": "student-1",
                "type": "publication",
                "title": "Scorable Production",
                "year": 2026,
                "proof_path": "proof.pdf",
                "observation": "",
                "assessments": {"qualis": "A4"},
                "status": "pending",
            }
        }

    def get_activity(self, activity_id: str) -> dict:
        if activity_id not in self.activities:
            raise ValueError(f"Atividade '{activity_id}' não encontrada.")
        return self.activities[activity_id]

class FakeChecklistStoreForSprint05:
    def get_student_data(self, enrollment: str) -> dict:
        return {
            "enrollment": enrollment,
            "name": "Student One",
            "regime": "regular",
            "entry_semester": "2026-1",
            "situation": "regular",
            "total_credits": 0,
            "min_credits_from_courses": 0,
            "credits_per_group": {},
        }

class FakeRequirementStoreForSprint05:
    def list(self, include_inactive: bool = False) -> list[dict]:
        return [
            {
                "requirement_id": "req-1",
                "normative_instruction_id": "ni-1",
                "normative_instruction_code": "IN II",
                "requirement_type": "minimum_total_credits",
                "parameters": {"minimum": 24},
                "applies_to_events": ["conclusion"],
                "applies_to_regimes": ["regular"],
                "effective_from_semester": "2026-1",
                "active": True,
            }
        ]

@pytest.fixture
def client():
    app.dependency_overrides[get_validation_store] = lambda: FakeValidationStoreForSprint05()
    app.dependency_overrides[get_program_config] = lambda: DEFAULT_PROGRAM_CONFIG
    app.dependency_overrides[get_checklist_store] = lambda: FakeChecklistStoreForSprint05()
    app.dependency_overrides[get_requirement_store] = lambda: FakeRequirementStoreForSprint05()
    
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_creditable_activity_preview_explains_ineligible_activity(client):
    response = client.get(
        "/creditable-activities/activity-1/eligibility-preview",
        headers={"X-Role": "coordination"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["is_eligible"] is False
    assert any(condition["code"] == "missing_proof" for condition in payload["conditions"])


def test_production_score_uses_configured_relevance(client):
    response = client.get(
        "/productions/production-1/score-preview",
        headers={"X-Role": "coordination"},
    )

    assert response.status_code == 200
    assert response.json()["score"] > 0
    assert response.json()["source"] == "engine"


def test_checklist_item_contains_human_text_and_normative_origin(client):
    response = client.get(
        "/students/student-1/checklist?event=conclusion",
        headers={"X-Role": "student", "X-Actor-Id": "student-1"},
    )

    assert response.status_code == 200
    item = response.json()["items"][0]
    assert item["title"]
    assert item["normative_origin"]
    assert item["action"]
