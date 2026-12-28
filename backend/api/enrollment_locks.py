"""FastAPI router and schemas for EnrollmentLock request management.

Exposes endpoints for regular students to request enrollment locks and for
coordination to grant or reject those requests.
"""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from data.enrollment_locks import EnrollmentLockStore
from data.students import StudentStore
from domain.enrollment_lock import decide_enrollment_lock, request_enrollment_lock

router = APIRouter(tags=["Enrollment Locks"])


def get_enrollment_lock_store() -> EnrollmentLockStore:
    """Provides the Firestore-backed enrollment lock store.

    Returns:
        store (EnrollmentLockStore): The enrollment lock data-layer store.
    """
    return EnrollmentLockStore()


def get_student_store() -> StudentStore:
    """Provides the Firestore-backed student store.

    Returns:
        store (StudentStore): The student data-layer store.
    """
    return StudentStore()


class EnrollmentLockRequest(BaseModel):
    """Schema for requesting an enrollment lock."""

    justification: str
    start_date: str
    end_date: str


class DecisionRequest(BaseModel):
    """Schema for the coordination decision."""

    decision: str
    decision_reason: str


class EnrollmentLockResponse(BaseModel):
    """Schema representing an enrollment lock in API responses."""

    enrollment_lock_id: str
    enrollment: str
    justification: str
    start_date: str
    end_date: str
    status: str
    decision_reason: str
    decided_at: str | None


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
        raise HTTPException(status_code=409, detail="Discentes de regime especial não podem solicitar trancamento.")


@router.post("/students/{enrollment}/enrollment-locks", response_model=EnrollmentLockResponse, status_code=201)
def create_enrollment_lock(
    enrollment: str,
    body: EnrollmentLockRequest,
    lock_store: EnrollmentLockStore = Depends(get_enrollment_lock_store),
    student_store: StudentStore = Depends(get_student_store),
):
    """Creates an enrollment lock request for a regular student.

    Args:
        enrollment (str): Student enrollment.
        body (EnrollmentLockRequest): Request data.
        lock_store (EnrollmentLockStore): Injected enrollment lock store.
        student_store (StudentStore): Injected student store.

    Returns:
        dict: Created enrollment lock data.
    """
    _validate_regular_student(enrollment=enrollment, student_store=student_store)
    _validate_period(start_date=body.start_date, end_date=body.end_date)
    enrollment_lock = request_enrollment_lock(
        enrollment=enrollment,
        justification=body.justification,
        start_date=body.start_date,
        end_date=body.end_date,
        store=lock_store,
    )
    return vars(enrollment_lock)


@router.get("/students/{enrollment}/enrollment-locks", response_model=list[EnrollmentLockResponse])
def list_by_enrollment(
    enrollment: str,
    lock_store: EnrollmentLockStore = Depends(get_enrollment_lock_store),
):
    """Returns all enrollment locks for a student.

    Args:
        enrollment (str): Student enrollment.
        lock_store (EnrollmentLockStore): Injected enrollment lock store.

    Returns:
        list[dict]: Enrollment lock requests for the student.
    """
    return lock_store.list_by_enrollment(enrollment)


@router.get("/enrollment-locks/pending", response_model=list[EnrollmentLockResponse])
def list_pending(
    lock_store: EnrollmentLockStore = Depends(get_enrollment_lock_store),
):
    """Returns all enrollment locks awaiting coordination decision.

    Args:
        lock_store (EnrollmentLockStore): Injected enrollment lock store.

    Returns:
        list[dict]: Pending enrollment lock requests.
    """
    return lock_store.list_pending()


@router.patch("/enrollment-locks/{enrollment_lock_id}/decision", response_model=EnrollmentLockResponse)
def patch_decision(
    enrollment_lock_id: str,
    body: DecisionRequest,
    lock_store: EnrollmentLockStore = Depends(get_enrollment_lock_store),
):
    """Grants or rejects an enrollment lock request.

    Args:
        enrollment_lock_id (str): Enrollment lock identifier.
        body (DecisionRequest): Decision and reason.
        lock_store (EnrollmentLockStore): Injected enrollment lock store.

    Returns:
        dict: Decided enrollment lock data.
    """
    if body.decision not in {"granted", "rejected"}:
        raise HTTPException(status_code=422, detail="Decisão inválida. Use 'granted' ou 'rejected'.")

    enrollment_lock = lock_store.get(enrollment_lock_id)
    if enrollment_lock is None:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada.")
    if enrollment_lock.get("status") != "pending_coordination_decision":
        raise HTTPException(status_code=409, detail="Solicitação já foi decidida.")

    decided = decide_enrollment_lock(
        enrollment_lock_id=enrollment_lock_id,
        decision=body.decision,
        decision_reason=body.decision_reason,
        store=lock_store,
    )
    return vars(decided)
