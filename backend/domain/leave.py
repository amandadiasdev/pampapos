"""Domain entity and operations for Leave requests.

Models leave as an authorized absence that may or may not count against the
student's integralization deadline, according to the council decision.
"""

import uuid
from dataclasses import dataclass
from datetime import date, datetime, timezone


@dataclass
class Leave:
    """Represents a leave request."""

    leave_id: str
    enrollment: str
    justification: str
    start_date: str
    end_date: str
    status: str
    counts_against_deadline: bool
    decision_reason: str
    decided_at: str | None


def request_leave(
    enrollment: str,
    justification: str,
    start_date: str,
    end_date: str,
    store: object,
) -> Leave:
    """Creates a Leave request for a Student.

    Args:
        enrollment (str): Student enrollment.
        justification (str): Request justification.
        start_date (str): ISO date YYYY-MM-DD.
        end_date (str): ISO date YYYY-MM-DD.
        store (object): Leave persistence interface.

    Returns:
        leave (Leave): Created request.
    """
    leave = Leave(
        leave_id=str(uuid.uuid4()),
        enrollment=enrollment,
        justification=justification,
        start_date=start_date,
        end_date=end_date,
        status="pending_coordination_decision",
        counts_against_deadline=True,
        decision_reason="",
        decided_at=None,
    )
    store.save(vars(leave))
    return leave


def decide_leave(
    leave_id: str,
    decision: str,
    counts_against_deadline: bool,
    decision_reason: str,
    store: object,
) -> Leave:
    """Grants or rejects a Leave request.

    Args:
        leave_id (str): Identifier returned by request_leave.
        decision (str): Either granted or rejected.
        counts_against_deadline (bool): Whether this leave period counts against deadline.
        decision_reason (str): Coordination decision reason.
        store (object): Leave persistence interface.

    Returns:
        leave (Leave): Decided leave request.
    """
    decided_at = datetime.now(timezone.utc).isoformat()
    updated = store.update(
        leave_id,
        {
            "status": decision,
            "counts_against_deadline": counts_against_deadline,
            "decision_reason": decision_reason,
            "decided_at": decided_at,
        },
    )
    leave = Leave(**updated)
    return leave


def discountable_leave_days(leave: dict) -> int:
    """Computes how many Leave days should be discounted from deadline counting.

    Args:
        leave (dict): Leave data with status, start_date, end_date, and counts_against_deadline.

    Returns:
        days (int): Number of discountable days.
    """
    is_granted = leave.get("status") == "granted"
    counts_against_deadline = leave.get("counts_against_deadline", True)
    if not is_granted or counts_against_deadline:
        days = 0
        return days

    start_date = date.fromisoformat(leave.get("start_date", ""))
    end_date = date.fromisoformat(leave.get("end_date", ""))
    days = (end_date - start_date).days + 1
    return days
