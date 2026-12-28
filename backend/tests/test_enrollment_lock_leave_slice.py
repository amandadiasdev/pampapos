"""Tests for EnrollmentLock and Leave request and decision flows."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


class FakeEnrollmentLockStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, enrollment_lock: dict) -> dict:
        self.items[enrollment_lock["enrollment_lock_id"]] = enrollment_lock
        return enrollment_lock

    def get(self, enrollment_lock_id: str) -> dict | None:
        return self.items.get(enrollment_lock_id)

    def update(self, enrollment_lock_id: str, values: dict) -> dict:
        self.items[enrollment_lock_id].update(values)
        return self.items[enrollment_lock_id]

    def list_pending(self) -> list[dict]:
        return [item for item in self.items.values() if item["status"] == "pending_coordination_decision"]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item["enrollment"] == enrollment]


class FakeLeaveStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, leave: dict) -> dict:
        self.items[leave["leave_id"]] = leave
        return leave

    def get(self, leave_id: str) -> dict | None:
        return self.items.get(leave_id)

    def update(self, leave_id: str, values: dict) -> dict:
        self.items[leave_id].update(values)
        return self.items[leave_id]

    def list_pending(self) -> list[dict]:
        return [item for item in self.items.values() if item["status"] == "pending_coordination_decision"]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item["enrollment"] == enrollment]


class FakeStudentStore:
    def __init__(self) -> None:
        self.students = {
            "2026000001": {"enrollment": "2026000001", "name": "Discente", "regime": "regular"},
            "2026000002": {"enrollment": "2026000002", "name": "Especial", "regime": "special"},
        }

    def get(self, enrollment: str) -> dict | None:
        return self.students.get(enrollment)


def _lock_client(lock_store: FakeEnrollmentLockStore, student_store: FakeStudentStore) -> TestClient:
    from api.enrollment_locks import get_enrollment_lock_store, get_student_store, router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_enrollment_lock_store] = lambda: lock_store
    app.dependency_overrides[get_student_store] = lambda: student_store
    return TestClient(app)


def _leave_client(leave_store: FakeLeaveStore, student_store: FakeStudentStore) -> TestClient:
    from api.leaves import get_leave_store, get_student_store, router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_leave_store] = lambda: leave_store
    app.dependency_overrides[get_student_store] = lambda: student_store
    return TestClient(app)


def test_student_creates_enrollment_lock_request():
    client = _lock_client(FakeEnrollmentLockStore(), FakeStudentStore())

    response = client.post(
        "/students/2026000001/enrollment-locks",
        json={"justification": "Motivo pessoal.", "start_date": "2026-08-01", "end_date": "2026-12-01"},
    )

    assert response.status_code == 201
    assert response.json().get("status") == "pending_coordination_decision"
    assert response.json().get("enrollment") == "2026000001"


def test_coordination_grants_enrollment_lock():
    client = _lock_client(FakeEnrollmentLockStore(), FakeStudentStore())
    created = client.post(
        "/students/2026000001/enrollment-locks",
        json={"justification": "Motivo pessoal.", "start_date": "2026-08-01", "end_date": "2026-12-01"},
    ).json()

    response = client.patch(
        f"/enrollment-locks/{created['enrollment_lock_id']}/decision",
        json={"decision": "granted", "decision_reason": "Aprovado."},
    )

    assert response.status_code == 200
    assert response.json().get("status") == "granted"
    assert response.json().get("decision_reason") == "Aprovado."


def test_special_regime_student_cannot_request_enrollment_lock():
    client = _lock_client(FakeEnrollmentLockStore(), FakeStudentStore())

    response = client.post(
        "/students/2026000002/enrollment-locks",
        json={"justification": "Motivo pessoal.", "start_date": "2026-08-01", "end_date": "2026-12-01"},
    )

    assert response.status_code == 409


def test_enrollment_lock_end_date_before_start_date_returns_422():
    client = _lock_client(FakeEnrollmentLockStore(), FakeStudentStore())

    response = client.post(
        "/students/2026000001/enrollment-locks",
        json={"justification": "Motivo pessoal.", "start_date": "2026-12-01", "end_date": "2026-08-01"},
    )

    assert response.status_code == 422


def test_list_pending_enrollment_locks_returns_only_pending_requests():
    client = _lock_client(FakeEnrollmentLockStore(), FakeStudentStore())
    pending = client.post(
        "/students/2026000001/enrollment-locks",
        json={"justification": "Motivo pessoal.", "start_date": "2026-08-01", "end_date": "2026-12-01"},
    ).json()
    decided = client.post(
        "/students/2026000001/enrollment-locks",
        json={"justification": "Outro motivo.", "start_date": "2027-01-01", "end_date": "2027-02-01"},
    ).json()
    client.patch(
        f"/enrollment-locks/{decided['enrollment_lock_id']}/decision",
        json={"decision": "rejected", "decision_reason": "Indeferido."},
    )

    response = client.get("/enrollment-locks/pending")

    assert response.status_code == 200
    assert [item["enrollment_lock_id"] for item in response.json()] == [pending["enrollment_lock_id"]]


def test_student_creates_leave_request():
    client = _leave_client(FakeLeaveStore(), FakeStudentStore())

    response = client.post(
        "/students/2026000001/leaves",
        json={"justification": "Licença saúde.", "start_date": "2026-08-01", "end_date": "2026-08-31"},
    )

    assert response.status_code == 201
    assert response.json().get("status") == "pending_coordination_decision"


def test_coordination_grants_leave_without_counting_deadline():
    client = _leave_client(FakeLeaveStore(), FakeStudentStore())
    created = client.post(
        "/students/2026000001/leaves",
        json={"justification": "Licença saúde.", "start_date": "2026-08-01", "end_date": "2026-08-31"},
    ).json()

    response = client.patch(
        f"/leaves/{created['leave_id']}/decision",
        json={"decision": "granted", "counts_against_deadline": False, "decision_reason": "Aprovado."},
    )

    assert response.status_code == 200
    assert response.json().get("status") == "granted"
    assert response.json().get("counts_against_deadline") is False
    assert response.json().get("discountable_days") == 31


def test_special_regime_student_cannot_request_leave():
    client = _leave_client(FakeLeaveStore(), FakeStudentStore())

    response = client.post(
        "/students/2026000002/leaves",
        json={"justification": "Licença saúde.", "start_date": "2026-08-01", "end_date": "2026-08-31"},
    )

    assert response.status_code == 409


def test_granted_leave_that_counts_against_deadline_discounts_zero_days():
    from domain.leave import discountable_leave_days

    leave = {
        "status": "granted",
        "start_date": "2026-08-01",
        "end_date": "2026-08-31",
        "counts_against_deadline": True,
    }

    assert discountable_leave_days(leave=leave) == 0


def test_rejected_leave_discounts_zero_days():
    from domain.leave import discountable_leave_days

    leave = {
        "status": "rejected",
        "start_date": "2026-08-01",
        "end_date": "2026-08-31",
        "counts_against_deadline": False,
    }

    assert discountable_leave_days(leave=leave) == 0
