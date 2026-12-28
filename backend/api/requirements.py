"""FastAPI router and schemas for configurable NormativeInstructions and Requirements."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from data.normative_instructions import NormativeInstructionStore
from data.requirements import RequirementStore
from domain.normative_instruction import create_normative_instruction
from domain.requirement import create_requirement

router = APIRouter(prefix="/requirements", tags=["Requirements"])


class CreateNormativeInstructionRequest(BaseModel):
    """Schema representing the request payload to create a NormativeInstruction."""

    code: str
    title: str
    summary: str
    effective_from: str | None = None


class CreateRequirementRequest(BaseModel):
    """Schema representing the request payload to create a Requirement."""

    normative_instruction_id: str
    requirement_type: str
    parameters: dict[str, Any]
    applies_to_events: list[str]
    stage_template_id: str | None = None


def get_normative_instruction_store() -> NormativeInstructionStore:
    """Provides the NormativeInstruction data-layer store.

    Args:
        None.

    Returns:
        store (NormativeInstructionStore): Firestore-backed NormativeInstruction store.
    """
    store = NormativeInstructionStore()
    return store


def get_requirement_store() -> RequirementStore:
    """Provides the Requirement data-layer store.

    Args:
        None.

    Returns:
        store (RequirementStore): Firestore-backed Requirement store.
    """
    store = RequirementStore()
    return store


def seed_initial_requirements(normative_store: NormativeInstructionStore, requirement_store: RequirementStore) -> None:
    """Seeds initial NormativeInstructions and Requirements when both stores are empty.

    Args:
        normative_store (NormativeInstructionStore): NormativeInstruction store.
        requirement_store (RequirementStore): Requirement store.

    Returns:
        None.
    """
    has_normatives = len(normative_store.list(include_inactive=True)) > 0
    has_requirements = len(requirement_store.list(include_inactive=True)) > 0
    if has_normatives or has_requirements:
        return

    normative_instruction = create_normative_instruction(
        code="IN IV",
        title="Da Defesa de Dissertação",
        summary="Define exigências mínimas para defesa e conclusão do mestrado.",
        effective_from=None,
    )
    normative_store.save(normative_instruction)
    requirement = create_requirement(
        normative_instruction_id=normative_instruction["normative_instruction_id"],
        requirement_type="minimum_total_credits",
        parameters={"minimum": 24},
        applies_to_events=["defense", "conclusion"],
    )
    requirement_store.save(requirement)


@router.get("/normative-instructions")
def list_normative_instructions(
    normative_store: NormativeInstructionStore = Depends(get_normative_instruction_store),
    requirement_store: RequirementStore = Depends(get_requirement_store),
) -> list[dict[str, Any]]:
    """Lists active NormativeInstructions, seeding initial records when needed.

    Args:
        normative_store (NormativeInstructionStore): Injected NormativeInstruction store.
        requirement_store (RequirementStore): Injected Requirement store.

    Returns:
        normative_instructions (list[dict[str, Any]]): Active NormativeInstruction records.
    """
    seed_initial_requirements(normative_store=normative_store, requirement_store=requirement_store)
    normative_instructions = normative_store.list()
    return normative_instructions


@router.post("/normative-instructions", status_code=201)
def post_normative_instruction(
    body: CreateNormativeInstructionRequest,
    normative_store: NormativeInstructionStore = Depends(get_normative_instruction_store),
) -> dict[str, Any]:
    """Creates a NormativeInstruction.

    Args:
        body (CreateNormativeInstructionRequest): NormativeInstruction payload.
        normative_store (NormativeInstructionStore): Injected NormativeInstruction store.

    Returns:
        normative_instruction (dict[str, Any]): Saved NormativeInstruction record.
    """
    normative_instruction = create_normative_instruction(
        code=body.code,
        title=body.title,
        summary=body.summary,
        effective_from=body.effective_from,
    )
    saved_normative_instruction = normative_store.save(normative_instruction)
    return saved_normative_instruction


@router.patch("/normative-instructions/{normative_instruction_id}")
def patch_normative_instruction(
    normative_instruction_id: str,
    body: CreateNormativeInstructionRequest,
    normative_store: NormativeInstructionStore = Depends(get_normative_instruction_store),
) -> dict[str, Any]:
    """Updates a NormativeInstruction.

    Args:
        normative_instruction_id (str): NormativeInstruction identifier.
        body (CreateNormativeInstructionRequest): Updated NormativeInstruction payload.
        normative_store (NormativeInstructionStore): Injected NormativeInstruction store.

    Returns:
        normative_instruction (dict[str, Any]): Updated NormativeInstruction record.
    """
    normative_instruction = normative_store.update(
        normative_instruction_id=normative_instruction_id,
        values={
            "code": body.code,
            "title": body.title,
            "summary": body.summary,
            "effective_from": body.effective_from,
        },
    )
    if normative_instruction is None:
        raise HTTPException(status_code=404, detail="Instrução normativa não encontrada.")
    return normative_instruction


@router.post("/normative-instructions/{normative_instruction_id}/deactivate")
def deactivate_normative_instruction(
    normative_instruction_id: str,
    normative_store: NormativeInstructionStore = Depends(get_normative_instruction_store),
) -> dict[str, Any]:
    """Deactivates a NormativeInstruction without deleting it.

    Args:
        normative_instruction_id (str): NormativeInstruction identifier.
        normative_store (NormativeInstructionStore): Injected NormativeInstruction store.

    Returns:
        normative_instruction (dict[str, Any]): Deactivated NormativeInstruction record.
    """
    normative_instruction = normative_store.update(
        normative_instruction_id=normative_instruction_id,
        values={"active": False},
    )
    if normative_instruction is None:
        raise HTTPException(status_code=404, detail="Instrução normativa não encontrada.")
    return normative_instruction


@router.post("", status_code=201)
def post_requirement(
    body: CreateRequirementRequest,
    requirement_store: RequirementStore = Depends(get_requirement_store),
) -> dict[str, Any]:
    """Creates a Requirement.

    Args:
        body (CreateRequirementRequest): Requirement payload.
        requirement_store (RequirementStore): Injected Requirement store.

    Returns:
        requirement (dict[str, Any]): Saved Requirement record.
    """
    try:
        requirement = create_requirement(
            normative_instruction_id=body.normative_instruction_id,
            requirement_type=body.requirement_type,
            parameters=body.parameters,
            applies_to_events=body.applies_to_events,
            stage_template_id=body.stage_template_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    saved_requirement = requirement_store.save(requirement)
    return saved_requirement


@router.get("")
def list_requirements(
    requirement_store: RequirementStore = Depends(get_requirement_store),
) -> list[dict[str, Any]]:
    """Lists active Requirements.

    Args:
        requirement_store (RequirementStore): Injected Requirement store.

    Returns:
        requirements (list[dict[str, Any]]): Active Requirement records.
    """
    requirements = requirement_store.list()
    return requirements


@router.patch("/{requirement_id}")
def patch_requirement(
    requirement_id: str,
    body: CreateRequirementRequest,
    requirement_store: RequirementStore = Depends(get_requirement_store),
) -> dict[str, Any]:
    """Updates a Requirement.

    Args:
        requirement_id (str): Requirement identifier.
        body (CreateRequirementRequest): Updated Requirement payload.
        requirement_store (RequirementStore): Injected Requirement store.

    Returns:
        requirement (dict[str, Any]): Updated Requirement record.
    """
    try:
        create_requirement(
            normative_instruction_id=body.normative_instruction_id,
            requirement_type=body.requirement_type,
            parameters=body.parameters,
            applies_to_events=body.applies_to_events,
            stage_template_id=body.stage_template_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    requirement = requirement_store.update(
        requirement_id=requirement_id,
        values={
            "normative_instruction_id": body.normative_instruction_id,
            "requirement_type": body.requirement_type,
            "parameters": body.parameters,
            "applies_to_events": body.applies_to_events,
            "stage_template_id": body.stage_template_id,
        },
    )
    if requirement is None:
        raise HTTPException(status_code=404, detail="Exigência não encontrada.")
    return requirement


@router.post("/{requirement_id}/deactivate")
def deactivate_requirement(
    requirement_id: str,
    requirement_store: RequirementStore = Depends(get_requirement_store),
) -> dict[str, Any]:
    """Deactivates a Requirement without deleting it.

    Args:
        requirement_id (str): Requirement identifier.
        requirement_store (RequirementStore): Injected Requirement store.

    Returns:
        requirement (dict[str, Any]): Deactivated Requirement record.
    """
    requirement = requirement_store.update(requirement_id=requirement_id, values={"active": False})
    if requirement is None:
        raise HTTPException(status_code=404, detail="Exigência não encontrada.")
    return requirement
