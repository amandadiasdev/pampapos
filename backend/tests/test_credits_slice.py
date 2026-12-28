"""Tests for credit counting, rule inference, and the credits API slice."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from domain.credits import Credit, CourseGroup, credits_by_group, credits_from_courses, total_credits
from knowledge.credit_rules import CREDIT_RULES, assemble_credit_facts
from engine.query import query

PROGRAM_CONFIG = {
    "min_total": 24,
    "min_from_courses": 12,
    "min_per_group": {"I": 3, "II": 3, "III": 1, "IV": 1},
}

ENROLLMENT = "2026001"


def _make_credits(
    course_groups: list[tuple[str, float]],
    production_amount: float = 0.0,
) -> list[Credit]:
    """Builds a Credit list from (group, amount) pairs for courses plus an optional production credit."""
    credits = [
        Credit(source="course", group=CourseGroup(group), amount=amount)
        for group, amount in course_groups
    ]
    if production_amount:
        credits.append(Credit(source="production", group=None, amount=production_amount))
    return credits


# Domain tests


def test_total_credits_sums_all_sources():
    credits = _make_credits([("I", 4.0), ("II", 4.0)], production_amount=2.0)
    assert total_credits(credits=credits) == 10.0


def test_credits_from_courses_excludes_production():
    credits = _make_credits([("I", 6.0), ("II", 6.0)], production_amount=4.0)
    assert credits_from_courses(credits=credits) == 12.0


def test_credits_by_group_aggregates_per_group():
    credits = _make_credits([("I", 4.0), ("I", 2.0), ("II", 3.0)])
    by_group = credits_by_group(credits=credits)
    assert by_group.get("I") == 6.0
    assert by_group.get("II") == 3.0


# Rule tests


def test_sufficient_credits_satisfy_all_conditions():
    credits = _make_credits(
        [("I", 4.0), ("II", 4.0), ("III", 2.0), ("IV", 2.0)],
        production_amount=12.0,
    )
    facts = assemble_credit_facts(
        student_id=ENROLLMENT, credits=credits, program_config=PROGRAM_CONFIG
    )
    result = query(
        goal="credits_satisfied",
        facts=facts,
        rules=CREDIT_RULES,
        params={"?student": ENROLLMENT},
    )
    assert result.get("verdict") is True
    assert result.get("conditions").get("total_credits_ok") is True
    assert result.get("conditions").get("course_credits_ok") is True
    assert result.get("conditions").get("groups_ok") is True


def test_total_ok_but_too_few_course_credits_fails_course_condition():
    # 24 total but only 8 from courses — below the 12-credit floor.
    credits = _make_credits(
        [("I", 4.0), ("II", 4.0)],
        production_amount=16.0,
    )
    facts = assemble_credit_facts(
        student_id=ENROLLMENT, credits=credits, program_config=PROGRAM_CONFIG
    )
    result = query(
        goal="credits_satisfied",
        facts=facts,
        rules=CREDIT_RULES,
        params={"?student": ENROLLMENT},
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("total_credits_ok") is True
    assert result.get("conditions").get("course_credits_ok") is False


def test_group_below_minimum_fails_groups_condition():
    # Group IV has 0 credits — below its 1-credit minimum.
    credits = _make_credits(
        [("I", 6.0), ("II", 6.0), ("III", 4.0)],
        production_amount=8.0,
    )
    facts = assemble_credit_facts(
        student_id=ENROLLMENT, credits=credits, program_config=PROGRAM_CONFIG
    )
    result = query(
        goal="credits_satisfied",
        facts=facts,
        rules=CREDIT_RULES,
        params={"?student": ENROLLMENT},
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("groups_ok") is False


# API tests


class FakeCreditStore:
    """In-memory credit store for API tests."""

    def __init__(self) -> None:
        self._store: dict[str, list[dict]] = {}

    def add(self, enrollment: str, credit: dict) -> None:
        self._store.setdefault(enrollment, []).append(credit)

    def list_for(self, enrollment: str) -> list[dict]:
        return self._store.get(enrollment, [])


def _credits_client(store: FakeCreditStore) -> TestClient:
    """Builds a TestClient with the given store injected."""
    from api.program_config import get_program_config
    from api.credits import router, get_credit_store
    from data.program_config import DEFAULT_PROGRAM_CONFIG

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_credit_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: DEFAULT_PROGRAM_CONFIG
    return TestClient(app)


def test_post_credit_registers_and_returns_201():
    store = FakeCreditStore()
    client = _credits_client(store=store)
    response = client.post(
        f"/students/{ENROLLMENT}/credits",
        json={"source": "course", "group": "I", "amount": 4.0},
    )
    assert response.status_code == 201
    assert response.json().get("source") == "course"
    assert response.json().get("group") == "I"
    assert response.json().get("amount") == 4.0


def test_get_credits_returns_total_and_subtotals_by_group():
    store = FakeCreditStore()
    store.add(ENROLLMENT, {"source": "course", "group": "I", "amount": 4.0})
    store.add(ENROLLMENT, {"source": "course", "group": "II", "amount": 4.0})
    store.add(ENROLLMENT, {"source": "production", "group": None, "amount": 2.0})
    client = _credits_client(store=store)
    response = client.get(f"/students/{ENROLLMENT}/credits")
    assert response.status_code == 200
    body = response.json()
    assert body.get("total") == 10.0
    assert body.get("from_courses") == 8.0
    assert body.get("by_group").get("I") == 4.0
    assert body.get("by_group").get("II") == 4.0


def test_get_credits_for_unknown_enrollment_returns_empty():
    store = FakeCreditStore()
    client = _credits_client(store=store)
    response = client.get("/students/0000000/credits")
    assert response.status_code == 200
    assert response.json().get("total") == 0.0
