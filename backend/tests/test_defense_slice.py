"""Tests for defense eligibility inference (Slice D — engine, domain, API)."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from engine.query import query
from knowledge.defense_rules import DEFENSE_RULES, assemble_defense_facts
from domain.defense_eligibility import check_defense_eligibility
from api.defense import DefenseService, router, get_defense_service
from data.program_config import DEFAULT_PROGRAM_CONFIG

STUDENT_ID = "enroll-42"


# Helpers — hand-built facts mimicking what Slice B and C assemblers will emit.


def _all_facts(student_id: str = STUDENT_ID) -> list[tuple]:
    """Returns a complete fact base where every IN-IV condition holds."""
    return [
        ("total_credits_ok", student_id),
        ("course_credits_ok", student_id),
        ("seminar_presented", student_id),
        ("internship_done", student_id),
        ("proficiency_approved", student_id),
        ("qualification_approved", student_id),
        ("qualis_a4_or_patent", student_id),
    ]


def _facts_without(condition: str, student_id: str = STUDENT_ID) -> list[tuple]:
    """Returns facts with one condition removed, making the student ineligible."""
    return [f for f in _all_facts(student_id=student_id) if f[0] != condition]


# Rule-level tests (engine only, no domain or API).


def test_rule_all_conditions_true_yields_eligible():
    result = query(
        goal="defense_eligible",
        facts=_all_facts(),
        rules=DEFENSE_RULES,
        params={"?student": STUDENT_ID},
    )
    assert result.get("verdict") is True
    assert all(result.get("conditions").values())


def test_rule_missing_qualis_a4_or_patent_yields_ineligible():
    result = query(
        goal="defense_eligible",
        facts=_facts_without("qualis_a4_or_patent"),
        rules=DEFENSE_RULES,
        params={"?student": STUDENT_ID},
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("qualis_a4_or_patent") is False
    for cond, value in result.get("conditions").items():
        if cond != "qualis_a4_or_patent":
            assert value is True, f"Expected {cond} to be True, got {value}"


def test_rule_missing_course_credits_ok_yields_ineligible():
    result = query(
        goal="defense_eligible",
        facts=_facts_without("course_credits_ok"),
        rules=DEFENSE_RULES,
        params={"?student": STUDENT_ID},
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("course_credits_ok") is False


def test_rule_conditions_dict_contains_all_seven_keys():
    result = query(
        goal="defense_eligible",
        facts=_all_facts(),
        rules=DEFENSE_RULES,
        params={"?student": STUDENT_ID},
    )
    expected_keys = {
        "total_credits_ok",
        "course_credits_ok",
        "seminar_presented",
        "internship_done",
        "proficiency_approved",
        "qualification_approved",
        "qualis_a4_or_patent",
    }
    assert set(result.get("conditions").keys()) == expected_keys


# assemble_defense_facts tests.


def test_assemble_defense_facts_includes_qualis_fact_when_flag_is_true():
    facts = assemble_defense_facts(
        student_id=STUDENT_ID,
        credit_facts=[
            ("total_credits_ok", STUDENT_ID),
            ("course_credits_ok", STUDENT_ID),
        ],
        milestone_facts=[
            ("seminar_presented", STUDENT_ID),
            ("internship_done", STUDENT_ID),
            ("proficiency_approved", STUDENT_ID),
            ("qualification_approved", STUDENT_ID),
        ],
        has_qualis_a4_or_patent=True,
    )
    assert ("qualis_a4_or_patent", STUDENT_ID) in facts


def test_assemble_defense_facts_omits_qualis_fact_when_flag_is_false():
    facts = assemble_defense_facts(
        student_id=STUDENT_ID,
        credit_facts=[
            ("total_credits_ok", STUDENT_ID),
            ("course_credits_ok", STUDENT_ID),
        ],
        milestone_facts=[
            ("seminar_presented", STUDENT_ID),
            ("internship_done", STUDENT_ID),
            ("proficiency_approved", STUDENT_ID),
            ("qualification_approved", STUDENT_ID),
        ],
        has_qualis_a4_or_patent=False,
    )
    assert ("qualis_a4_or_patent", STUDENT_ID) not in facts


# Domain-level tests.


def test_check_defense_eligibility_returns_verdict_and_conditions():
    result = check_defense_eligibility(
        student_id=STUDENT_ID,
        credit_facts=[
            ("total_credits_ok", STUDENT_ID),
            ("course_credits_ok", STUDENT_ID),
        ],
        milestone_facts=[
            ("seminar_presented", STUDENT_ID),
            ("internship_done", STUDENT_ID),
            ("proficiency_approved", STUDENT_ID),
            ("qualification_approved", STUDENT_ID),
        ],
        has_qualis_a4_or_patent=True,
    )
    assert result.get("verdict") is True
    assert isinstance(result.get("conditions"), dict)
    assert len(result.get("conditions")) == 7


def test_check_defense_eligibility_eligible_student():
    result = check_defense_eligibility(
        student_id=STUDENT_ID,
        credit_facts=[
            ("total_credits_ok", STUDENT_ID),
            ("course_credits_ok", STUDENT_ID),
        ],
        milestone_facts=[
            ("seminar_presented", STUDENT_ID),
            ("internship_done", STUDENT_ID),
            ("proficiency_approved", STUDENT_ID),
            ("qualification_approved", STUDENT_ID),
        ],
        has_qualis_a4_or_patent=True,
    )
    assert result.get("verdict") is True


def test_check_defense_eligibility_ineligible_without_qualis():
    result = check_defense_eligibility(
        student_id=STUDENT_ID,
        credit_facts=[
            ("total_credits_ok", STUDENT_ID),
            ("course_credits_ok", STUDENT_ID),
        ],
        milestone_facts=[
            ("seminar_presented", STUDENT_ID),
            ("internship_done", STUDENT_ID),
            ("proficiency_approved", STUDENT_ID),
            ("qualification_approved", STUDENT_ID),
        ],
        has_qualis_a4_or_patent=False,
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("qualis_a4_or_patent") is False


def test_check_defense_eligibility_ineligible_without_course_credits():
    result = check_defense_eligibility(
        student_id=STUDENT_ID,
        credit_facts=[("total_credits_ok", STUDENT_ID)],  # course_credits_ok absent
        milestone_facts=[
            ("seminar_presented", STUDENT_ID),
            ("internship_done", STUDENT_ID),
            ("proficiency_approved", STUDENT_ID),
            ("qualification_approved", STUDENT_ID),
        ],
        has_qualis_a4_or_patent=True,
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("course_credits_ok") is False


# API-level tests.


class FakeDefenseService:
    """Stub that replaces check_defense_eligibility in API tests."""

    def __init__(self, verdict: bool, conditions: dict[str, bool]):
        self._verdict = verdict
        self._conditions = conditions

    def check(self, enrollment: str) -> dict:
        return {"verdict": self._verdict, "conditions": self._conditions}


ALL_TRUE_CONDITIONS = {
    "total_credits_ok": True,
    "course_credits_ok": True,
    "seminar_presented": True,
    "internship_done": True,
    "proficiency_approved": True,
    "qualification_approved": True,
    "qualis_a4_or_patent": True,
}

MISSING_QUALIS_CONDITIONS = {**ALL_TRUE_CONDITIONS, "qualis_a4_or_patent": False}


class FakeCreditStore:
    """In-memory credit store for defense service tests."""

    def __init__(self, credits: list[dict]):
        self.credits = credits

    def list_for(self, enrollment: str) -> list[dict]:
        return self.credits


class FakeMilestoneStore:
    """In-memory milestone store for defense service tests."""

    def __init__(self, milestones: list[dict]):
        self.milestones = milestones

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return self.milestones


class FakeProductionStore:
    """In-memory production store for defense service tests."""

    def __init__(self, productions: list[dict]):
        self.productions = productions

    def list_productions_by_student(self, student_id: str) -> list[dict]:
        return self.productions


def _make_test_client(service: FakeDefenseService) -> TestClient:
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_defense_service] = lambda: service
    return TestClient(app)


def test_defense_service_uses_registered_credits_milestones_and_productions():
    service = DefenseService(
        config=DEFAULT_PROGRAM_CONFIG,
        credit_store=FakeCreditStore(
            credits=[
                {"source": "course", "group": "I", "amount": 6.0},
                {"source": "course", "group": "II", "amount": 6.0},
                {"source": "course", "group": "III", "amount": 2.0},
                {"source": "course", "group": "IV", "amount": 2.0},
                {"source": "production", "group": None, "amount": 8.0},
            ],
        ),
        milestone_store=FakeMilestoneStore(
            milestones=[
                {"kind": "qualification", "status": "approved"},
                {"kind": "progress_seminar", "status": "approved"},
                {"kind": "teaching_internship", "status": "approved"},
                {"kind": "proficiency", "status": "approved"},
            ],
        ),
        production_store=FakeProductionStore(
            productions=[
                {"status": "accepted", "assessments": {"qualis": "A4"}},
            ],
        ),
    )
    result = service.check(enrollment=STUDENT_ID)
    assert result.get("verdict") is True
    assert all(result.get("conditions").values())


def test_defense_service_uses_configured_qualifying_qualis():
    config = {**DEFAULT_PROGRAM_CONFIG, "qualifying_qualis": ["B1"]}
    service = DefenseService(
        config=config,
        credit_store=FakeCreditStore(
            credits=[
                {"source": "course", "group": "I", "amount": 6.0},
                {"source": "course", "group": "II", "amount": 6.0},
                {"source": "course", "group": "III", "amount": 2.0},
                {"source": "course", "group": "IV", "amount": 2.0},
                {"source": "production", "group": None, "amount": 8.0},
            ],
        ),
        milestone_store=FakeMilestoneStore(
            milestones=[
                {"kind": "qualification", "status": "approved"},
                {"kind": "progress_seminar", "status": "approved"},
                {"kind": "teaching_internship", "status": "approved"},
                {"kind": "proficiency", "status": "approved"},
            ],
        ),
        production_store=FakeProductionStore(
            productions=[
                {"status": "accepted", "assessments": {"qualis": "B1"}},
            ],
        ),
    )
    result = service.check(enrollment=STUDENT_ID)
    assert result.get("conditions").get("qualis_a4_or_patent") is True


def test_api_eligible_student_returns_200_with_eligible_true():
    client = _make_test_client(FakeDefenseService(verdict=True, conditions=ALL_TRUE_CONDITIONS))
    response = client.get(f"/students/{STUDENT_ID}/defense-eligibility")
    assert response.status_code == 200
    body = response.json()
    assert body.get("eligible") is True


def test_api_response_contains_conditions_dict():
    client = _make_test_client(FakeDefenseService(verdict=True, conditions=ALL_TRUE_CONDITIONS))
    response = client.get(f"/students/{STUDENT_ID}/defense-eligibility")
    body = response.json()
    assert "conditions" in body
    assert isinstance(body.get("conditions"), dict)
    assert len(body.get("conditions")) == 7


def test_api_ineligible_student_returns_200_with_eligible_false():
    client = _make_test_client(FakeDefenseService(verdict=False, conditions=MISSING_QUALIS_CONDITIONS))
    response = client.get(f"/students/{STUDENT_ID}/defense-eligibility")
    assert response.status_code == 200
    body = response.json()
    assert body.get("eligible") is False
    assert body.get("conditions").get("qualis_a4_or_patent") is False


def test_api_conditions_reflect_individual_breakdown():
    client = _make_test_client(FakeDefenseService(verdict=False, conditions=MISSING_QUALIS_CONDITIONS))
    response = client.get(f"/students/{STUDENT_ID}/defense-eligibility")
    body = response.json()
    assert body.get("conditions").get("course_credits_ok") is True
    assert body.get("conditions").get("qualis_a4_or_patent") is False
