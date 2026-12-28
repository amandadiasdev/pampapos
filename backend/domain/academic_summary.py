"""Domain entity and logic for academic summary inference."""

from dataclasses import dataclass


@dataclass
class AcademicReason:
    """Explains why an inferred academic state was produced."""

    code: str
    message: str
    target_url: str


@dataclass
class AcademicSummary:
    """Summarizes registered and inferred academic state for one student."""

    student_id: str
    registered_situation: str
    inferred_situation: str
    secondary_states: list[str]
    reasons: list[AcademicReason]


def infer_academic_summary(student_data: dict, facts: list[tuple]) -> AcademicSummary:
    """Infers the current academic summary for a student.

    Args:
        student_data (dict): Student data dictionary.
        facts (list[tuple]): Ephemeral fact base for the student.

    Returns:
        academic_summary (AcademicSummary): Registered state, inferred state, markers, and reasons.
    """
    from engine.query import query
    from knowledge.rules import RULE_BASE

    student_id = student_data.get("enrollment", "")
    result = query("academic_summary", facts, RULE_BASE, {"?student": student_id})
    markers = result.get("conditions", {})

    reasons = []
    if "marker_at_risk_deadline" in markers:
        reasons.append(AcademicReason("deadline_near", "Prazo próximo", f"/students/{student_id}"))
    if "marker_at_risk_checklist" in markers:
        reasons.append(AcademicReason("checklist_pending", "Checklist pendente", f"/students/{student_id}/checklist"))
    if "marker_at_risk_task" in markers:
        reasons.append(AcademicReason("task_delayed", "Aguardando revisão", f"/students/{student_id}/plan"))
    if "marker_at_risk_exam" in markers:
        reasons.append(AcademicReason("exam_pending", "Exame pendente", f"/students/{student_id}/exams"))

    registered = student_data.get("academic_situation") or student_data.get("situation", "regular")

    if registered in ("concluded", "dismissed"):
        inferred_situation = registered
    elif reasons:
        inferred_situation = "at_risk"
    elif "marker_in_defense_phase" in markers:
        inferred_situation = "in_defense_phase"
    else:
        inferred_situation = "regular"

    secondary = []
    for marker in markers.keys():
        name = marker.replace("marker_", "")
        if name.startswith("at_risk_"):
            name = "at_risk"
        if name not in secondary:
            secondary.append(name)

    if inferred_situation == "at_risk" and "at_risk" not in secondary:
        secondary.append("at_risk")

    return AcademicSummary(
        student_id=student_id,
        registered_situation=registered,
        inferred_situation=inferred_situation,
        secondary_states=secondary,
        reasons=reasons,
    )
