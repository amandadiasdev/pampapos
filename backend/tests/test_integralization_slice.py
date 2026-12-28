"""Tests for the integralization checklist slice: rule, domain, API, and deadlines aspect."""

import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient

from aspects import config
from aspects.deadlines import DeadlineError
from knowledge.integralization_rules import (
    INTEGRALIZATION_RULES,
    assemble_integralization_facts,
)
from domain.integralization import build_checklist, is_complete, conclude_program
from engine.query import query
from data.checklists import _derive_checklist_data

# Student data fixtures

COMPLETE_STUDENT = {
    "enrollment": "2026001",
    "total_credits": 24,
    "credits_per_group": {"I": 8, "II": 4, "III": 2, "IV": 2},
    "min_credits_from_courses": 12,
    "proficiency_approved": True,
    "qualified": True,
    "teaching_internship_done": True,
    "progress_seminar_presented": True,
    "has_validated_activity": True,
    "defense_approved": True,
    "final_version_delivered": True,
    "max_deadline": date.today() + timedelta(days=30),
    "extension_granted": False,
}

STUDENT_MISSING_PROFICIENCY = dict(COMPLETE_STUDENT, proficiency_approved=False)
STUDENT_PAST_DEADLINE = dict(
    COMPLETE_STUDENT,
    max_deadline=date.today() - timedelta(days=1),
    extension_granted=False,
)
STUDENT_PAST_DEADLINE_WITH_EXTENSION = dict(
    COMPLETE_STUDENT,
    max_deadline=date.today() - timedelta(days=1),
    extension_granted=True,
)


# Rule tests (engine queried directly with hand-built facts)


def test_all_items_fulfilled_yields_complete_verdict():
    facts = assemble_integralization_facts(
        student_id="2026001", checklist=build_checklist(student_data=COMPLETE_STUDENT)
    )
    result = query(
        goal="integralization_complete",
        facts=facts,
        rules=INTEGRALIZATION_RULES,
        params={"?student": "2026001"},
    )
    assert result.get("verdict") is True
    assert all(result.get("conditions").values())


def test_missing_proficiency_makes_verdict_false_and_flags_condition():
    facts = assemble_integralization_facts(
        student_id="2026001",
        checklist=build_checklist(student_data=STUDENT_MISSING_PROFICIENCY),
    )
    result = query(
        goal="integralization_complete",
        facts=facts,
        rules=INTEGRALIZATION_RULES,
        params={"?student": "2026001"},
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("proficiency_approved") is False
    assert result.get("conditions").get("qualified") is True


# Domain tests


def test_build_checklist_produces_all_nine_items():
    checklist = build_checklist(student_data=COMPLETE_STUDENT)
    assert len(checklist.items) == 9


def test_build_checklist_marks_fulfilled_when_data_confirms_item():
    checklist = build_checklist(student_data=COMPLETE_STUDENT)
    statuses = {item.name: item.status for item in checklist.items}
    assert statuses.get("proficiency_approved") == "fulfilled"
    assert statuses.get("defense_approved") == "fulfilled"


def test_build_checklist_marks_pending_when_item_not_met():
    checklist = build_checklist(student_data=STUDENT_MISSING_PROFICIENCY)
    statuses = {item.name: item.status for item in checklist.items}
    assert statuses.get("proficiency_approved") == "pending"


def test_is_complete_returns_true_for_complete_checklist():
    checklist = build_checklist(student_data=COMPLETE_STUDENT)
    assert is_complete(checklist=checklist) is True


def test_is_complete_returns_false_when_any_item_is_pending():
    checklist = build_checklist(student_data=STUDENT_MISSING_PROFICIENCY)
    assert is_complete(checklist=checklist) is False


# API tests


class FakeChecklistStore:
    def __init__(self, student_data: dict):
        self._data = student_data

    def get_student_data(self, enrollment: str) -> dict:
        return self._data


def _make_client(student_data: dict) -> TestClient:
    from fastapi import FastAPI
    from api.program_config import get_program_config
    from api.integralization import router, get_checklist_store
    from data.program_config import DEFAULT_PROGRAM_CONFIG

    fake_store = FakeChecklistStore(student_data=student_data)
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_checklist_store] = lambda: fake_store
    app.dependency_overrides[get_program_config] = lambda: DEFAULT_PROGRAM_CONFIG
    client = TestClient(app)
    return client


def test_checklist_endpoint_returns_200_with_item_list():
    client = _make_client(student_data=COMPLETE_STUDENT)
    response = client.get("/students/2026001/checklist")
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert len(body.get("items")) == 9


def test_checklist_endpoint_reflects_pending_item():
    client = _make_client(student_data=STUDENT_MISSING_PROFICIENCY)
    response = client.get("/students/2026001/checklist")
    assert response.status_code == 200
    items = {i.get("name"): i.get("status") for i in response.json().get("items")}
    assert items.get("proficiency_approved") == "pending"


def test_checklist_endpoint_returns_404_for_unknown_enrollment():
    from fastapi import FastAPI
    from api.program_config import get_program_config
    from api.integralization import router, get_checklist_store
    from data.program_config import DEFAULT_PROGRAM_CONFIG

    class EmptyStore:
        def get_student_data(self, enrollment: str) -> dict:
            return {}

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_checklist_store] = lambda: EmptyStore()
    app.dependency_overrides[get_program_config] = lambda: DEFAULT_PROGRAM_CONFIG
    client = TestClient(app)
    response = client.get("/students/INEXISTENTE/checklist")
    assert response.status_code == 404


def test_checklist_data_is_derived_from_existing_slice_records():
    checklist_data = _derive_checklist_data(
        student_data={"enrollment": "2026001"},
        credits=[
            {"source": "course", "group": "I", "amount": 6.0},
            {"source": "course", "group": "II", "amount": 6.0},
            {"source": "production", "group": None, "amount": 12.0},
        ],
        milestones=[
            {"kind": "qualification", "status": "approved"},
            {"kind": "proficiency", "status": "approved"},
            {"kind": "teaching_internship", "status": "waived"},
            {"kind": "progress_seminar", "status": "approved"},
        ],
        productions=[{"status": "accepted"}],
    )
    checklist = build_checklist(student_data=checklist_data)
    statuses = {item.name: item.status for item in checklist.items}
    assert checklist_data.get("total_credits") == 24.0
    assert checklist_data.get("min_credits_from_courses") == 12.0
    assert statuses.get("proficiency_approved") == "fulfilled"
    assert statuses.get("has_validated_activity") == "fulfilled"


# Deadlines aspect tests


@pytest.fixture(autouse=True)
def reset_aspect_config():
    config.enable_all()
    yield
    config.enable_all()


def test_conclude_program_succeeds_within_deadline():
    conclude_program(student_data=COMPLETE_STUDENT)


def test_conclude_program_raises_when_past_deadline_and_no_extension():
    with pytest.raises(DeadlineError):
        conclude_program(student_data=STUDENT_PAST_DEADLINE)


def test_conclude_program_succeeds_past_deadline_when_extension_granted():
    conclude_program(student_data=STUDENT_PAST_DEADLINE_WITH_EXTENSION)


def test_conclude_program_succeeds_past_deadline_when_aspect_disabled(monkeypatch):
    monkeypatch.setattr(config, "is_enabled", lambda name: False)
    conclude_program(student_data=STUDENT_PAST_DEADLINE)
