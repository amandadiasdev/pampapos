"""FastAPI router and schemas for DeadlineExtension lifecycle management.

Exposes endpoints for students to request deadline extensions, advisors to
register opinions, and coordination to grant or reject requests.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from data.deadline_extensions import DeadlineExtensionStore
from data.program_config import ProgramConfigStore
from data.students import StudentStore
from domain.deadline_extension import (
    add_advisor_opinion,
    decide_deadline_extension,
    request_deadline_extension,
)

router = APIRouter(tags=["Deadline Extensions"])


def get_deadline_extension_store() -> DeadlineExtensionStore:
    """Provides the Firestore-backed deadline extension store.

    Returns:
        store (DeadlineExtensionStore): The deadline extension data-layer store.
    """
    return DeadlineExtensionStore()


def get_student_store() -> StudentStore:
    """Provides the Firestore-backed student store.

    Returns:
        store (StudentStore): The student data-layer store.
    """
    return StudentStore()


def get_program_config() -> dict:
    """Provides the active program configuration using in-memory defaults.

    Returns:
        config (dict): Active program configuration.
    """
    return ProgramConfigStore(use_firestore=False).get()


class CreateDeadlineExtensionRequest(BaseModel):
    """Schema for requesting a deadline extension."""

    justification: str
    updated_study_plan: str


class AdvisorOpinionRequest(BaseModel):
    """Schema for registering an advisor opinion."""

    advisor_opinion: str


class DecisionRequest(BaseModel):
    """Schema for the coordination decision."""

    decision: str
    decision_reason: str


class DeadlineExtensionResponse(BaseModel):
    """Schema representing a deadline extension in API responses."""

    deadline_extension_id: str
    enrollment: str
    justification: str
    advisor_opinion: str
    updated_study_plan: str
    status: str
    decision_reason: str
    created_at: str
    decided_at: str | None


@router.post("/students/{enrollment}/deadline-extensions", response_model=DeadlineExtensionResponse, status_code=201)
def create_deadline_extension(
    enrollment: str,
    body: CreateDeadlineExtensionRequest,
    extension_store: DeadlineExtensionStore = Depends(get_deadline_extension_store),
    student_store: StudentStore = Depends(get_student_store),
):
    """Creates a deadline extension request for a student.

    Args:
        enrollment (str): The student enrollment identifier.
        body (CreateDeadlineExtensionRequest): Justification and updated study plan.
        extension_store (DeadlineExtensionStore): Injected extension store.
        student_store (StudentStore): Injected student store.

    Returns:
        dict: The created deadline extension data.
    """
    student = student_store.get(enrollment)
    if student is None:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")
    if student.get("regime") == "special":
        raise HTTPException(status_code=409, detail="Discentes de regime especial não podem solicitar prorrogação.")

    extension = request_deadline_extension(
        enrollment=enrollment,
        justification=body.justification,
        updated_study_plan=body.updated_study_plan,
        store=extension_store,
    )
    return vars(extension)


@router.patch("/deadline-extensions/{deadline_extension_id}/advisor-opinion", response_model=DeadlineExtensionResponse)
def patch_advisor_opinion(
    deadline_extension_id: str,
    body: AdvisorOpinionRequest,
    extension_store: DeadlineExtensionStore = Depends(get_deadline_extension_store),
):
    """Registers the advisor opinion on a deadline extension request.

    Args:
        deadline_extension_id (str): The extension identifier.
        body (AdvisorOpinionRequest): The advisor opinion text.
        extension_store (DeadlineExtensionStore): Injected extension store.

    Returns:
        dict: The updated deadline extension data.
    """
    extension_data = extension_store.get(deadline_extension_id)
    if extension_data is None:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada.")
    if extension_data.get("status") != "pending_advisor_opinion":
        raise HTTPException(status_code=409, detail="Solicitação já tem parecer do orientador.")

    extension = add_advisor_opinion(
        deadline_extension_id=deadline_extension_id,
        advisor_opinion=body.advisor_opinion,
        store=extension_store,
    )
    return vars(extension)


@router.get("/deadline-extensions/pending", response_model=list[DeadlineExtensionResponse])
def list_pending(
    extension_store: DeadlineExtensionStore = Depends(get_deadline_extension_store),
):
    """Returns all deadline extensions awaiting coordination decision.

    Args:
        extension_store (DeadlineExtensionStore): Injected extension store.

    Returns:
        list[dict]: Extensions with pending_coordination_decision status.
    """
    return extension_store.list_pending()


@router.patch("/deadline-extensions/{deadline_extension_id}/decision", response_model=DeadlineExtensionResponse)
def patch_decision(
    deadline_extension_id: str,
    body: DecisionRequest,
    extension_store: DeadlineExtensionStore = Depends(get_deadline_extension_store),
    student_store: StudentStore = Depends(get_student_store),
    program_config: dict = Depends(get_program_config),
):
    """Grants or rejects a deadline extension request.

    Args:
        deadline_extension_id (str): The extension identifier.
        body (DecisionRequest): Decision (granted or rejected) and reason.
        extension_store (DeadlineExtensionStore): Injected extension store.
        student_store (StudentStore): Injected student store.
        program_config (dict): Active program configuration.

    Returns:
        dict: The decided deadline extension data.
    """
    if body.decision not in {"granted", "rejected"}:
        raise HTTPException(status_code=422, detail="Decisão inválida. Use 'granted' ou 'rejected'.")

    extension_data = extension_store.get(deadline_extension_id)
    if extension_data is None:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada.")
    if extension_data.get("status") != "pending_coordination_decision":
        raise HTTPException(status_code=409, detail="Solicitação ainda não tem parecer do orientador.")

    extension = decide_deadline_extension(
        deadline_extension_id=deadline_extension_id,
        decision=body.decision,
        decision_reason=body.decision_reason,
        deadline_extension_store=extension_store,
        student_store=student_store,
        program_config=program_config,
    )
    return vars(extension)


@router.get("/students/{enrollment}/deadline-extensions", response_model=list[DeadlineExtensionResponse])
def list_by_enrollment(
    enrollment: str,
    extension_store: DeadlineExtensionStore = Depends(get_deadline_extension_store),
):
    """Returns all deadline extensions for a student.

    Args:
        enrollment (str): The student enrollment identifier.
        extension_store (DeadlineExtensionStore): Injected extension store.

    Returns:
        list[dict]: All deadline extensions for the enrollment.
    """
    return extension_store.list_by_enrollment(enrollment)
