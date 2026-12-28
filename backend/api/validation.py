"""Validation router: pending creditable activities and coordination decisions.

Thin router delegating to domain/validation.py; eligibility detail comes from
the engine through the domain layer. Cross-cutting concerns (authorization,
audit) are woven by aspects on the domain command, never here. Authentication is
out of scope this sprint (PRD #2): the acting Role arrives via request headers
(X-Actor-Role / X-Actor-Id) and is published to the aspects through contextvars.
"""

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

from api.program_config import get_program_config
from aspects.authorization import AuthorizationError
from aspects.context import set_current_actor
from data.validation import ActivityStore
from domain.validation import ValidationCommands, check_eligibility


def get_validation_store() -> ActivityStore:
    """Provides the validation data-layer store; tests and integration override this.

    Returns:
        store (ActivityStore): The Firestore-backed validation store.
    """
    return ActivityStore()


async def set_request_actor(
    x_actor_id: str = Header(default="coord-1", alias="X-Actor-Id"),
    x_actor_role: str = Header(default="coordination", alias="X-Actor-Role"),
    x_role: str = Header(default=None, alias="X-Role"),
) -> None:
    """Publishes the acting person and Role from request headers to the aspects (ADR 0007)."""
    role = x_role if x_role else x_actor_role
    set_current_actor(actor_id=x_actor_id, roles=[role])


class EligibilityDetail(BaseModel):
    """Per-condition eligibility breakdown inferred by the engine."""

    verdict: bool
    conditions: dict[str, bool]


class ValidationDecisionRequest(BaseModel):
    """Coordination's decision over one pending activity."""

    decision: str
    justification: str = ""


class ValidationResultResponse(BaseModel):
    """Outcome recorded for the activity after a validation decision."""

    activity_id: str
    status: str
    score: float


class PendingActivityResponse(BaseModel):
    """One pending activity with its eligibility detail for the validation screen."""

    activity_id: str
    type: str
    title: str = ""
    year: int
    has_proof: bool
    observation: str = ""
    assessments: dict[str, object]
    eligibility: EligibilityDetail


router = APIRouter()


@router.get("/activities/pending", response_model=list[PendingActivityResponse])
def list_pending_activities(
    store: ActivityStore = Depends(get_validation_store),
    program_config: dict[str, object] = Depends(get_program_config),
) -> list[dict]:
    """Lists pending creditable activities with their inferred eligibility detail.

    Args:
        store (ActivityStore): Injected validation data-layer store.

    Returns:
        pending_activities (list[dict]): Activities plus {"eligibility": detail}.
    """
    pending_activities = []
    for activity in store.list_pending():
        eligibility = check_eligibility(activity=activity, program_config=program_config)
        if not eligibility.get("verdict"):
            continue
        pending_activities.append(
            dict(
                activity,
                has_proof=bool(activity.get("proof_path")),
                eligibility=eligibility,
            )
        )
    return pending_activities


# Woven by aspects (authorization + audit) on ValidationCommands.validate (see domain/validation.py).
@router.post("/activities/{activity_id}/validation", response_model=ValidationResultResponse)
def record_validation_decision(
    activity_id: str,
    request: ValidationDecisionRequest,
    store: ActivityStore = Depends(get_validation_store),
    program_config: dict[str, object] = Depends(get_program_config),
    _actor: None = Depends(set_request_actor),
) -> dict:
    """Records coordination's accept/reject decision for one activity.

    Args:
        activity_id (str): Activity under validation.
        request (ValidationDecisionRequest): The decision body.
        store (ActivityStore): Injected validation data-layer store.
        _actor (None): Dependency that binds the acting Role for the aspects.

    Returns:
        validation_result (dict): The recorded activity id, status, and score.
    """
    commands = ValidationCommands(store=store, program_config=program_config)
    try:
        validation_result = commands.validate(
            activity_id=activity_id, decision=request.decision, justification=request.justification
        )
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied))
    except ValueError as refusal:
        raise HTTPException(status_code=409, detail=str(refusal))
    return validation_result


class EligibilityConditionModel(BaseModel):
    code: str
    is_met: bool
    message: str


class EligibilityPreviewModel(BaseModel):
    activity_id: str
    is_eligible: bool
    conditions: list[EligibilityConditionModel]


@router.get("/creditable-activities/{activity_id}/eligibility-preview", response_model=EligibilityPreviewModel)
def get_eligibility_preview(
    activity_id: str,
    store: ActivityStore = Depends(get_validation_store),
    program_config: dict[str, object] = Depends(get_program_config),
    _actor: None = Depends(set_request_actor),
):
    """Infers and returns the eligibility preview for a creditable activity."""
    try:
        from domain.validation import preview_creditable_activity_eligibility
        preview = preview_creditable_activity_eligibility(
            activity_id=activity_id, store=store, program_config=program_config
        )
        return preview
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
