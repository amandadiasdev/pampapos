"""Domain logic for event eligibility and conclusion."""

from engine.query import query
from domain.requirement_checklist import build_event_checklist


def infer_event_eligibility(student: dict, requirements: list[dict], facts: list[tuple], event: str) -> dict:
    """Infers eligibility for qualification, defense, or conclusion using the logic engine."""
    if student.get("academic_situation") == "concluded":
        return {"is_eligible": True, "breakdown": []}

    checklist = build_event_checklist(student, requirements, facts, event)

    if not checklist:
        return {"is_eligible": False, "breakdown": []}

    applicable_reqs = [item["requirement_id"] for item in checklist]
    rule_conditions = [(req_id, "?student") for req_id in applicable_reqs]
    goal_name = f"{event}_eligible"
    dynamic_rule = (goal_name, (goal_name, "?student"), rule_conditions)

    student_id = student.get("enrollment", "")
    event_facts = list(facts)
    for item in checklist:
        if item["status"] == "fulfilled":
            event_facts.append((item["requirement_id"], student_id))

    try:
        result = query(goal_name, event_facts, [dynamic_rule], {"?student": student_id})
        is_eligible = result.get("verdict", False)
    except ValueError:
        is_eligible = False

    return {"is_eligible": is_eligible, "breakdown": checklist}


def confirm_conclusion(student: dict, requirements: list[dict], facts: list[tuple]) -> dict:
    """Confirms conclusion and updates academic situation if eligible."""
    eligibility = infer_event_eligibility(student, requirements, facts, "conclusion")
    if eligibility["is_eligible"]:
        student["academic_situation"] = "concluded"
    return student
