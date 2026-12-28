from dataclasses import asdict
from typing import Literal

from fastapi import APIRouter, Depends, Header, status, HTTPException
from pydantic import BaseModel

from data.examining_boards import ExaminingBoardStore
from domain.examining_board import (
    confirm_examining_board_review,
    create_examining_board,
    reject_examining_board_review,
    validate_examining_board,
)
from api.program_config import get_program_config


class BoardMemberIn(BaseModel):
    """Payload for a board member."""

    name: str
    institution: str
    is_external: bool
    has_doctorate: bool


class ExaminingBoardIn(BaseModel):
    """Request body for POST /students/{enrollment}/examining-boards."""

    kind: Literal["qualification", "defense"]
    chair_advisor_id: str
    members: list[BoardMemberIn]
    has_co_advisor: bool = False


class BoardRejectIn(BaseModel):
    """Request body for POST /examining-boards/{id}/reject."""

    reason: str


router = APIRouter()
COORDINATION_ROLES = {"coordination", "coordinator"}


def require_advisor(x_actor_role: str = Header(default="advisor")) -> None:
    """Allows only an Advisor to submit a board draft."""
    if x_actor_role != "advisor":
        raise HTTPException(status_code=403, detail="Somente o orientador pode criar este rascunho.")


def require_coordination(x_actor_role: str = Header(default="coordinator")) -> None:
    """Allows only Coordination to review an examining board."""
    if x_actor_role not in COORDINATION_ROLES:
        raise HTTPException(status_code=403, detail="Somente a Coordenação pode revisar bancas.")


def get_examining_board_store() -> ExaminingBoardStore:
    """Dependency that returns a Firestore-backed ExaminingBoardStore."""
    return ExaminingBoardStore(use_firestore=True)


@router.post("/students/{enrollment}/examining-boards", status_code=status.HTTP_201_CREATED)
def post_examining_board(
    enrollment: str,
    body: ExaminingBoardIn,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    program_config: dict[str, object] = Depends(get_program_config),
    _: None = Depends(require_advisor),
):
    """Registers an Examining Board for the student identified by enrollment.

    The board starts with review_status "draft". Coordination must confirm it.
    """
    try:
        members_dict = [m.model_dump() if hasattr(m, "model_dump") else m.dict() for m in body.members]

        board = create_examining_board(
            enrollment=enrollment,
            kind=body.kind,
            chair_advisor_id=body.chair_advisor_id,
            members=members_dict,
            store=store,
            program_config=program_config,
            has_co_advisor=body.has_co_advisor,
        )
        return asdict(board)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/students/{enrollment}/examining-boards")
def get_examining_boards(
    enrollment: str,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    _: None = Depends(require_coordination),
):
    """Returns all Examining Boards registered for the student."""
    return store.list_by_enrollment(enrollment)


def _get_board_by_id_and_kind(
    examining_board_id: str,
    kind: str | None,
    store: ExaminingBoardStore,
) -> dict:
    """Returns an ExaminingBoard, optionally requiring the requested kind.

    Args:
        examining_board_id (str): Examining board identifier.
        store (ExaminingBoardStore): Examining board persistence interface.
        kind (str | None): Required examination kind.

    Returns:
        board (dict): Persisted examining board.
    """
    board = store.get(examining_board_id)
    is_wrong_kind = kind is not None and board is not None and board.get("kind") != kind
    if board is None or is_wrong_kind:
        raise HTTPException(status_code=404, detail="Banca examinadora não encontrada.")
    return board


def _validate_existing_examining_board(
    examining_board_id: str,
    kind: str | None,
    store: ExaminingBoardStore,
    program_config: dict[str, object],
) -> dict:
    """Validates an ExaminingBoard before Coordination confirms it.

    Args:
        examining_board_id (str): Examining board identifier.
        kind (str | None): Required examination kind.
        store (ExaminingBoardStore): Examining board persistence interface.
        program_config (dict[str, object]): Program policy configuration.

    Returns:
        validation_result (dict): Validation status and human-readable messages.
    """
    board = _get_board_by_id_and_kind(examining_board_id=examining_board_id, kind=kind, store=store)
    validation_result = validate_examining_board(
        kind=board.get("kind", ""),
        members=board.get("members", []),
        program_config=program_config,
        chair_advisor_id=board.get("chair_advisor_id", ""),
        has_co_advisor=bool(board.get("has_co_advisor")),
    )
    return asdict(validation_result)


@router.post("/examining-boards/{examining_board_id}/validate")
def validate_existing_examining_board(
    examining_board_id: str,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    program_config: dict[str, object] = Depends(get_program_config),
    _: None = Depends(require_coordination),
) -> dict:
    """Validates an ExaminingBoard before Coordination confirms it."""
    return _validate_existing_examining_board(
        examining_board_id=examining_board_id,
        kind=None,
        store=store,
        program_config=program_config,
    )


@router.post("/examinations/{kind}/boards/{examining_board_id}/validate")
def validate_examination_board_alias(
    kind: Literal["qualification", "defense"],
    examining_board_id: str,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    program_config: dict[str, object] = Depends(get_program_config),
    _: None = Depends(require_coordination),
) -> dict:
    """Validates an ExaminingBoard through the consolidated Exames namespace."""
    return _validate_existing_examining_board(
        examining_board_id=examining_board_id,
        kind=kind,
        store=store,
        program_config=program_config,
    )


@router.post("/examining-boards/{examining_board_id}/confirm")
def confirm_examining_board(
    examining_board_id: str,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Confirms an ExaminingBoard, setting its review_status to confirmed."""
    board = _get_board_by_id_and_kind(examining_board_id=examining_board_id, kind=None, store=store)
    try:
        updated = confirm_examining_board_review(board)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return store.update(examining_board_id, {"review_status": updated["review_status"]})


@router.post("/examinations/{kind}/boards/{examining_board_id}/confirm")
def confirm_examination_board_alias(
    kind: Literal["qualification", "defense"],
    examining_board_id: str,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Confirms an ExaminingBoard through the consolidated Exames namespace."""
    board = _get_board_by_id_and_kind(examining_board_id=examining_board_id, kind=kind, store=store)
    try:
        updated = confirm_examining_board_review(board)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return store.update(examining_board_id, {"review_status": updated["review_status"]})


@router.post("/examining-boards/{examining_board_id}/reject")
def reject_examining_board(
    examining_board_id: str,
    body: BoardRejectIn,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Rejects an ExaminingBoard with a human-readable reason."""
    board = _get_board_by_id_and_kind(examining_board_id=examining_board_id, kind=None, store=store)
    try:
        updated = reject_examining_board_review(board, body.reason)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return store.update(
        examining_board_id,
        {"review_status": updated["review_status"], "rejection_reason": updated["rejection_reason"]},
    )


@router.post("/examinations/{kind}/boards/{examining_board_id}/reject")
def reject_examination_board_alias(
    kind: Literal["qualification", "defense"],
    examining_board_id: str,
    body: BoardRejectIn,
    store: ExaminingBoardStore = Depends(get_examining_board_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Rejects an ExaminingBoard through the consolidated Exames namespace."""
    board = _get_board_by_id_and_kind(examining_board_id=examining_board_id, kind=kind, store=store)
    try:
        updated = reject_examining_board_review(board, body.reason)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return store.update(
        examining_board_id,
        {"review_status": updated["review_status"], "rejection_reason": updated["rejection_reason"]},
    )
