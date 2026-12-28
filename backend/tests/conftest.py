"""Shared fixtures and helpers for backend tests (test doubles live here, not in production)."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.program_config import get_program_config
from api.validation import get_validation_store, router
from data.program_config import DEFAULT_PROGRAM_CONFIG


class FakeValidationStore:
    """In-memory stand-in for the data layer used by domain-level tests."""

    def __init__(self, activity: dict):
        self.activity = dict(activity)
        self.updates = []

    def get_activity(self, activity_id: str) -> dict:
        return self.activity

    def update_activity_status(self, activity_id: str, status: str, score: float, justification: str = "") -> None:
        self.updates.append(
            {"activity_id": activity_id, "status": status, "score": score, "justification": justification}
        )


class InMemoryValidationStore:
    """In-memory validation store used by the API-level client fixture."""

    def __init__(self, activities: list[dict]):
        self.activities = {activity.get("activity_id"): dict(activity) for activity in activities}

    def list_pending(self) -> list[dict]:
        return [activity for activity in self.activities.values() if activity.get("status") == "pending"]

    def get_activity(self, activity_id: str) -> dict:
        return self.activities[activity_id]

    def update_activity_status(self, activity_id: str, status: str, score: float, justification: str = "") -> None:
        self.activities[activity_id].update({"status": status, "score": score, "justification": justification})


@pytest.fixture
def validation_client():
    """Returns a factory: call it with a list of activities to get a TestClient wired to the validation router."""

    def make(activities: list[dict]) -> TestClient:
        app = FastAPI()
        app.include_router(router)
        store = InMemoryValidationStore(activities=activities)
        app.dependency_overrides[get_validation_store] = lambda: store
        app.dependency_overrides[get_program_config] = lambda: DEFAULT_PROGRAM_CONFIG
        return TestClient(app)

    return make
