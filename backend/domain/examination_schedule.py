"""Domain logic for ExaminationSchedule: scheduling qualification and defense exams.

Each schedule starts as a draft submitted by the advisor. The Coordination
confirms it (after eligibility passes) or rejects it with a reason.
ReviewStatus values: draft, confirmed, rejected.
"""

import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class ExaminationSchedule:
    """Scheduled date and location for a qualification or defense exam.

    Attributes:
        examination_schedule_id (str): Unique identifier.
        enrollment (str): Student enrollment.
        kind (str): "qualification" or "defense".
        scheduled_at (str): ISO-8601 datetime of the exam.
        location (str): Physical room or meeting link.
        title (str): Work title presented at the exam.
        review_status (str): "draft", "confirmed", or "rejected".
        rejection_reason (str | None): Set when review_status is "rejected".
        created_at (str): ISO-8601 creation timestamp.
    """

    examination_schedule_id: str
    enrollment: str
    kind: str
    scheduled_at: str
    location: str
    title: str
    review_status: str
    rejection_reason: str | None
    created_at: str


def create_examination_schedule(
    enrollment: str,
    kind: str,
    scheduled_at: str,
    location: str,
    title: str,
) -> dict:
    """Creates a draft ExaminationSchedule.

    Args:
        enrollment (str): Student enrollment.
        kind (str): "qualification" or "defense".
        scheduled_at (str): Scheduled date and time.
        location (str): Physical location or meeting link.
        title (str): Work title.

    Returns:
        examination_schedule (dict): Draft schedule with review_status "draft".
    """
    schedule = ExaminationSchedule(
        examination_schedule_id=str(uuid.uuid4()),
        enrollment=enrollment,
        kind=kind,
        scheduled_at=scheduled_at,
        location=location,
        title=title,
        review_status="draft",
        rejection_reason=None,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    return asdict(schedule)


def confirm_examination_schedule(schedule: dict, eligibility_result: dict) -> dict:
    """Confirms an ExaminationSchedule when eligibility allows it.

    Args:
        schedule (dict): Existing schedule.
        eligibility_result (dict): Result from the eligibility service with key "eligible".

    Returns:
        confirmed_schedule (dict): Schedule with review_status "confirmed".

    Raises:
        ValueError: When the student does not have the required aptidão.
    """
    if schedule.get("review_status") != "draft":
        raise ValueError(f"Only a draft schedule can be confirmed; received '{schedule.get('review_status')}'.")
    if not eligibility_result.get("eligible"):
        raise ValueError("Estudante não possui aptidão para este exame.")
    schedule["review_status"] = "confirmed"
    return schedule


def reject_reviewed_record(record: dict, reason: str) -> dict:
    """Rejects a draft record submitted for Coordination review.

    Args:
        record (dict): Existing draft record (schedule or examining board).
        reason (str): Human-readable rejection reason.

    Returns:
        rejected_record (dict): Record with review_status "rejected" and reason set.
    """
    if record.get("review_status") != "draft":
        raise ValueError(f"Only a draft record can be rejected; received '{record.get('review_status')}'.")
    normalized_reason = reason.strip()
    if not normalized_reason:
        raise ValueError("Rejection reason cannot be empty.")
    record["review_status"] = "rejected"
    record["rejection_reason"] = normalized_reason
    return record
