"""Router for examination scheduling (qualification and defense).

Join points: confirm and reject schedule routes are guarded by the eligibility
service (injected dependency) and the authorization aspect (Coordination role).
Weaving: dependency injection via FastAPI's Depends.
"""

from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel

from api.defense import get_defense_service
from api.defense import _has_qualifying_production, _load_credits
from api.program_config import get_program_config
from data.checklists import ChecklistStore
from data.examination_schedules import ExaminationScheduleStore
from data.milestones import MilestoneStore
from data.productions import ProductionStore
from data.defense_records import DefenseRecordStore
from data.final_versions import FinalVersionStore
from data.requirements import RequirementStore
from data.examining_boards import ExaminingBoardStore
from data.credits import CreditStore
from domain.examination_schedule import (
    confirm_examination_schedule,
    create_examination_schedule,
    reject_reviewed_record,
)
from domain.defense_record import record_defense_result
from domain.final_version import deliver_final_version
from domain.event_eligibility import infer_event_eligibility
from knowledge.credit_rules import assemble_credit_facts
from knowledge.defense_rules import assemble_defense_facts
from knowledge.milestone_rules import assemble_milestone_facts


class ExaminationScheduleIn(BaseModel):
    """Request body for POST /students/{enrollment}/examinations/{kind}/schedule."""

    scheduled_at: str
    location: str
    title: str


class RejectIn(BaseModel):
    """Request body for reject endpoints."""

    reason: str


class ExaminationResultIn(BaseModel):
    """Request body for POST /students/{enrollment}/examinations/{kind}/result."""

    examining_board_id: str
    scheduled_date: str
    result: Literal["approved", "not_approved"]


class ExaminationResultWithStudentIn(ExaminationResultIn):
    """Request body for POST /examinations/{kind}/results."""

    student_id: str


class FinalVersionIn(BaseModel):
    """Request body for POST /students/{enrollment}/examinations/{kind}/final-version."""

    proof_path: str


class FinalVersionWithStudentIn(FinalVersionIn):
    """Request body for POST /examinations/defense/final-version."""

    student_id: str


class EligibilityService:
    """Interface for inferring defense or qualification eligibility.

    Join point: every confirm-schedule call.
    Advice (before): check eligibility before allowing confirmation.
    Weaving: FastAPI dependency injection via get_eligibility_service.
    """

    def infer(self, enrollment: str, event: str) -> dict:
        """Infers whether a student is eligible for the given examination event.

        Args:
            enrollment (str): Student enrollment identifier.
            event (str): "qualification" or "defense".

        Returns:
            result (dict): {"eligible": bool, "conditions": dict}
        """
        raise NotImplementedError


class DefaultEligibilityService(EligibilityService):
    """Production eligibility service using the logic engine and student data."""

    def __init__(
        self,
        defense_service: object,
        checklist_store: ChecklistStore,
        requirement_store: RequirementStore,
        config: dict[str, object],
        credit_store: object,
        milestone_store: object,
        production_store: object,
    ) -> None:
        self.defense_service = defense_service
        self.checklist_store = checklist_store
        self.requirement_store = requirement_store
        self.config = config
        self.credit_store = credit_store
        self.milestone_store = milestone_store
        self.production_store = production_store

    def infer(self, enrollment: str, event: str) -> dict:
        """Infers eligibility for the given event from registered student data."""
        if event == "defense":
            result = self.defense_service.check(enrollment=enrollment)
            return {
                "eligible": result.get("verdict") is True,
                "conditions": result.get("conditions", {}),
            }
        if event == "qualification":
            return _infer_event_eligibility(
                enrollment=enrollment,
                event=event,
                checklist_store=self.checklist_store,
                requirement_store=self.requirement_store,
                config=self.config,
                credit_store=self.credit_store,
                milestone_store=self.milestone_store,
                production_store=self.production_store,
            )
        return {"eligible": False, "conditions": {"reason": f"Tipo de exame desconhecido: {event}"}}


def _build_event_facts(
    enrollment: str,
    config: dict[str, object],
    credit_store: object,
    milestone_store: object,
    production_store: object,
) -> list[tuple]:
    """Builds the fact base used by event eligibility checks."""
    credits = _load_credits(store=credit_store, enrollment=enrollment)
    credit_facts = assemble_credit_facts(student_id=enrollment, credits=credits, program_config=config)
    milestone_facts = assemble_milestone_facts(
        student_id=enrollment,
        milestones=milestone_store.list_by_enrollment(enrollment=enrollment),
    )
    has_qualis = _has_qualifying_production(
        store=production_store,
        enrollment=enrollment,
        config=config,
    )
    event_facts = assemble_defense_facts(
        student_id=enrollment,
        credit_facts=credit_facts,
        milestone_facts=milestone_facts,
        has_qualis_a4_or_patent=has_qualis,
    )
    return event_facts


def _infer_event_eligibility(
    enrollment: str,
    event: str,
    checklist_store: ChecklistStore,
    requirement_store: RequirementStore,
    config: dict[str, object],
    credit_store: object,
    milestone_store: object,
    production_store: object,
) -> dict:
    """Infers event eligibility from student data, requirements, and facts."""
    student_data = checklist_store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")
    student_data["academic_situation"] = student_data.get("situation")

    requirements = requirement_store.list(include_inactive=False)
    requirements_by_id = {req.get("requirement_id"): req for req in requirements}
    facts = _build_event_facts(
        enrollment=enrollment,
        config=config,
        credit_store=credit_store,
        milestone_store=milestone_store,
        production_store=production_store,
    )
    result = infer_event_eligibility(student_data, requirements, facts, event)
    breakdown = result["breakdown"]
    conditions = {item["requirement_id"]: item["status"] == "fulfilled" for item in breakdown}
    condition_items = []
    for item in breakdown:
        requirement = requirements_by_id.get(item["requirement_id"], {})
        condition_items.append(
            {
                "requirement_id": item["requirement_id"],
                "requirement_type": requirement.get("requirement_type", item["requirement_id"]),
                "normative_instruction_code": requirement.get("normative_instruction_code"),
                "status": item["status"],
                "fulfilled": item["status"] == "fulfilled",
            }
        )
    return {
        "eligible": result["is_eligible"],
        "conditions": conditions,
        "condition_items": condition_items,
    }

router = APIRouter()
COORDINATION_ROLES = {"coordination", "coordinator"}
ADVISOR_ROLES = {"advisor"}


def require_coordination(x_actor_role: str = Header(default="coordinator")) -> None:
    """Allows only Coordination to perform an official examination act."""
    if x_actor_role not in COORDINATION_ROLES:
        raise HTTPException(status_code=403, detail="Somente a Coordenação pode realizar esta operação.")


def require_advisor(x_actor_role: str = Header(default="advisor")) -> None:
    """Allows only an Advisor to submit an examination draft."""
    if x_actor_role not in ADVISOR_ROLES:
        raise HTTPException(status_code=403, detail="Somente o orientador pode criar este rascunho.")


def get_examination_schedule_store() -> ExaminationScheduleStore:
    """Dependency that returns a Firestore-backed ExaminationScheduleStore."""
    return ExaminationScheduleStore(use_firestore=True)


def get_checklist_store() -> ChecklistStore:
    """Dependency that returns a Firestore-backed ChecklistStore."""
    return ChecklistStore(use_firestore=True)


def get_requirement_store() -> RequirementStore:
    """Dependency that returns a Requirement store."""
    return RequirementStore()


def get_credit_store() -> CreditStore:
    """Dependency that returns a Firestore-backed CreditStore."""
    return CreditStore(use_firestore=True)


def get_milestone_store() -> MilestoneStore:
    """Dependency that returns a Firestore-backed MilestoneStore."""
    return MilestoneStore(use_firestore=True)


def get_production_store() -> ProductionStore:
    """Dependency that returns a ProductionStore."""
    return ProductionStore()


def get_eligibility_service(
    defense_service: object = Depends(get_defense_service),
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    requirement_store: RequirementStore = Depends(get_requirement_store),
    config: dict[str, object] = Depends(get_program_config),
    credit_store: object = Depends(get_credit_store),
    milestone_store: object = Depends(get_milestone_store),
    production_store: object = Depends(get_production_store),
) -> EligibilityService:
    """Dependency that returns the production EligibilityService."""
    return DefaultEligibilityService(
        defense_service=defense_service,
        checklist_store=checklist_store,
        requirement_store=requirement_store,
        config=config,
        credit_store=credit_store,
        milestone_store=milestone_store,
        production_store=production_store,
    )


def get_examination_record_store() -> DefenseRecordStore:
    """Dependency that returns a Firestore-backed DefenseRecordStore for examination results."""
    return DefenseRecordStore(use_firestore=True)


def get_examination_final_version_store() -> FinalVersionStore:
    """Dependency that returns a Firestore-backed FinalVersionStore for the examinations router."""
    return FinalVersionStore(use_firestore=True)


def get_examination_board_store() -> ExaminingBoardStore:
    """Returns the board store used to validate examination results."""
    return ExaminingBoardStore(use_firestore=True)


@router.get("/examinations")
def list_examinations(
    kind: Literal["qualification", "defense"] = "defense",
    store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
) -> list[dict]:
    """Lists all ExaminationSchedules of the given kind."""
    return store.list_by_kind(kind)


def _latest_record(records: list[dict], date_key: str) -> dict | None:
    """Returns the newest record using an ISO-like date field.

    Args:
        records (list[dict]): Records to inspect.
        date_key (str): Date field used as ordering key.

    Returns:
        latest_record (dict | None): Newest record, or None when there are no records.
    """
    if not records:
        return None
    ordered_records = sorted(records, key=lambda record: record.get(date_key, ""))
    latest_record = ordered_records[-1]
    return latest_record


def _latest_schedule_record(records: list[dict]) -> dict | None:
    """Returns the newest schedule, preferring confirmed records.

    Args:
        records (list[dict]): Schedule records to inspect.

    Returns:
        latest_schedule (dict | None): Best schedule for summary display.
    """
    if not records:
        return None
    status_rank = {"rejected": 0, "draft": 1, "confirmed": 2}
    ordered_records = sorted(
        records,
        key=lambda record: (status_rank.get(record.get("review_status"), 1), record.get("scheduled_at", "")),
    )
    latest_schedule = ordered_records[-1]
    return latest_schedule


def _pending_examination_actions(kind: str, summary: dict) -> list[str]:
    """Builds human-readable next actions for one examination kind.

    Args:
        kind (str): Examination kind.
        summary (dict): Aggregated examination data.

    Returns:
        pending_actions (list[str]): Human-readable next actions.
    """
    has_confirmed_schedule = any(schedule.get("review_status") == "confirmed" for schedule in summary.get("schedules", []))
    has_confirmed_board = any(board.get("review_status") == "confirmed" for board in summary.get("boards", []))
    has_approved_result = any(result.get("result") == "approved" for result in summary.get("results", []))
    pending_actions = []

    if not summary.get("schedules"):
        pending_actions.append("Cadastrar agendamento.")
    elif not has_confirmed_schedule:
        pending_actions.append("Confirmar agendamento.")
    if not summary.get("boards"):
        pending_actions.append("Cadastrar banca.")
    elif not has_confirmed_board:
        pending_actions.append("Confirmar banca.")
    if not summary.get("results"):
        pending_actions.append("Registrar resultado.")
    if kind == "defense" and has_approved_result and summary.get("final_version") is None:
        pending_actions.append("Registrar versão final.")
    return pending_actions


def _has_examination_records(kind: str, summary: dict) -> bool:
    """Checks whether an examination has any registered data.

    Args:
        kind (str): Examination kind.
        summary (dict): Aggregated examination data.

    Returns:
        has_records (bool): Whether any data exists for the examination.
    """
    has_records = bool(summary.get("schedules") or summary.get("boards") or summary.get("results"))
    if kind == "defense":
        has_records = has_records or summary.get("final_version") is not None
    return has_records


def _examination_status(kind: str, summary: dict) -> str:
    """Derives a compact status for one examination kind.

    Args:
        kind (str): Examination kind.
        summary (dict): Aggregated examination data.

    Returns:
        status (str): Compact status for UI display.
    """
    has_approved_result = any(result.get("result") == "approved" for result in summary.get("results", []))
    has_final_version = summary.get("final_version") is not None
    is_completed = has_approved_result and (kind == "qualification" or has_final_version)
    has_records = _has_examination_records(kind=kind, summary=summary)
    if not has_records:
        return "not_started"
    if is_completed:
        return "completed"
    if summary.get("pending_actions"):
        return "pending"
    return "not_started"


def _build_examination_summary(kind: str, records: dict) -> dict:
    """Builds the consolidated summary for one examination kind.

    Args:
        kind (str): Examination kind.
        records (dict): Grouped schedule, board, result, and final version data.

    Returns:
        summary (dict): Consolidated examination summary.
    """
    schedules = [schedule for schedule in records.get("schedules", []) if schedule.get("kind") == kind]
    boards = [board for board in records.get("boards", []) if board.get("kind") == kind]
    results = [result for result in records.get("results", []) if result.get("kind", "defense") == kind]
    summary = {
        "kind": kind,
        "schedules": schedules,
        "boards": boards,
        "results": results,
        "latest_schedule": _latest_schedule_record(records=schedules),
        "latest_result": _latest_record(records=results, date_key="scheduled_date"),
        "final_version": records.get("final_version") if kind == "defense" else None,
    }
    pending_actions = _pending_examination_actions(kind=kind, summary=summary)
    summary["pending_actions"] = pending_actions
    summary["status"] = _examination_status(kind=kind, summary=summary)
    return summary


@router.get("/students/{enrollment}/examinations")
def get_student_examinations_summary(
    enrollment: str,
    schedule_store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
    board_store: ExaminingBoardStore = Depends(get_examination_board_store),
    record_store: DefenseRecordStore = Depends(get_examination_record_store),
    final_version_store: FinalVersionStore = Depends(get_examination_final_version_store),
) -> dict:
    """Returns a consolidated examination summary for one student."""
    records = {
        "schedules": schedule_store.list_by_enrollment(enrollment=enrollment),
        "boards": board_store.list_by_enrollment(enrollment=enrollment),
        "results": record_store.list_by_enrollment(enrollment=enrollment),
        "final_version": final_version_store.get_by_enrollment(enrollment=enrollment),
    }
    examinations = [
        _build_examination_summary(kind="qualification", records=records),
        _build_examination_summary(kind="defense", records=records),
    ]
    return {"enrollment": enrollment, "examinations": examinations}


@router.get("/students/{enrollment}/examinations/{kind}/checklist")
def get_examination_checklist(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    eligibility_svc: EligibilityService = Depends(get_eligibility_service),
) -> dict:
    """Returns the examination eligibility checklist for the student.

    Includes both a legacy `conditions` map and a structured `condition_items`.
    """
    result = eligibility_svc.infer(enrollment, kind)
    return {
        "enrollment": enrollment,
        "kind": kind,
        "eligible": result["eligible"],
        "conditions": result["conditions"],
        "condition_items": result.get("condition_items", []),
    }


@router.post("/students/{enrollment}/examinations/{kind}/schedule", status_code=status.HTTP_201_CREATED)
def post_examination_schedule(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    body: ExaminationScheduleIn,
    store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
    _: None = Depends(require_advisor),
) -> dict:
    """Creates a draft ExaminationSchedule for the student.

    The schedule starts with review_status "draft". Coordination must confirm it.
    """
    schedule = create_examination_schedule(
        enrollment=enrollment,
        kind=kind,
        scheduled_at=body.scheduled_at,
        location=body.location,
        title=body.title,
    )
    return store.save(schedule)


def _confirm_schedule_by_id(
    schedule_id: str,
    store: ExaminationScheduleStore,
    eligibility_svc: EligibilityService,
) -> dict:
    """Confirms a draft ExaminationSchedule after verifying student eligibility.

    Args:
        schedule_id (str): Examination schedule identifier.
        store (ExaminationScheduleStore): Examination schedule persistence interface.
        eligibility_svc (EligibilityService): Eligibility inference service.

    Returns:
        confirmed_schedule (dict): Persisted schedule with review_status confirmed.
    """
    schedule = store.get(schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado.")

    eligibility = eligibility_svc.infer(schedule["enrollment"], schedule["kind"])

    try:
        updated = confirm_examination_schedule(schedule, eligibility)
    except ValueError as error:
        status_code = 409 if "aptidão" in str(error).lower() else 422
        raise HTTPException(status_code=status_code, detail=str(error))

    return store.update(schedule_id, {"review_status": updated["review_status"]})


@router.post("/examination-schedules/{schedule_id}/confirm")
def confirm_schedule(
    schedule_id: str,
    store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
    eligibility_svc: EligibilityService = Depends(get_eligibility_service),
    _: None = Depends(require_coordination),
) -> dict:
    """Confirms a draft ExaminationSchedule after verifying student eligibility.

    Raises 422 when the student does not have the required aptidão.
    """
    return _confirm_schedule_by_id(schedule_id=schedule_id, store=store, eligibility_svc=eligibility_svc)


@router.post("/examinations/{kind}/schedules/{schedule_id}/confirm")
def confirm_examination_schedule_alias(
    kind: Literal["qualification", "defense"],
    schedule_id: str,
    store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
    eligibility_svc: EligibilityService = Depends(get_eligibility_service),
    _: None = Depends(require_coordination),
) -> dict:
    """Confirms an ExaminationSchedule through the consolidated Exames namespace."""
    schedule = store.get(schedule_id)
    if schedule is None or schedule.get("kind") != kind:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado para este tipo de exame.")
    confirmed_schedule = _confirm_schedule_by_id(schedule_id=schedule_id, store=store, eligibility_svc=eligibility_svc)
    return confirmed_schedule


@router.post("/examination-schedules/{schedule_id}/reject")
def reject_schedule(
    schedule_id: str,
    body: RejectIn,
    store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Rejects a draft ExaminationSchedule with a human-readable reason."""
    schedule = store.get(schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado.")

    try:
        updated = reject_reviewed_record(schedule, body.reason)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return store.update(
        schedule_id,
        {
            "review_status": updated["review_status"],
            "rejection_reason": updated["rejection_reason"],
        },
    )


@router.post("/examinations/{kind}/schedules/{schedule_id}/reject")
def reject_examination_schedule_alias(
    kind: Literal["qualification", "defense"],
    schedule_id: str,
    body: RejectIn,
    store: ExaminationScheduleStore = Depends(get_examination_schedule_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Rejects an ExaminationSchedule through the consolidated Exames namespace."""
    schedule = store.get(schedule_id)
    if schedule is None or schedule.get("kind") != kind:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado para este tipo de exame.")
    return reject_schedule(schedule_id=schedule_id, body=body, store=store)


@router.get("/students/{enrollment}/examinations/{kind}/boards")
def list_examination_boards(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    board_store: ExaminingBoardStore = Depends(get_examination_board_store),
    _: None = Depends(require_coordination),
) -> list[dict]:
    """Lists ExaminingBoards through the consolidated Exames namespace."""
    boards = board_store.list_by_enrollment(enrollment)
    matching_boards = [board for board in boards if board.get("kind") == kind]
    return matching_boards


@router.post("/students/{enrollment}/examinations/{kind}/boards", status_code=status.HTTP_201_CREATED)
def post_examination_board(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    body: dict,
    board_store: ExaminingBoardStore = Depends(get_examination_board_store),
    _: None = Depends(require_advisor),
) -> dict:
    """Creates an ExaminingBoard through the consolidated Exames namespace."""
    from domain.examining_board import create_examining_board

    members = body.get("members", [])
    result = create_examining_board(
        enrollment=enrollment,
        kind=kind,
        chair_advisor_id=body.get("chair_advisor_id", ""),
        members=members,
        store=board_store,
        has_co_advisor=bool(body.get("has_co_advisor")),
    )
    from dataclasses import asdict

    return asdict(result)


def _record_examination_result(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    body: ExaminationResultIn,
    store: DefenseRecordStore,
    board_store: ExaminingBoardStore,
) -> dict:
    """Records the result (approved / not_approved) of a qualification or defense exam.

    Args:
        enrollment (str): Student enrollment.
        kind (Literal["qualification", "defense"]): Examination kind.
        body (ExaminationResultIn): Result payload.
        store (DefenseRecordStore): Result persistence interface.
        board_store (ExaminingBoardStore): Examining board persistence interface.

    Returns:
        recorded_result (dict): Persisted examination result.
    """
    board = board_store.get(body.examining_board_id)
    if (
        board is None
        or board.get("enrollment") != enrollment
        or board.get("kind") != kind
        or board.get("review_status") != "confirmed"
    ):
        raise HTTPException(status_code=422, detail="A banca deve estar confirmada e pertencer a este exame.")
    try:
        record = record_defense_result(
            enrollment=enrollment,
            examining_board_id=body.examining_board_id,
            scheduled_date=body.scheduled_date,
            result=body.result,
            store=store,
            kind=kind,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    from dataclasses import asdict

    return asdict(record)


@router.post("/students/{enrollment}/examinations/{kind}/result", status_code=status.HTTP_201_CREATED)
def post_examination_result(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    body: ExaminationResultIn,
    store: DefenseRecordStore = Depends(get_examination_record_store),
    board_store: ExaminingBoardStore = Depends(get_examination_board_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Records an examination result through the student-scoped route."""
    return _record_examination_result(enrollment=enrollment, kind=kind, body=body, store=store, board_store=board_store)


@router.post("/examinations/{kind}/results", status_code=status.HTTP_201_CREATED)
def post_examination_result_alias(
    kind: Literal["qualification", "defense"],
    body: ExaminationResultWithStudentIn,
    store: DefenseRecordStore = Depends(get_examination_record_store),
    board_store: ExaminingBoardStore = Depends(get_examination_board_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Records an examination result through the consolidated Exames namespace."""
    return _record_examination_result(
        enrollment=body.student_id,
        kind=kind,
        body=body,
        store=store,
        board_store=board_store,
    )


def _deliver_examination_final_version(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    body: FinalVersionIn,
    store: FinalVersionStore,
) -> dict:
    """Registers FinalVersion delivery. Only allowed for defense, not qualification.

    Args:
        enrollment (str): Student enrollment.
        kind (Literal["qualification", "defense"]): Examination kind.
        body (FinalVersionIn): Final version payload.
        store (FinalVersionStore): Final version persistence interface.

    Returns:
        final_version (dict): Persisted final version delivery.
    """
    if kind != "defense":
        raise HTTPException(
            status_code=422,
            detail="Versão final é aplicável apenas para defesa, não para qualificação.",
        )
    try:
        version = deliver_final_version(enrollment=enrollment, proof_path=body.proof_path, store=store)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    from dataclasses import asdict

    return asdict(version)


@router.post("/students/{enrollment}/examinations/{kind}/final-version", status_code=status.HTTP_201_CREATED)
def post_examination_final_version(
    enrollment: str,
    kind: Literal["qualification", "defense"],
    body: FinalVersionIn,
    store: FinalVersionStore = Depends(get_examination_final_version_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Registers FinalVersion delivery through the student-scoped route."""
    return _deliver_examination_final_version(enrollment=enrollment, kind=kind, body=body, store=store)


@router.post("/examinations/defense/final-version", status_code=status.HTTP_201_CREATED)
def post_examination_final_version_alias(
    body: FinalVersionWithStudentIn,
    store: FinalVersionStore = Depends(get_examination_final_version_store),
    _: None = Depends(require_coordination),
) -> dict:
    """Registers FinalVersion delivery through the consolidated Exames namespace."""
    return _deliver_examination_final_version(
        enrollment=body.student_id,
        kind="defense",
        body=body,
        store=store,
    )
