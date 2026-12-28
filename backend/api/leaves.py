"""FastAPI router and schemas for Leave request management.

Exposes endpoints for regular students to request leaves and for coordination
to decide whether granted leave periods count against the deadline.
"""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from data.leaves import LeaveStore
from data.students import StudentStore
from domain.leave import decide_leave, discountable_leave_days, request_leave

router = APIRouter(tags=["Leaves"])


def get_leave_store() -> LeaveStore:
    """Provides the Firestore-backed leave store.

    Returns:
        store (LeaveStore): The leave data-layer store.
    """
    return LeaveStore()


def get_student_store() -> StudentStore:
    """Provides the Firestore-backed student store.

    Returns:
        store (StudentStore): The student data-layer store.
    """
    return StudentStore()


class LeaveRequest(BaseModel):
    """Schema for requesting a leave."""

    justification: str
    start_date: str
    end_date: str


class DecisionRequest(BaseModel):
    """Schema for the coordination decision."""

    decision: str
    counts_against_deadline: bool = True
    decision_reason: str


class LeaveResponse(BaseModel):
    """Schema representing a leave in API responses."""

    leave_id: str
    enrollment: str
    justification: str
    start_date: str
    end_date: str
    status: str
    counts_against_deadline: bool
    decision_reason: str
    decided_at: str | None
    discountable_days: int


def _with_discountable_days(leave: dict) -> dict:
    """Adds discountable day count to a leave response dictionary.

    Args:
        leave (dict): Leave data dictionary.

    Returns:
        response (dict): Leave response dictionary.
    """
    response = dict(leave)
    response["discountable_days"] = discountable_leave_days(leave=leave)
    return response


def _validate_period(start_date: str, end_date: str) -> None:
    """Validates that the period uses ISO dates and does not end before it starts.

    Args:
        start_date (str): ISO date YYYY-MM-DD.
        end_date (str): ISO date YYYY-MM-DD.

    Returns:
        None: Raises HTTPException when invalid.
    """
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError as error:
        raise HTTPException(status_code=422, detail="Datas devem usar o formato YYYY-MM-DD.") from error

    if end < start:
        raise HTTPException(status_code=422, detail="Data final não pode ser anterior à data inicial.")


def _validate_regular_student(enrollment: str, student_store: StudentStore) -> None:
    """Validates that an enrollment belongs to a regular-regime student.

    Args:
        enrollment (str): Student enrollment.
        student_store (StudentStore): Injected student store.

    Returns:
        None: Raises HTTPException when invalid.
    """
    student = student_store.get(enrollment)
    if student is None:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")
    if student.get("regime") == "special":
        raise HTTPException(status_code=409, detail="Discentes de regime especial não podem solicitar licença.")


@router.post("/students/{enrollment}/leaves", response_model=LeaveResponse, status_code=201)
def create_leave(
    enrollment: str,
    body: LeaveRequest,
    leave_store: LeaveStore = Depends(get_leave_store),
    student_store: StudentStore = Depends(get_student_store),
):
    """Creates a leave request for a regular student.

    Args:
        enrollment (str): Student enrollment.
        body (LeaveRequest): Request data.
        leave_store (LeaveStore): Injected leave store.
        student_store (StudentStore): Injected student store.

    Returns:
        dict: Created leave data.
    """
    _validate_regular_student(enrollment=enrollment, student_store=student_store)
    _validate_period(start_date=body.start_date, end_date=body.end_date)
    leave = request_leave(
        enrollment=enrollment,
        justification=body.justification,
        start_date=body.start_date,
        end_date=body.end_date,
        store=leave_store,
    )
    return _with_discountable_days(vars(leave))


@router.get("/students/{enrollment}/leaves", response_model=list[LeaveResponse])
def list_by_enrollment(
    enrollment: str,
    leave_store: LeaveStore = Depends(get_leave_store),
):
    """Returns all leaves for a student.

    Args:
        enrollment (str): Student enrollment.
        leave_store (LeaveStore): Injected leave store.

    Returns:
        list[dict]: Leave requests for the student.
    """
    return [_with_discountable_days(leave) for leave in leave_store.list_by_enrollment(enrollment)]


@router.get("/leaves/pending", response_model=list[LeaveResponse])
def list_pending(
    leave_store: LeaveStore = Depends(get_leave_store),
):
    """Returns all leaves awaiting coordination decision.

    Args:
        leave_store (LeaveStore): Injected leave store.

    Returns:
        list[dict]: Pending leave requests.
    """
    return [_with_discountable_days(leave) for leave in leave_store.list_pending()]


@router.patch("/leaves/{leave_id}/decision", response_model=LeaveResponse)
def patch_decision(
    leave_id: str,
    body: DecisionRequest,
    leave_store: LeaveStore = Depends(get_leave_store),
):
    """Grants or rejects a leave request.

    Args:
        leave_id (str): Leave identifier.
        body (DecisionRequest): Decision, deadline counting flag, and reason.
        leave_store (LeaveStore): Injected leave store.

    Returns:
        dict: Decided leave data.
    """
    if body.decision not in {"granted", "rejected"}:
        raise HTTPException(status_code=422, detail="Decisão inválida. Use 'granted' ou 'rejected'.")

    leave = leave_store.get(leave_id)
    if leave is None:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada.")
    if leave.get("status") != "pending_coordination_decision":
        raise HTTPException(status_code=409, detail="Solicitação já foi decidida.")

    decided = decide_leave(
        leave_id=leave_id,
        decision=body.decision,
        counts_against_deadline=body.counts_against_deadline,
        decision_reason=body.decision_reason,
        store=leave_store,
    )
    return _with_discountable_days(vars(decided))
