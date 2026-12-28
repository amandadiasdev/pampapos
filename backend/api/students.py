"""FastAPI router and schemas for Student registration and situation management.

Exposes endpoints to register students, list all students, and patch their
academic situation. Handles HTTP concerns and delegates to the domain layer.
"""

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel
from aspects.context import set_current_actor

from api.program_config import get_program_config
from domain.student import Student, change_situation, register_student
from domain.requirement_checklist import build_event_checklist
from domain.event_eligibility import infer_event_eligibility, confirm_conclusion
from data.students import StudentStore
from data.checklists import ChecklistStore
from data.requirements import RequirementStore
from data.credits import CreditStore
from data.milestones import MilestoneStore
from data.productions import ProductionStore
from knowledge.credit_rules import assemble_credit_facts
from knowledge.milestone_rules import assemble_milestone_facts
from knowledge.defense_rules import assemble_defense_facts
from knowledge.integralization_rules import assemble_integralization_facts
from domain.integralization import build_checklist
from api.defense import _load_credits, _has_qualifying_production

router = APIRouter(tags=["Students"])
COORDINATION_ROLES = {"coordination", "coordinator"}


async def set_request_actor(
    x_actor_id: str = Header(default="coord-1", alias="X-Actor-Id"),
    x_actor_role: str = Header(default="coordination", alias="X-Actor-Role"),
    x_role: str = Header(default=None, alias="X-Role"),
) -> str:
    """Publishes request actor context for role checks in coordinator-only operations."""
    role = x_role if x_role else x_actor_role
    set_current_actor(actor_id=x_actor_id, roles=[role])
    return role


def get_student_store() -> StudentStore:
    """Provides the student data-layer store; tests and integration override this.

    Returns:
        store (StudentStore): The Firestore-backed student store.
    """
    return StudentStore()


class CreateStudentRequest(BaseModel):
    """Schema representing the request payload to register a new student."""

    enrollment: str
    name: str
    regime: str
    advisor_id: str = ""
    co_advisor_ids: list[str] = []
    special_course_names: list[str] = []


class PatchSituationRequest(BaseModel):
    """Schema representing the request payload to update student situation."""

    situation: str


class ConfirmConclusionRequest(BaseModel):
    """Schema representing a request to confirm conclusion through Exames."""

    student_id: str


class StudentResponse(BaseModel):
    """Schema representing a student in API responses."""

    enrollment: str
    name: str
    regime: str
    advisor_id: str
    co_advisor_ids: list[str] = []
    special_course_names: list[str] = []
    situation: str


def _require_coordination_role(actor_role: str) -> None:
    if actor_role not in COORDINATION_ROLES:
        raise HTTPException(status_code=403, detail="Somente a coordenação pode cadastrar discentes.")


def _student_response(student: dict) -> dict:
    """Builds a response payload compatible with legacy student records.

    Args:
        student (dict): Persisted student data.

    Returns:
        response (dict): Student response data with default advising fields.
    """
    response = {
        "enrollment": student.get("enrollment", ""),
        "name": student.get("name", ""),
        "regime": student.get("regime", ""),
        "advisor_id": student.get("advisor_id") or "",
        "co_advisor_ids": student.get("co_advisor_ids", []),
        "special_course_names": student.get("special_course_names", []),
        "situation": student.get("situation", "regular"),
    }
    return response


@router.post("/students", response_model=StudentResponse, status_code=201)
def create_student(
    body: CreateStudentRequest,
    store: StudentStore = Depends(get_student_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    """Registers a new student, persisting them to the database.

    Args:
        body (CreateStudentRequest): Enrollment, name, and regime.
        store (StudentStore): Injected student data-layer store.

    Returns:
        dict: The registered student data dictionary.
    """
    if store.get(body.enrollment) is not None:
        raise HTTPException(status_code=409, detail="Discente já cadastrado.")

    _require_coordination_role(actor_role=actor_role)

    try:
        student = register_student(
            enrollment=body.enrollment,
            name=body.name,
            regime=body.regime,
            advisor_id=body.advisor_id,
            co_advisor_ids=body.co_advisor_ids,
            special_course_names=body.special_course_names,
            enrollment_digits=int(program_config.get("enrollment_digits", 10)),
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    store.save(
        {
            "enrollment": student.enrollment,
            "name": student.name,
            "regime": student.regime,
            "advisor_id": student.advisor_id,
            "co_advisor_ids": student.co_advisor_ids,
            "special_course_names": student.special_course_names,
            "situation": student.situation,
        }
    )
    return {
        "enrollment": student.enrollment,
        "name": student.name,
        "regime": student.regime,
        "advisor_id": student.advisor_id,
        "co_advisor_ids": student.co_advisor_ids,
        "special_course_names": student.special_course_names,
        "situation": student.situation,
    }


@router.get("/students", response_model=list[StudentResponse])
def list_students(
    advisor_id: str | None = Query(default=None),
    include_concluded: bool = Query(default=False),
    situation: str | None = Query(default=None),
    store: StudentStore = Depends(get_student_store),
    actor_role: str = Depends(set_request_actor),
    x_actor_id: str = Header(default="coord-1"),
):
    """Retrieves all registered students in the system.

    Args:
        store (StudentStore): Injected student data-layer store.
        include_concluded (bool): Whether concluded students should be included.
        situation (str | None): Optional situation filter.

    Returns:
        list[dict]: A list of all student records.
    """
    if actor_role not in {"coordinator", "coordination", "advisor"}:
        raise HTTPException(status_code=403, detail="Usuário sem permissão para listar discentes.")

    if actor_role in COORDINATION_ROLES:
        raw_students = store.list_all()
    else:
        effective_advisor_id = advisor_id or x_actor_id
        raw_students = store.list_all(advisor_id=effective_advisor_id)

    students = [_student_response(student=student) for student in raw_students]
    if not include_concluded:
        students = [
            student for student in students if student.get("situation") != "concluded" or situation == "concluded"
        ]
    if situation is not None:
        students = [student for student in students if student.get("situation") == situation]
    return students


@router.patch("/students/{enrollment}/situation", response_model=StudentResponse)
def patch_situation(
    enrollment: str,
    body: PatchSituationRequest,
    store: StudentStore = Depends(get_student_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    """Updates a student's academic situation, checking policy rules.

    Args:
        enrollment (str): The student identifier.
        body (PatchSituationRequest): The target situation.
        store (StudentStore): Injected student data-layer store.

    Returns:
        dict: The updated student record.

    Raises:
        HTTPException: 404 if not found, 409 if rule logic blocks the transition.
    """
    _require_coordination_role(actor_role=actor_role)

    student_data = store.get(enrollment)
    if student_data is None:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    student = Student(
        enrollment=student_data["enrollment"],
        name=student_data["name"],
        regime=student_data["regime"],
        advisor_id=student_data.get("advisor_id", ""),
        co_advisor_ids=student_data.get("co_advisor_ids", []),
        special_course_names=student_data.get("special_course_names", []),
        situation=student_data["situation"],
    )

    situations_by_regime = program_config.get("situations_by_regime", {})
    allowed_situations = situations_by_regime.get(student.regime, [])

    try:
        change_situation(
            student=student,
            new_situation=body.situation,
            program_config={"allowed_situations": allowed_situations},
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    store.update_situation(enrollment, student.situation)
    return {
        "enrollment": student.enrollment,
        "name": student.name,
        "regime": student.regime,
        "advisor_id": student.advisor_id,
        "co_advisor_ids": student.co_advisor_ids,
        "special_course_names": student.special_course_names,
        "situation": student.situation,
    }


def get_checklist_store() -> ChecklistStore:
    return ChecklistStore(use_firestore=True)


def get_requirement_store() -> RequirementStore:
    return RequirementStore()


def _assemble_all_student_facts(enrollment: str, student_data: dict, config: dict) -> list[tuple]:
    facts = []

    credit_store = CreditStore(use_firestore=True)
    credits = _load_credits(credit_store, enrollment)
    credit_facts = assemble_credit_facts(enrollment, credits, config)

    milestone_store = MilestoneStore(use_firestore=True)
    milestones = milestone_store.list_by_enrollment(enrollment)
    milestone_facts = assemble_milestone_facts(enrollment, milestones)

    prod_store = ProductionStore()
    has_qualis = _has_qualifying_production(prod_store, enrollment, config)

    defense_facts = assemble_defense_facts(enrollment, credit_facts, milestone_facts, has_qualis)
    facts.extend(defense_facts)

    integ_checklist = build_checklist(student_data, config)
    integ_facts = assemble_integralization_facts(enrollment, integ_checklist)
    facts.extend(integ_facts)

    return facts


@router.get("/students/{enrollment}/checklists/{event}")
def get_event_checklist(
    enrollment: str,
    event: str,
    include_not_applicable: bool = False,
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    req_store: RequirementStore = Depends(get_requirement_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    student_data = checklist_store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    student_data["academic_situation"] = student_data.get("situation")
    
    requirements = req_store.list(include_inactive=False)
    if not requirements:
        from domain.requirement import seed_default_ppges_requirements
        seed_default_ppges_requirements("ppges")
        requirements = req_store.list(include_inactive=False)

    facts = _assemble_all_student_facts(enrollment, student_data, program_config)

    checklist = build_event_checklist(
        student=student_data,
        requirements=requirements,
        facts=facts,
        event=event,
        include_not_applicable=include_not_applicable,
    )
    return checklist


@router.get("/students/{enrollment}/checklist")
def get_student_checklist_singular(
    enrollment: str,
    event: str = Query(..., description="Academic event (e.g. conclusion, defense, qualification)"),
    include_not_applicable: bool = False,
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    req_store: RequirementStore = Depends(get_requirement_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    """Returns the checklist formatted with human-friendly descriptions."""
    student_data = checklist_store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    student_data["academic_situation"] = student_data.get("situation")
    
    requirements = req_store.list(include_inactive=False)
    if not requirements:
        from domain.requirement import seed_default_ppges_requirements
        seed_default_ppges_requirements("ppges")
        requirements = req_store.list(include_inactive=False)

    facts = _assemble_all_student_facts(enrollment, student_data, program_config)

    checklist = build_event_checklist(
        student=student_data,
        requirements=requirements,
        facts=facts,
        event=event,
        include_not_applicable=include_not_applicable,
    )
    
    from domain.requirement_checklist import get_requirement_human_details
    items = []
    for item in checklist:
        req = next((r for r in requirements if r["requirement_id"] == item["requirement_id"]), None)
        if not req:
            continue
        
        details = get_requirement_human_details(req)
        items.append({
            "requirement_id": item["requirement_id"],
            "status": item["status"],
            "normative_origin": item["normative_origin"],
            "title": details["title"],
            "explanation": details["explanation"],
            "action": details["action"]
        })

    return {"items": items}


@router.get("/students/{enrollment}/eligibilities/{event}")
def get_event_eligibility(
    enrollment: str,
    event: str,
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    req_store: RequirementStore = Depends(get_requirement_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    student_data = checklist_store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    student_data["academic_situation"] = student_data.get("situation")
    
    requirements = req_store.list(include_inactive=False)
    if not requirements:
        from domain.requirement import seed_default_ppges_requirements
        seed_default_ppges_requirements("ppges")
        requirements = req_store.list(include_inactive=False)

    facts = _assemble_all_student_facts(enrollment, student_data, program_config)

    return infer_event_eligibility(student_data, requirements, facts, event)


@router.post("/students/{enrollment}/conclusion/confirm")
def confirm_student_conclusion(
    enrollment: str,
    student_store: StudentStore = Depends(get_student_store),
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    req_store: RequirementStore = Depends(get_requirement_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    """Confirms administrative conclusion through the student-scoped route."""
    return _confirm_student_conclusion_by_enrollment(
        enrollment=enrollment,
        student_store=student_store,
        checklist_store=checklist_store,
        req_store=req_store,
        actor_role=actor_role,
        program_config=program_config,
    )


@router.post("/examinations/conclusion/confirm")
def confirm_examination_conclusion(
    body: ConfirmConclusionRequest,
    student_store: StudentStore = Depends(get_student_store),
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    req_store: RequirementStore = Depends(get_requirement_store),
    actor_role: str = Depends(set_request_actor),
    program_config: dict[str, object] = Depends(get_program_config),
):
    """Confirms administrative conclusion through the consolidated Exames namespace."""
    return _confirm_student_conclusion_by_enrollment(
        enrollment=body.student_id,
        student_store=student_store,
        checklist_store=checklist_store,
        req_store=req_store,
        actor_role=actor_role,
        program_config=program_config,
    )


def _confirm_student_conclusion_by_enrollment(
    enrollment: str,
    student_store: StudentStore,
    checklist_store: ChecklistStore,
    req_store: RequirementStore,
    actor_role: str,
    program_config: dict[str, object],
) -> dict:
    """Confirms conclusion after conclusion eligibility is inferred.

    Args:
        enrollment (str): Student enrollment.
        student_store (StudentStore): Student persistence interface.
        checklist_store (ChecklistStore): Checklist data source.
        req_store (RequirementStore): Requirement data source.
        actor_role (str): Current actor role.
        program_config (dict[str, object]): Program policy configuration.

    Returns:
        result (dict): Confirmation message and registered situation.
    """
    _require_coordination_role(actor_role)

    student_data = checklist_store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    student_data["academic_situation"] = student_data.get("situation")
    if student_data.get("academic_situation") == "concluded":
        raise HTTPException(status_code=400, detail="Discente já está concluído.")

    requirements = req_store.list(include_inactive=False)
    if not requirements:
        from domain.requirement import seed_default_ppges_requirements
        seed_default_ppges_requirements("ppges")
        requirements = req_store.list(include_inactive=False)

    facts = _assemble_all_student_facts(enrollment, student_data, program_config)

    eligibility = infer_event_eligibility(student_data, requirements, facts, "conclusion")
    if not eligibility["is_eligible"]:
        raise HTTPException(status_code=400, detail="Discente não é elegível para conclusão.")

    student_store.update_situation(enrollment, "concluded")
    return {"message": "Conclusão confirmada com sucesso.", "registered_situation": "concluded"}


@router.get("/egresses", response_model=list[StudentResponse])
def list_egresses(store: StudentStore = Depends(get_student_store), actor_role: str = Depends(set_request_actor)):
    _require_coordination_role(actor_role)
    return list_students(
        store=store,
        actor_role=actor_role,
        x_actor_id="coordination",
        situation="concluded",
    )


@router.get("/students/{enrollment}/academic-summary")
def get_academic_summary(
    enrollment: str,
    checklist_store: ChecklistStore = Depends(get_checklist_store),
    program_config: dict[str, object] = Depends(get_program_config),
):
    from domain.academic_summary import infer_academic_summary

    student_data = checklist_store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    facts = _assemble_all_student_facts(enrollment, student_data, program_config)
    summary = infer_academic_summary(student_data, facts)
    return {
        "student_id": summary.student_id,
        "registered_situation": summary.registered_situation,
        "inferred_situation": summary.inferred_situation,
        "secondary_states": summary.secondary_states,
        "reasons": [{"code": r.code, "message": r.message, "target_url": r.target_url} for r in summary.reasons],
    }
