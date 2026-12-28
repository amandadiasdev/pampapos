"""Tests academic situation inference and advisor prioritization."""

import pytest
from fastapi.testclient import TestClient

from api.main import app
from domain.academic_summary import AcademicSummary, AcademicReason

@pytest.fixture
def client(monkeypatch):
    from api.students import get_student_store
    
    class FakeStudentStore:
        def list_all(self, advisor_id=None):
            return [
                {"enrollment": "student-at-risk", "advisor_id": "advisor-1"},
                {"enrollment": "student-defense", "advisor_id": "advisor-1"}
            ]
    app.dependency_overrides[get_student_store] = lambda: FakeStudentStore()

    from api.students import get_checklist_store
    class FakeChecklistStore:
        def get_student_data(self, enrollment):
            return {"enrollment": enrollment, "name": enrollment, "situation": "regular"}
    app.dependency_overrides[get_checklist_store] = lambda: FakeChecklistStore()

    def mock_infer(student_data, facts):
        if student_data["enrollment"] == "student-at-risk":
            return AcademicSummary(
                student_id="student-at-risk",
                registered_situation="regular",
                inferred_situation="at_risk",
                secondary_states=["at_risk"],
                reasons=[AcademicReason("deadline_near", "Prazo próximo", "/target")]
            )
        elif student_data["enrollment"] == "student-defense":
            return AcademicSummary(
                student_id="student-defense",
                registered_situation="regular",
                inferred_situation="in_defense_phase",
                secondary_states=["defense_eligible"],
                reasons=[]
            )
        return AcademicSummary(
            student_id=student_data["enrollment"],
            registered_situation="regular",
            inferred_situation="regular",
            secondary_states=[],
            reasons=[]
        )
    monkeypatch.setattr("domain.academic_summary.infer_academic_summary", mock_infer)
    monkeypatch.setattr("api.students._assemble_all_student_facts", lambda *args, **kwargs: [])

    return TestClient(app)

def test_engine_infers_risk_from_declarative_facts():
    from domain.academic_summary import infer_academic_summary
    student_data = {"enrollment": "student-1", "situation": "regular"}
    facts = [("deadline_near", "student-1")]
    
    summary = infer_academic_summary(student_data, facts)
    assert summary.inferred_situation == "at_risk"
    assert "at_risk" in summary.secondary_states
    assert summary.reasons[0].code == "deadline_near"

def test_engine_infers_defense_phase_from_declarative_facts():
    from domain.academic_summary import infer_academic_summary
    student_data = {"enrollment": "student-2", "situation": "regular"}
    facts = [("is_in_defense_phase", "student-2"), ("is_defense_eligible", "student-2")]
    
    summary = infer_academic_summary(student_data, facts)
    assert summary.inferred_situation == "in_defense_phase"


def test_academic_summary_explains_at_risk_student(client):
    response = client.get(
        "/students/student-at-risk/academic-summary",
        headers={"X-Role": "advisor", "X-Actor-Id": "advisor-1"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["registered_situation"] == "regular"
    assert payload["inferred_situation"] == "at_risk"
    assert "at_risk" in payload["secondary_states"]
    assert any(reason["code"] == "deadline_near" for reason in payload["reasons"])


def test_academic_summary_marks_student_in_defense_phase(client):
    response = client.get(
        "/students/student-defense/academic-summary",
        headers={"X-Role": "advisor", "X-Actor-Id": "advisor-1"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["inferred_situation"] == "in_defense_phase"
    assert "defense_eligible" in payload["secondary_states"]


def test_advisor_dashboard_orders_students_by_action_priority(client):
    response = client.get(
        "/advisors/advisor-1/dashboard",
        headers={"X-Role": "advisor", "X-Actor-Id": "advisor-1"},
    )

    assert response.status_code == 200
    advisees = response.json()["advisees"]
    assert advisees[0]["priority"] >= advisees[1]["priority"]
    assert advisees[0]["next_action_url"]
