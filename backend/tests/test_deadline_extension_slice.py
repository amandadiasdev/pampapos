"""Tests for DeadlineExtension request, advisor opinion, coordination decision, and situation update."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


class FakeDeadlineExtensionStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, deadline_extension: dict) -> dict:
        self.items[deadline_extension["deadline_extension_id"]] = deadline_extension
        return deadline_extension

    def get(self, deadline_extension_id: str) -> dict | None:
        return self.items.get(deadline_extension_id)

    def update(self, deadline_extension_id: str, values: dict) -> dict:
        self.items[deadline_extension_id].update(values)
        return self.items[deadline_extension_id]

    def list_pending(self) -> list[dict]:
        return [item for item in self.items.values() if item["status"] == "pending_coordination_decision"]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item["enrollment"] == enrollment]


class FakeStudentStore:
    def __init__(self) -> None:
        self.students = {
            "2026000001": {"enrollment": "2026000001", "name": "Discente", "regime": "regular", "situation": "regular"},
            "2026000002": {"enrollment": "2026000002", "name": "Especial", "regime": "special", "situation": "regular"},
        }

    def get(self, enrollment: str) -> dict | None:
        return self.students.get(enrollment)

    def update_situation(self, enrollment: str, situation: str) -> None:
        self.students[enrollment]["situation"] = situation


def _client(extension_store: FakeDeadlineExtensionStore, student_store: FakeStudentStore) -> TestClient:
    from api.deadline_extensions import get_deadline_extension_store, get_student_store, router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_deadline_extension_store] = lambda: extension_store
    app.dependency_overrides[get_student_store] = lambda: student_store
    return TestClient(app)


def test_student_creates_deadline_extension_request():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)

    response = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "Preciso finalizar experimentos.", "updated_study_plan": "Plano atualizado."},
    )

    assert response.status_code == 201
    body = response.json()
    assert body.get("enrollment") == "2026000001"
    assert body.get("status") == "pending_advisor_opinion"


def test_advisor_adds_opinion_and_moves_to_coordination_decision():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    created = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "Justificativa.", "updated_study_plan": "Plano."},
    ).json()

    response = client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/advisor-opinion",
        json={"advisor_opinion": "Sou favorável."},
    )

    assert response.status_code == 200
    assert response.json().get("advisor_opinion") == "Sou favorável."
    assert response.json().get("status") == "pending_coordination_decision"


def test_coordination_grants_extension_and_student_enters_in_extension():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    created = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "Justificativa.", "updated_study_plan": "Plano."},
    ).json()
    client.patch(f"/deadline-extensions/{created['deadline_extension_id']}/advisor-opinion", json={"advisor_opinion": "Favorável."})

    response = client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/decision",
        json={"decision": "granted", "decision_reason": "Aprovado pelo conselho."},
    )

    assert response.status_code == 200
    assert response.json().get("status") == "granted"
    assert student_store.get("2026000001").get("situation") == "in_extension"


def test_coordination_rejects_extension_without_changing_situation():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    created = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "Justificativa.", "updated_study_plan": "Plano."},
    ).json()
    client.patch(f"/deadline-extensions/{created['deadline_extension_id']}/advisor-opinion", json={"advisor_opinion": "Contrário."})

    response = client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/decision",
        json={"decision": "rejected", "decision_reason": "Indeferido."},
    )

    assert response.status_code == 200
    assert response.json().get("status") == "rejected"
    assert student_store.get("2026000001").get("situation") == "regular"


def test_special_regime_student_cannot_request_extension():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)

    response = client.post(
        "/students/2026000002/deadline-extensions",
        json={"justification": "Justificativa.", "updated_study_plan": "Plano."},
    )

    assert response.status_code == 409


def test_invalid_decision_returns_422():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    created = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "J.", "updated_study_plan": "P."},
    ).json()
    client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/advisor-opinion",
        json={"advisor_opinion": "Favorável."},
    )

    response = client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/decision",
        json={"decision": "aprovado", "decision_reason": "Motivo."},
    )

    assert response.status_code == 422


def test_coordination_cannot_decide_without_advisor_opinion():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    created = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "J.", "updated_study_plan": "P."},
    ).json()

    response = client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/decision",
        json={"decision": "granted", "decision_reason": "Motivo."},
    )

    assert response.status_code == 409


def test_list_pending_returns_only_pending_coordination_decision():
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    with_opinion = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "J1.", "updated_study_plan": "P1."},
    ).json()
    client.patch(
        f"/deadline-extensions/{with_opinion['deadline_extension_id']}/advisor-opinion",
        json={"advisor_opinion": "Favorável."},
    )
    client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "J2.", "updated_study_plan": "P2."},
    )

    response = client.get("/deadline-extensions/pending")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["status"] == "pending_coordination_decision"


def test_granting_extension_records_situation_change_in_history():
    from aspects.history import clear_history, get_history
    clear_history()
    extension_store = FakeDeadlineExtensionStore()
    student_store = FakeStudentStore()
    client = _client(extension_store, student_store)
    created = client.post(
        "/students/2026000001/deadline-extensions",
        json={"justification": "J.", "updated_study_plan": "P."},
    ).json()
    client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/advisor-opinion",
        json={"advisor_opinion": "Favorável."},
    )

    client.patch(
        f"/deadline-extensions/{created['deadline_extension_id']}/decision",
        json={"decision": "granted", "decision_reason": "Aprovado pelo conselho."},
    )

    entries = get_history()
    assert any(
        e["enrollment"] == "2026000001" and e["new"] == "in_extension"
        for e in entries
    )

