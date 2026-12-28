"""Domain entity and operations for EnrollmentLock requests.

Models enrollment lock as a council-decided request separate from leave and
deadline extension. The domain only creates and decides requests; route code
validates who may request it.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class EnrollmentLock:
    """Represents an enrollment lock request."""

    enrollment_lock_id: str
    enrollment: str
    justification: str
    start_date: str
    end_date: str
    status: str
    decision_reason: str
    decided_at: str | None


def request_enrollment_lock(
    enrollment: str,
    justification: str,
    start_date: str,
    end_date: str,
    store: object,
) -> EnrollmentLock:
    """Creates an EnrollmentLock request for a Student.

    Args:
        enrollment (str): Student enrollment.
        justification (str): Request justification.
        start_date (str): ISO date YYYY-MM-DD.
        end_date (str): ISO date YYYY-MM-DD.
        store (object): EnrollmentLock persistence interface.

    Returns:
        enrollment_lock (EnrollmentLock): Created request.
    """
    enrollment_lock = EnrollmentLock(
        enrollment_lock_id=str(uuid.uuid4()),
        enrollment=enrollment,
        justification=justification,
        start_date=start_date,
        end_date=end_date,
        status="pending_coordination_decision",
        decision_reason="",
        decided_at=None,
    )
    store.save(vars(enrollment_lock))
    return enrollment_lock


def decide_enrollment_lock(
    enrollment_lock_id: str,
    decision: str,
    decision_reason: str,
    store: object,
) -> EnrollmentLock:
    """Grants or rejects an EnrollmentLock request.

    Args:
        enrollment_lock_id (str): Identifier returned by request_enrollment_lock.
        decision (str): Either granted or rejected.
        decision_reason (str): Coordination decision reason.
        store (object): EnrollmentLock persistence interface.

    Returns:
        enrollment_lock (EnrollmentLock): Decided request.
    """
    decided_at = datetime.now(timezone.utc).isoformat()
    updated = store.update(
        enrollment_lock_id,
        {"status": decision, "decision_reason": decision_reason, "decided_at": decided_at},
    )
    enrollment_lock = EnrollmentLock(**updated)
    return enrollment_lock
