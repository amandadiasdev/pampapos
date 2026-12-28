"""Domain entity and operations for DeadlineExtension.

Handles the lifecycle of a deadline extension request: student request,
advisor opinion, and coordination decision. When granted, updates the
student's AcademicSituation to in_extension via the existing domain operation.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from domain.student import Student, change_situation


@dataclass
class DeadlineExtension:
    deadline_extension_id: str
    enrollment: str
    justification: str
    advisor_opinion: str
    updated_study_plan: str
    status: str
    decision_reason: str
    created_at: str
    decided_at: str | None



def request_deadline_extension(
    enrollment: str,
    justification: str,
    updated_study_plan: str,
    store: object,
) -> DeadlineExtension:
    """Creates a DeadlineExtension request for a Student.

    Args:
        enrollment (str): Student enrollment.
        justification (str): Student justification.
        updated_study_plan (str): Updated study plan text.
        store (object): DeadlineExtension persistence interface.

    Returns:
        deadline_extension (DeadlineExtension): Created request with pending_advisor_opinion status.
    """
    extension = DeadlineExtension(
        deadline_extension_id=str(uuid.uuid4()),
        enrollment=enrollment,
        justification=justification,
        advisor_opinion="",
        updated_study_plan=updated_study_plan,
        status="pending_advisor_opinion",
        decision_reason="",
        created_at=datetime.now(timezone.utc).isoformat(),
        decided_at=None,
    )
    store.save(vars(extension))
    return extension


def add_advisor_opinion(
    deadline_extension_id: str,
    advisor_opinion: str,
    store: object,
) -> DeadlineExtension:
    """Adds Advisor opinion to a DeadlineExtension request.

    Args:
        deadline_extension_id (str): Identifier returned by request_deadline_extension.
        advisor_opinion (str): Advisor opinion text.
        store (object): DeadlineExtension persistence interface.

    Returns:
        deadline_extension (DeadlineExtension): Updated request with pending_coordination_decision status.
    """
    updated = store.update(
        deadline_extension_id,
        {"advisor_opinion": advisor_opinion, "status": "pending_coordination_decision"},
    )
    return DeadlineExtension(**updated)


def decide_deadline_extension(
    deadline_extension_id: str,
    decision: str,
    decision_reason: str,
    deadline_extension_store: object,
    student_store: object,
    program_config: dict,
) -> DeadlineExtension:
    """Grants or rejects a DeadlineExtension request.

    When granted, validates the situation transition through the logic engine
    (change_situation) and persists the new AcademicSituation via the student store.

    Args:
        deadline_extension_id (str): Identifier returned by request_deadline_extension.
        decision (str): Either granted or rejected.
        decision_reason (str): Coordination decision reason.
        deadline_extension_store (object): DeadlineExtension persistence interface.
        student_store (object): Student persistence interface used to update situation when granted.
        program_config (dict): Active situation policy used by change_situation.

    Returns:
        deadline_extension (DeadlineExtension): Decided request.
    """
    decided_at = datetime.now(timezone.utc).isoformat()
    updated = deadline_extension_store.update(
        deadline_extension_id,
        {"status": decision, "decision_reason": decision_reason, "decided_at": decided_at},
    )

    if decision == "granted":
        student_data = student_store.get(updated["enrollment"])
        student = Student(
            enrollment=student_data["enrollment"],
            name=student_data["name"],
            regime=student_data["regime"],
            advisor_id=student_data.get("advisor_id", ""),
            co_advisor_ids=student_data.get("co_advisor_ids", []),
            situation=student_data["situation"],
        )
        situations_by_regime = program_config.get("situations_by_regime", {})
        allowed_situations = situations_by_regime.get(student.regime, [])
        change_situation(
            student=student,
            new_situation="in_extension",
            program_config={"allowed_situations": allowed_situations},
        )
        student_store.update_situation(updated["enrollment"], "in_extension")

    return DeadlineExtension(**updated)
