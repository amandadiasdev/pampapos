"""Tests for ProgressUpdate submission, listing, review, and authorization."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


class FakeProgressUpdateStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, progress_update: dict) -> dict:
        self.items[progress_update["progress_update_id"]] = progress_update
        return progress_update

    def get(self, progress_update_id: str) -> dict | None:
        return self.items.get(progress_update_id)

    def list_by_task(self, task_id: str) -> list[dict]:
        return [item for item in self.items.values() if item["task_id"] == task_id]

    def list_by_student(self, student_id: str) -> list[dict]:
        return [item for item in self.items.values() if item["student_id"] == student_id]

    def update_review(self, progress_update_id: str, review_status: str, advisor_note: str, reviewed_at: str) -> dict:
        item = self.items[progress_update_id]
        item["review_status"] = review_status
        item["advisor_note"] = advisor_note
        item["reviewed_at"] = reviewed_at
        return item

    def update_text(self, progress_update_id: str, text: str) -> dict:
        item = self.items[progress_update_id]
        item["text"] = text
        item["review_status"] = "pending_review"
        item["advisor_note"] = ""
        item["reviewed_at"] = None
        return item

    def delete(self, progress_update_id: str) -> bool:
        if progress_update_id not in self.items:
            return False
        del self.items[progress_update_id]
        return True


def _client(store: FakeProgressUpdateStore) -> TestClient:
    from api.progress_updates import get_progress_update_store, router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_progress_update_store] = lambda: store
    return TestClient(app)


def test_student_creates_progress_update_for_task():
    store = FakeProgressUpdateStore()
    client = _client(store)

    response = client.post(
        "/tasks/task-1/progress-updates",
        json={"student_id": "2026000001", "text": "Revisei a introdução."},
    )

    assert response.status_code == 201
    body = response.json()
    assert body.get("task_id") == "task-1"
    assert body.get("student_id") == "2026000001"
    assert body.get("review_status") == "pending_review"


def test_progress_update_is_listed_by_task():
    store = FakeProgressUpdateStore()
    client = _client(store)
    client.post("/tasks/task-1/progress-updates", json={"student_id": "2026000001", "text": "Primeira atualização."})

    response = client.get("/tasks/task-1/progress-updates")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0].get("text") == "Primeira atualização."


def test_advisor_reviews_progress_update_without_erasing_original_text():
    store = FakeProgressUpdateStore()
    client = _client(store)
    created = client.post(
        "/tasks/task-1/progress-updates", json={"student_id": "2026000001", "text": "Texto original."}
    ).json()

    response = client.patch(
        f"/progress-updates/{created['progress_update_id']}/review",
        json={"review_status": "changes_requested", "advisor_note": "Detalhar metodologia."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body.get("text") == "Texto original."
    assert body.get("review_status") == "changes_requested"
    assert body.get("advisor_note") == "Detalhar metodologia."


def test_student_history_lists_only_that_student():
    store = FakeProgressUpdateStore()
    client = _client(store)
    client.post("/tasks/task-1/progress-updates", json={"student_id": "2026000001", "text": "Meu update."})
    client.post("/tasks/task-2/progress-updates", json={"student_id": "2026000002", "text": "Outro update."})

    response = client.get("/students/2026000001/progress-updates")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0].get("student_id") == "2026000001"


def test_student_edits_progress_update_text_and_resets_review():
    store = FakeProgressUpdateStore()
    client = _client(store)
    created = client.post("/tasks/task-1/progress-updates", json={"student_id": "2026000001", "text": "Texto."}).json()
    client.patch(
        f"/progress-updates/{created['progress_update_id']}/review",
        json={"review_status": "reviewed", "advisor_note": "Ok."},
    )

    response = client.patch(
        f"/progress-updates/{created['progress_update_id']}",
        json={"text": "Texto revisado."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body.get("text") == "Texto revisado."
    assert body.get("review_status") == "pending_review"
    assert body.get("advisor_note") == ""


def test_student_deletes_progress_update():
    store = FakeProgressUpdateStore()
    client = _client(store)
    created = client.post("/tasks/task-1/progress-updates", json={"student_id": "2026000001", "text": "Texto."}).json()

    response = client.delete(f"/progress-updates/{created['progress_update_id']}")

    assert response.status_code == 204
    assert store.items == {}


def test_empty_text_returns_422():
    store = FakeProgressUpdateStore()
    client = _client(store)

    response = client.post(
        "/tasks/task-1/progress-updates",
        json={"student_id": "2026000001", "text": "   "},
    )
    assert response.status_code == 422
    assert "vazio" in response.json()["detail"].lower()


def test_invalid_review_status_returns_422():
    store = FakeProgressUpdateStore()
    client = _client(store)
    created = client.post("/tasks/task-1/progress-updates", json={"student_id": "2026000001", "text": "Texto."}).json()

    response = client.patch(
        f"/progress-updates/{created['progress_update_id']}/review",
        json={"review_status": "status_invalido", "advisor_note": ""},
    )
    assert response.status_code == 422
    assert "inválido" in response.json()["detail"].lower()
