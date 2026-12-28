"""Tests for student registration, situation rules, history aspect, and API endpoints."""

import pytest

from fastapi.testclient import TestClient

from aspects import config
from aspects.history import clear_history, get_history
from aspects.context import set_current_actor
from engine.query import query
from knowledge.situation_rules import SITUATION_RULES, assemble_situation_facts
from domain.student import Student, change_situation, register_student


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REGULAR_CONFIG = {
    "allowed_situations": ["regular", "in_extension", "concluded", "dismissed"]
}
SPECIAL_CONFIG = {
    "allowed_situations": ["regular", "concluded", "dismissed"]
}


class FakeStudentStore:
    """In-memory store used in API tests."""

    def __init__(self, students: list[dict] | None = None) -> None:
        self._students: dict[str, dict] = {s["enrollment"]: s for s in (students or [])}
        self.updates: list[dict] = []

    def save(self, student: dict) -> None:
        self._students[student["enrollment"]] = student

    def get(self, enrollment: str) -> dict | None:
        return self._students.get(enrollment)

    def list_all(self, advisor_id: str | None = None) -> list[dict]:
        if advisor_id is None:
            return list(self._students.values())
        return [student for student in self._students.values() if student.get("advisor_id") == advisor_id]

    def update_situation(self, enrollment: str, situation: str) -> None:
        self.updates.append({"enrollment": enrollment, "situation": situation})
        if enrollment in self._students:
            self._students[enrollment]["situation"] = situation


@pytest.fixture(autouse=True)
def reset_aspect_state():
    config.enable_all()
    clear_history()
    yield
    config.enable_all()
    clear_history()


# ---------------------------------------------------------------------------
# Rule tests: situation_allowed
# ---------------------------------------------------------------------------

def test_in_extension_is_allowed_for_regular_regime():
    facts = assemble_situation_facts(regime="regular", program_config=REGULAR_CONFIG)
    result = query("situation_allowed", facts, SITUATION_RULES, {"?situation": "in_extension"})
    assert result.get("verdict") is True
    assert result.get("conditions").get("regime_allows") is True


def test_in_extension_is_blocked_for_special_regime():
    facts = assemble_situation_facts(regime="special", program_config=SPECIAL_CONFIG)
    result = query("situation_allowed", facts, SITUATION_RULES, {"?situation": "in_extension"})
    assert result.get("verdict") is False
    assert result.get("conditions").get("regime_allows") is False


def test_concluded_is_allowed_for_special_regime():
    facts = assemble_situation_facts(regime="special", program_config=SPECIAL_CONFIG)
    result = query("situation_allowed", facts, SITUATION_RULES, {"?situation": "concluded"})
    assert result.get("verdict") is True


def test_dismissed_is_allowed_for_regular_regime():
    facts = assemble_situation_facts(regime="regular", program_config=REGULAR_CONFIG)
    result = query("situation_allowed", facts, SITUATION_RULES, {"?situation": "dismissed"})
    assert result.get("verdict") is True


def test_assemble_facts_emits_regime_allows_for_each_permitted_situation():
    facts = assemble_situation_facts(regime="special", program_config=SPECIAL_CONFIG)
    assert ("regime_allows", "regular") in facts
    assert ("regime_allows", "concluded") in facts
    assert ("regime_allows", "dismissed") in facts
    assert ("regime_allows", "in_extension") not in facts


# ---------------------------------------------------------------------------
# Domain tests: register_student and change_situation
# ---------------------------------------------------------------------------

def test_register_student_returns_student_with_regular_situation():
    student = register_student(
        enrollment="2026000001",
        name="Tauani Souza",
        regime="regular",
        advisor_id="orientador-1",
    )
    assert isinstance(student, Student)
    assert student.enrollment == "2026000001"
    assert student.situation == "regular"


def test_register_student_stores_optional_advisor_id():
    student = register_student(
        enrollment="2026000001",
        name="Tauani Souza",
        regime="regular",
        advisor_id="orientador-1",
    )
    assert student.advisor_id == "orientador-1"


def test_change_situation_updates_situation_field():
    student = register_student(
        enrollment="2026000001",
        name="Tauani Souza",
        regime="regular",
        advisor_id="orientador-1",
    )
    updated = change_situation(student=student, new_situation="in_extension", program_config=REGULAR_CONFIG)
    assert updated.situation == "in_extension"


def test_change_situation_raises_for_forbidden_regime_combination():
    student = register_student(
        enrollment="2026000002",
        name="Izabel Lima",
        regime="special",
        advisor_id="orientador-1",
    )
    with pytest.raises(ValueError) as error:
        change_situation(student=student, new_situation="in_extension", program_config=SPECIAL_CONFIG)
    assert "in_extension" in str(error.value)


# ---------------------------------------------------------------------------
# Aspect tests: history on / off
# ---------------------------------------------------------------------------

def test_history_records_previous_and_new_situation_on_change():
    student = register_student(
        enrollment="2026000001",
        name="Tauani Souza",
        regime="regular",
        advisor_id="orientador-1",
    )
    change_situation(student=student, new_situation="in_extension", program_config=REGULAR_CONFIG)
    entries = get_history()
    assert len(entries) == 1
    entry = entries[0]
    assert entry.get("enrollment") == "2026000001"
    assert entry.get("previous") == "regular"
    assert entry.get("new") == "in_extension"


def test_disabling_history_leaves_situation_change_intact_and_records_nothing(monkeypatch):
    monkeypatch.setattr("aspects.config.is_enabled", lambda name: False)
    student = register_student(
        enrollment="2026000001",
        name="Tauani Souza",
        regime="regular",
        advisor_id="orientador-1",
    )
    updated = change_situation(student=student, new_situation="concluded", program_config=REGULAR_CONFIG)
    assert updated.situation == "concluded"
    assert get_history() == []


# ---------------------------------------------------------------------------
# API tests
# ---------------------------------------------------------------------------

@pytest.fixture()
def student_client():
    """Returns a factory that builds a TestClient with a FakeStudentStore."""
    from fastapi import FastAPI
    from api.program_config import get_program_config
    from api.students import router, get_student_store
    from data.program_config import DEFAULT_PROGRAM_CONFIG

    def _make_client(students: list[dict] | None = None) -> TestClient:
        fake_store = FakeStudentStore(students=students)
        app = FastAPI()
        app.include_router(router)
        app.dependency_overrides[get_student_store] = lambda: fake_store
        app.dependency_overrides[get_program_config] = lambda: DEFAULT_PROGRAM_CONFIG
        return TestClient(app)

    yield _make_client


def test_post_students_creates_and_returns_student(student_client):
    client = student_client()
    response = client.post(
        "/students",
        json={
            "enrollment": "2026000001",
            "name": "Tauani Souza",
            "regime": "regular",
            "advisor_id": "orientador-1",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body.get("enrollment") == "2026000001"
    assert body.get("situation") == "regular"


def test_get_students_returns_all_registered_students(student_client):
    students = [
        {
            "enrollment": "2026000001",
            "name": "Tauani Souza",
            "regime": "regular",
            "advisor_id": "orientador-1",
            "situation": "regular",
        },
        {
            "enrollment": "2026000002",
            "name": "Izabel Lima",
            "regime": "special",
            "advisor_id": "orientador-2",
            "situation": "regular",
        },
    ]
    client = student_client(students=students)
    response = client.get("/students")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_students_excludes_concluded_by_default(student_client):
    students = [
        {
            "enrollment": "2026000001",
            "name": "Tauani Souza",
            "regime": "regular",
            "advisor_id": "orientador-1",
            "situation": "regular",
        },
        {
            "enrollment": "2026000002",
            "name": "João Lima",
            "regime": "special",
            "advisor_id": "orientador-1",
            "situation": "concluded",
        },
    ]
    client = student_client(students=students)
    response = client.get("/students")
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 1
    assert body[0].get("situation") == "regular"


def test_get_students_includes_concluded_when_explicit(student_client):
    students = [
        {
            "enrollment": "2026000001",
            "name": "Tauani Souza",
            "regime": "regular",
            "advisor_id": "orientador-1",
            "situation": "regular",
        },
        {
            "enrollment": "2026000002",
            "name": "João Lima",
            "regime": "special",
            "advisor_id": "orientador-1",
            "situation": "concluded",
        },
    ]
    client = student_client(students=students)
    response = client.get("/students?include_concluded=true")
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 2
    assert {item.get("situation") for item in body} == {"regular", "concluded"}


def test_get_students_can_filter_by_situation(student_client):
    students = [
        {
            "enrollment": "2026000001",
            "name": "Tauani Souza",
            "regime": "regular",
            "advisor_id": "orientador-1",
            "situation": "regular",
        },
        {
            "enrollment": "2026000002",
            "name": "João Lima",
            "regime": "special",
            "advisor_id": "orientador-1",
            "situation": "concluded",
        },
    ]
    client = student_client(students=students)
    response = client.get("/students?situation=concluded")
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 1
    assert body[0].get("situation") == "concluded"


def test_get_students_for_advisor_lists_only_his_orientandos(student_client):
    students = [
        {"enrollment": "2026000001", "name": "Tauani Souza", "regime": "regular", "advisor_id": "orientador-1", "situation": "regular"},
        {"enrollment": "2026000002", "name": "Izabel Lima", "regime": "special", "advisor_id": "orientador-2", "situation": "regular"},
    ]
    client = student_client(students=students)
    response = client.get(
        "/students",
        headers={"X-Actor-Role": "advisor", "X-Actor-Id": "orientador-1"},
    )
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 1
    assert body[0].get("advisor_id") == "orientador-1"


def test_get_students_for_advisor_uses_explicit_advisor_query(student_client):
    students = [
        {"enrollment": "2026000001", "name": "Tauani Souza", "regime": "regular", "advisor_id": "orientador-1", "situation": "regular"},
        {"enrollment": "2026000002", "name": "Izabel Lima", "regime": "special", "advisor_id": "orientador-2", "situation": "regular"},
    ]
    client = student_client(students=students)
    response = client.get(
        "/students?advisor_id=orientador-2",
        headers={"X-Actor-Role": "advisor", "X-Actor-Id": "orientador-3"},
    )
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 1
    assert body[0].get("advisor_id") == "orientador-2"


def test_coordinator_lists_all_students_even_with_advisor_query(student_client):
    students = [
        {"enrollment": "2026000001", "name": "Tauani Souza", "regime": "regular", "advisor_id": "orientador-1", "situation": "regular"},
        {"enrollment": "2026000002", "name": "Izabel Lima", "regime": "special", "advisor_id": "orientador-2", "situation": "regular"},
    ]
    client = student_client(students=students)
    response = client.get(
        "/students?advisor_id=orientador-1",
        headers={"X-Actor-Role": "coordination"},
    )
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 2


def test_patch_situation_changes_student_situation(student_client):
    students = [
        {
            "enrollment": "2026000001",
            "name": "Tauani Souza",
            "regime": "regular",
            "advisor_id": "orientador-1",
            "situation": "regular",
        }
    ]
    client = student_client(students=students)
    response = client.patch("/students/2026000001/situation", json={"situation": "in_extension"})
    assert response.status_code == 200
    assert response.json().get("situation") == "in_extension"


def test_patch_situation_returns_409_for_forbidden_combination(student_client):
    students = [
        {"enrollment": "2026000002", "name": "Izabel Lima", "regime": "special", "situation": "regular"}
    ]
    client = student_client(students=students)
    response = client.patch("/students/2026000002/situation", json={"situation": "in_extension"})
    assert response.status_code == 409
    assert "in_extension" in response.json().get("detail")


def test_patch_situation_returns_404_for_unknown_enrollment(student_client):
    client = student_client()
    response = client.patch("/students/9999999/situation", json={"situation": "concluded"})
    assert response.status_code == 404
