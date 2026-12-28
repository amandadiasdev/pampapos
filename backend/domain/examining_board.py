import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, asdict


@dataclass
class BoardMember:
    name: str
    institution: str
    is_external: bool
    has_doctorate: bool


@dataclass
class ExaminingBoard:
    examining_board_id: str
    enrollment: str
    kind: str
    chair_advisor_id: str
    members: list[BoardMember]
    has_co_advisor: bool
    created_at: str
    rejection_reason: str | None = None
    review_status: str = "draft"


@dataclass
class BoardValidationResult:
    """Describes whether an examining board satisfies the normative constraints."""

    is_valid: bool
    messages: list[str]


def validate_examining_board(
    kind: str,
    members: list[dict],
    program_config: dict | None = None,
    chair_advisor_id: str = "",
    has_co_advisor: bool = False,
) -> BoardValidationResult:
    """Validates an examining board composition without persisting it.

    Args:
        kind (str): Either qualification or defense.
        members (list[dict]): Board member payloads.
        program_config (dict | None): Program policy with defense board requirements.

    Returns:
        validation_result (BoardValidationResult): Validation status and human-readable messages.
    """
    defense_requirements = (program_config or {}).get("defense_requirements", {})
    min_doctors = defense_requirements.get("min_doctors", 3)
    min_external_members = defense_requirements.get("min_external_members", 1)
    min_base_members = defense_requirements.get("min_members", min_doctors)
    requires_extra_member = defense_requirements.get("requires_coadvisor_extra_member", True)
    messages = []

    if kind == "defense":
        min_members = max(min_base_members, 4) if has_co_advisor and requires_extra_member else min_base_members
        member_count = len(members)
        doctor_count = sum(1 for member in members if member.get("has_doctorate"))
        external_count = sum(1 for member in members if member.get("is_external"))
        if doctor_count < min_doctors:
            messages.append("A banca de defesa precisa ter pelo menos três doutores.")
        if member_count < min_members:
            if has_co_advisor:
                messages.append("A banca de defesa com coorientador precisa ter pelo menos quatro integrantes.")
            else:
                messages.append(f"A banca de defesa precisa ter pelo menos {min_members} integrantes.")
        if external_count < min_external_members:
            messages.append(f"A banca de defesa precisa ter pelo menos {min_external_members} membro externo.")
        if not chair_advisor_id.strip():
            messages.append("A banca de defesa precisa informar o orientador presidente.")

    validation_result = BoardValidationResult(is_valid=len(messages) == 0, messages=messages)
    return validation_result


def create_examining_board(
    enrollment: str,
    kind: str,
    chair_advisor_id: str,
    members: list[dict],
    store: object,
    program_config: dict | None = None,
    has_co_advisor: bool = False,
) -> ExaminingBoard:
    """Creates an ExaminingBoard after validating composition rules.

    Args:
        enrollment (str): Student enrollment.
        kind (str): Either qualification or defense.
        chair_advisor_id (str): Advisor who chairs the board.
        members (list[dict]): Board member payloads.
        store (object): ExaminingBoard persistence interface.
        program_config (dict | None): Program policy with defense board requirements.

    Returns:
        examining_board (ExaminingBoard): Created board.
    """
    board_members = [
        BoardMember(
            name=m.get("name"),
            institution=m.get("institution"),
            is_external=m.get("is_external"),
            has_doctorate=m.get("has_doctorate"),
        )
        for m in members
    ]

    validation_result = validate_examining_board(
        kind=kind,
        members=members,
        program_config=program_config,
        chair_advisor_id=chair_advisor_id,
        has_co_advisor=has_co_advisor,
    )
    if not validation_result.is_valid:
        raise ValueError(validation_result.messages[0])

    examining_board = ExaminingBoard(
        examining_board_id=str(uuid.uuid4()),
        enrollment=enrollment,
        kind=kind,
        chair_advisor_id=chair_advisor_id,
        members=board_members,
        has_co_advisor=has_co_advisor,
        created_at=datetime.now(timezone.utc).isoformat(),
    )

    store.save(asdict(examining_board))

    return examining_board


def confirm_examining_board_review(board: dict) -> dict:
    """Confirms a draft ExaminingBoard after Coordination review."""
    if board.get("review_status") != "draft":
        raise ValueError(f"Only a draft board can be confirmed; received '{board.get('review_status')}'.")
    board["review_status"] = "confirmed"
    board["rejection_reason"] = None
    return board


def reject_examining_board_review(board: dict, reason: str) -> dict:
    """Rejects a draft ExaminingBoard with a non-empty reason."""
    if board.get("review_status") != "draft":
        raise ValueError(f"Only a draft board can be rejected; received '{board.get('review_status')}'.")
    normalized_reason = reason.strip()
    if not normalized_reason:
        raise ValueError("Rejection reason cannot be empty.")
    board["review_status"] = "rejected"
    board["rejection_reason"] = normalized_reason
    return board
