"""Tests dashboards, alerts, reports, and demo-readiness behavior."""

import pytest
from fastapi.testclient import TestClient
from api.main import app
from api.students import get_student_store
from api.dashboards import get_dashboard_student_store
from api.validation import get_validation_store


class FakeStudentStore:
    def __init__(self, students):
        self.students = {s["enrollment"]: s for s in students}

    def get(self, student_id):
        return self.students.get(student_id)

    def list_all(self):
        return list(self.students.values())

    def list_milestones_for(self, enrollment):
        return []


class FakeValidationStore:
    def list_pending(self):
        return []


FAKE_STUDENTS = [
    {"enrollment": "student-1", "regime": "regular", "situation": "regular", "name": "Regular Student", "advisor_id": "", "co_advisor_ids": []},
    {"enrollment": "student-in-ext", "regime": "regular", "situation": "in_extension", "name": "At Risk Student", "advisor_id": "advisor-1", "co_advisor_ids": []},
    {"enrollment": "special-student-1", "regime": "special", "situation": "regular", "name": "Special Student", "advisor_id": "", "co_advisor_ids": []},
]


@pytest.fixture
def client():
    fake_store = FakeStudentStore(FAKE_STUDENTS)
    app.dependency_overrides[get_student_store] = lambda: fake_store
    app.dependency_overrides[get_dashboard_student_store] = lambda: fake_store
    app.dependency_overrides[get_validation_store] = lambda: FakeValidationStore()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_deadline_alerts_exist_for_student_in_extension(client):
    """A student with 'in_extension' situation must receive an alert."""
    response = client.get(
        "/dashboard/student/student-in-ext",
        headers={"X-Role": "student", "X-Actor-Id": "student-in-ext"},
    )
    assert response.status_code == 200
    alerts = response.json()["alerts"]
    assert any(alert["type"] == "upcoming_deadline" for alert in alerts)


def test_no_deadline_alert_for_student_with_qualification_approved(client):
    """A student with qualification approved and regular situation must NOT receive an alert."""
    # Inject a student with qualification milestone approved in the fake store
    class FakeStudentStoreQualified(FakeStudentStore):
        def list_milestones_for(self, enrollment):
            if enrollment == "student-1":
                return [{"kind": "qualification", "status": "approved", "enrollment": enrollment}]
            return []

    fake_store = FakeStudentStoreQualified(FAKE_STUDENTS)
    app.dependency_overrides[get_student_store] = lambda: fake_store
    app.dependency_overrides[get_dashboard_student_store] = lambda: fake_store

    client2 = TestClient(app)
    response = client2.get(
        "/dashboard/student/student-1",
        headers={"X-Role": "student", "X-Actor-Id": "student-1"},
    )
    assert response.status_code == 200
    alerts = response.json()["alerts"]
    assert all(alert["type"] != "upcoming_deadline" for alert in alerts)


def test_coordination_dashboard_contains_program_indicators(client):
    response = client.get("/dashboard/coordination", headers={"X-Role": "coordination"})

    assert response.status_code == 200
    payload = response.json()
    indicators = payload.get("indicators", {})
    assert "students_by_situation" in indicators
    assert "pending_validations" in indicators
    assert "pending_examinations" in indicators
    assert "reports" in indicators
    assert indicators["students_by_situation"]["regular"] == 2
    assert indicators["students_by_advisor"]["advisor-1"] == 1
    assert indicators["at_risk_students"] == 1
    assert {report["code"] for report in indicators["reports"]} == {
        "students_by_situation",
        "students_by_advisor",
        "at_risk_students",
    }


def test_special_student_does_not_receive_regular_student_flows(client):
    response = client.get(
        "/dashboard/student/special-student-1",
        headers={"X-Role": "student", "X-Actor-Id": "special-student-1"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["regime"] == "special"
    assert payload["work_plan"] is None
    assert payload["deadline_extension"] is None


def test_student_in_extension_alert_has_target_url(client):
    """Alert for in_extension student must link to the student's own examinations page."""
    response = client.get(
        "/dashboard/student/student-in-ext",
        headers={"X-Role": "student", "X-Actor-Id": "student-in-ext"},
    )
    alerts = response.json()["alerts"]
    deadline_alerts = [a for a in alerts if a["type"] == "upcoming_deadline"]
    assert len(deadline_alerts) >= 1
    assert "examinations" in deadline_alerts[0]["target_url"]
