"""Tests for Requirement-driven checklists and event eligibility."""

from domain.requirement_checklist import build_event_checklist, is_requirement_applicable
from domain.event_eligibility import infer_event_eligibility, confirm_conclusion


def test_conclusion_checklist_marks_applicable_requirement_pending() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-defense",
            "normative_instruction_code": "Regimento",
            "requirement_type": "defense_approved",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    facts = []
    checklist = build_event_checklist(student=student, requirements=requirements, facts=facts, event="conclusion")
    assert len(checklist) == 1
    assert checklist[0]["requirement_id"] == "req-defense"
    assert checklist[0]["status"] == "pending"
    assert checklist[0]["normative_instruction_code"] == "Regimento"


def test_checklist_accepts_requirement_without_normative_code() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-legacy",
            "normative_instruction_id": "ni-legacy",
            "requirement_type": "defense_approved",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    checklist = build_event_checklist(student=student, requirements=requirements, facts=[], event="conclusion")

    assert checklist[0]["normative_instruction_code"] == "ni-legacy"
    assert checklist[0]["normative_origin"] == "ni-legacy"


def test_fulfilled_requirement_returns_fulfilled() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-defense",
            "normative_instruction_code": "Regimento",
            "requirement_type": "defense_approved",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    facts = [("defense_approved",)]
    checklist = build_event_checklist(student=student, requirements=requirements, facts=facts, event="conclusion")
    assert len(checklist) == 1
    assert checklist[0]["status"] == "fulfilled"


def test_requirement_outside_regime_is_not_applicable_in_audit_mode() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "special",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-regular-only",
            "normative_instruction_code": "Regimento",
            "requirement_type": "some_type",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    assert is_requirement_applicable(student, requirements[0]) is False
    checklist = build_event_checklist(
        student=student, requirements=requirements, facts=[], event="conclusion", include_not_applicable=True
    )
    assert len(checklist) == 1
    assert checklist[0]["status"] == "not_applicable"


def test_requirement_outside_semester_is_hidden_by_default() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2025-2",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-new",
            "normative_instruction_code": "Regimento",
            "requirement_type": "new_type",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    assert is_requirement_applicable(student, requirements[0]) is False
    checklist = build_event_checklist(student=student, requirements=requirements, facts=[], event="conclusion")
    assert len(checklist) == 0


def test_qualification_eligibility_requires_institutional_minimum() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-qual",
            "normative_instruction_code": "Regimento",
            "requirement_type": "min_credits",
            "parameters": {"min": 10},
            "applies_to_events": ["qualification"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    facts = []
    eligibility = infer_event_eligibility(student, requirements, facts, "qualification")
    assert eligibility["is_eligible"] is False

    facts = [("min_credits",)]
    eligibility = infer_event_eligibility(student, requirements, facts, "qualification")
    assert eligibility["is_eligible"] is True


def test_defense_eligibility_uses_defense_requirements() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-def",
            "normative_instruction_code": "Regimento",
            "requirement_type": "qualification_approved",
            "parameters": {},
            "applies_to_events": ["defense"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    facts = []
    eligibility = infer_event_eligibility(student, requirements, facts, "defense")
    assert eligibility["is_eligible"] is False

    facts = [("qualification_approved",)]
    eligibility = infer_event_eligibility(student, requirements, facts, "defense")
    assert eligibility["is_eligible"] is True


def test_conclusion_eligibility_requires_all_applicable_requirements() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-def",
            "normative_instruction_code": "Regimento",
            "requirement_type": "defense_approved",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        },
        {
            "requirement_id": "req-final",
            "normative_instruction_code": "Regimento",
            "requirement_type": "final_version_approved",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        },
    ]
    facts = [("defense_approved",)]
    eligibility = infer_event_eligibility(student, requirements, facts, "conclusion")
    assert eligibility["is_eligible"] is False

    facts.append(("final_version_approved",))
    eligibility = infer_event_eligibility(student, requirements, facts, "conclusion")
    assert eligibility["is_eligible"] is True


def test_coordination_confirms_conclusion_for_eligible_student() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "regular",
    }
    requirements = [
        {
            "requirement_id": "req-def",
            "normative_instruction_code": "Regimento",
            "requirement_type": "defense_approved",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2026-1",
            "applies_retroactively": False,
            "active": True,
        }
    ]
    facts = [("defense_approved",)]
    # confirm_conclusion should return updated student
    updated_student = confirm_conclusion(student, requirements, facts)
    assert updated_student["academic_situation"] == "concluded"


def test_retroactive_requirement_does_not_reopen_concluded_student() -> None:
    student = {
        "enrollment": "2026000001",
        "regime": "regular",
        "entry_semester": "2026-1",
        "academic_situation": "concluded",
    }
    requirements = [
        {
            "requirement_id": "req-new",
            "normative_instruction_code": "Regimento",
            "requirement_type": "impossible_requirement",
            "parameters": {},
            "applies_to_events": ["conclusion"],
            "applies_to_regimes": ["regular"],
            "effective_from_semester": "2025-1",
            "applies_retroactively": True,
            "active": True,
        }
    ]
    facts = []
    # If the student is already concluded, any eligibility check for conclusion should remain True
    # Or confirm_conclusion should just return them without error. Let's check eligibility.
    eligibility = infer_event_eligibility(student, requirements, facts, "conclusion")
    assert eligibility["is_eligible"] is True
