"""FastAPI router and schemas for WorkPlan management.

Exposes endpoints to create WorkPlans, Stages, Tasks, and list a student's Tasks.
"""

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from typing import Any

from pydantic import BaseModel, Field

from aspects.authorization import AuthorizationError
from aspects.context import set_current_actor
from api.students import get_student_store
from data.students import StudentStore
from data.work_plans import WorkPlanStore
from domain.work_plan import (
    PlannedActivityCommands,
    TaskStatusCommands,
    add_stage,
    add_task,
    calculate_stage_completion,
    create_work_plan,
    ensure_planned_activity_ids,
)
from api.work_plan_templates import get_work_plan_template_store

router = APIRouter(tags=["WorkPlans"])


async def set_request_actor(
    x_actor_id: str = Header(default="advisor-1"),
    x_actor_role: str = Header(default="advisor"),
) -> None:
    """Publishes the acting person and Role from request headers to the aspects (ADR 0007).

    Args:
        x_actor_id (str): Actor identifier header; defaults to a dev advisor id.
        x_actor_role (str): Actor Role header; defaults to "advisor" (login is
            out of scope this sprint, so this dev default keeps the slice usable).

    Returns:
        None: The actor is bound to the request context for the woven aspects.
    """
    set_current_actor(actor_id=x_actor_id, roles=[x_actor_role])


def get_work_plan_store() -> WorkPlanStore:
    """Provides the WorkPlan data-layer store.

    Args:
        None.

    Returns:
        store (WorkPlanStore): Firestore-backed WorkPlan store.
    """
    store = WorkPlanStore()
    return store


class CreateWorkPlanRequest(BaseModel):
    """Schema representing the request payload to create a WorkPlan."""

    title: str
    study_plan: dict[str, Any] = Field(default_factory=dict)
    work_plan_template_id: str | None = None


class CreateStageRequest(BaseModel):
    """Schema representing the request payload to create a Stage."""

    title: str


class CreateTaskRequest(BaseModel):
    """Schema representing the request payload to create a Task."""

    title: str


class UpdateStageRequest(BaseModel):
    """Schema representing the request payload to update a Stage."""

    title: str


class UpdateTaskRequest(BaseModel):
    """Schema representing the request payload to rename a Task.

    Status transitions go through the role-gated report-done/close/reopen
    endpoints, never through this generic update (see domain/work_plan.py).
    """

    title: str


class CreatePlannedActivityRequest(BaseModel):
    """Schema representing the request payload to add a planned course/component."""

    name: str
    credits: int
    expected_semester: str


class PlannedActivityResponse(BaseModel):
    """Schema representing a planned course/component in API responses."""

    activity_id: str
    name: str
    credits: int
    expected_semester: str


class StageCompletionResponse(BaseModel):
    """Schema representing a Stage's calculated StageCompletionStatus."""

    stage_id: str
    status: str


class WorkPlanResponse(BaseModel):
    """Schema representing a WorkPlan in API responses."""

    work_plan_id: str
    enrollment: str
    title: str
    study_plan: dict[str, Any] = Field(default_factory=dict)
    work_plan_template_id: str | None = None


class StageResponse(BaseModel):
    """Schema representing a Stage in API responses."""

    stage_id: str
    work_plan_id: str
    title: str


class TaskResponse(BaseModel):
    """Schema representing a Task in API responses."""

    task_id: str
    stage_id: str
    title: str
    status: str


def _reject_special_regime_student(student_store: StudentStore, enrollment: str) -> None:
    """Refuses access to a WorkPlan for a special-regime Student (CONTEXT.md: WorkPlan).

    A special-regime Student takes isolated courses and has no WorkPlan, no
    advisor, and no full program bond, so no WorkPlan operation applies to her.

    Args:
        student_store (StudentStore): Injected Student data-layer store.
        enrollment (str): Student enrollment.

    Returns:
        None: Returns silently when the Student is regular, unknown, or has no regime on record.

    Raises:
        HTTPException: 403 when the Student is registered under the special regime.
    """
    student_data = student_store.get(enrollment)
    if student_data is not None and student_data.get("regime") == "special":
        raise HTTPException(status_code=403, detail="Discente de regime especial não possui plano de estudos.")


@router.post("/students/{enrollment}/work-plan", response_model=WorkPlanResponse, status_code=201)
def post_work_plan(
    enrollment: str,
    body: CreateWorkPlanRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
    template_store: Any = Depends(get_work_plan_template_store),
    student_store: StudentStore = Depends(get_student_store),
) -> dict:
    """Creates a WorkPlan for a student and copies active templates.

    Args:
        enrollment (str): Student enrollment.
        body (CreateWorkPlanRequest): WorkPlan title.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        student_store (StudentStore): Injected Student data-layer store.

    Returns:
        work_plan_data (dict): Saved WorkPlan record.
    """
    _reject_special_regime_student(student_store=student_store, enrollment=enrollment)

    # Check for existing plan
    existing_work_plan = store.get_work_plan_for_student(enrollment=enrollment)
    if existing_work_plan is not None:
        raise HTTPException(status_code=409, detail="Discente já possui plano de estudos ativo.")

    # Create the WorkPlan entity
    template_was_selected = "work_plan_template_id" in body.model_fields_set
    selected_template_id = body.work_plan_template_id
    if template_was_selected and selected_template_id is not None:
        selected_template = template_store.get_work_plan_template(selected_template_id)
        if selected_template is None or not selected_template.get("active", True):
            raise HTTPException(status_code=404, detail="Modelo de plano de estudos não encontrado ou inativo.")

    work_plan = create_work_plan(
        enrollment=enrollment,
        title=body.title,
        study_plan=body.study_plan,
        work_plan_template_id=selected_template_id,
    )
    work_plan_data = store.save_work_plan(
        {
            "work_plan_id": work_plan.work_plan_id,
            "enrollment": work_plan.enrollment,
            "title": work_plan.title,
            "study_plan": work_plan.study_plan,
            "work_plan_template_id": work_plan.work_plan_template_id,
        }
    )

    # Legacy callers that omit the field retain automatic active-template copying.
    active_stage_templates = (
        template_store.list_stage_templates(work_plan_template_id=selected_template_id)
        if template_was_selected and selected_template_id is not None
        else [] if template_was_selected else template_store.list_stage_templates()
    )
    for stage_tpl in active_stage_templates:
        # Create a Stage based on the template
        stage = add_stage(
            work_plan_id=work_plan.work_plan_id,
            title=stage_tpl["title"],
            stage_template_id=stage_tpl.get("stage_template_id"),
            description=stage_tpl.get("description"),
            default_order=stage_tpl.get("default_order"),
            recommended_month_offset=stage_tpl.get("recommended_month_offset"),
        )
        # Persist the Stage
        store.save_stage(
            {
                "stage_id": stage.stage_id,
                "work_plan_id": stage.work_plan_id,
                "title": stage.title,
                "stage_template_id": stage.stage_template_id,
                "description": stage.description,
                "default_order": stage.default_order,
                "recommended_month_offset": stage.recommended_month_offset,
            }
        )
        # Retrieve active task templates for this stage template
        task_templates = template_store.list_task_templates(stage_template_id=stage_tpl.get("stage_template_id"))
        for task_tpl in task_templates:
            task = add_task(
                stage_id=stage.stage_id,
                title=task_tpl["title"],
                task_template_id=task_tpl.get("task_template_id"),
                description=task_tpl.get("description"),
                default_order=task_tpl.get("default_order"),
            )
            # Persist the Task
            store.save_task(
                {
                    "task_id": task.task_id,
                    "stage_id": task.stage_id,
                    "title": task.title,
                    "status": task.status,
                    "task_template_id": task.task_template_id,
                    "description": task.description,
                    "default_order": task.default_order,
                }
            )
    # ==== End of template copying ====
    return work_plan_data


@router.get("/students/{enrollment}/work-plan", response_model=WorkPlanResponse)
def get_work_plan(
    enrollment: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
    student_store: StudentStore = Depends(get_student_store),
) -> dict:
    """Gets the active WorkPlan for a student.

    Args:
        enrollment (str): Student enrollment.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        student_store (StudentStore): Injected Student data-layer store.

    Returns:
        work_plan_data (dict): Saved WorkPlan record.
    """
    _reject_special_regime_student(student_store=student_store, enrollment=enrollment)

    work_plan_data = store.get_work_plan_for_student(enrollment=enrollment)
    if work_plan_data is None:
        raise HTTPException(status_code=404, detail="Discente não possui plano de estudos ativo.")
    return work_plan_data


@router.put("/students/{enrollment}/work-plan", response_model=WorkPlanResponse)
def put_work_plan(
    enrollment: str,
    body: CreateWorkPlanRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
    student_store: StudentStore = Depends(get_student_store),
) -> dict:
    """Updates the active WorkPlan for a student.

    Args:
        enrollment (str): Student enrollment.
        body (CreateWorkPlanRequest): Updated WorkPlan fields.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        student_store (StudentStore): Injected Student data-layer store.

    Returns:
        work_plan_data (dict): Updated WorkPlan record.
    """
    _reject_special_regime_student(student_store=student_store, enrollment=enrollment)

    work_plan_data = store.update_work_plan_for_student(
        enrollment=enrollment,
        values={"title": body.title, "study_plan": ensure_planned_activity_ids(body.study_plan)},
    )
    if work_plan_data is None:
        raise HTTPException(status_code=404, detail="Discente não possui plano de estudos ativo.")
    return work_plan_data


@router.post("/work-plans/{work_plan_id}/stages", response_model=StageResponse, status_code=201)
def post_stage(
    work_plan_id: str,
    body: CreateStageRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> dict:
    """Creates a Stage for a WorkPlan.

    Args:
        work_plan_id (str): Parent WorkPlan identifier.
        body (CreateStageRequest): Stage title.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        stage_data (dict): Saved Stage record.
    """
    stage = add_stage(work_plan_id=work_plan_id, title=body.title)
    stage_data = store.save_stage(
        {
            "stage_id": stage.stage_id,
            "work_plan_id": stage.work_plan_id,
            "title": stage.title,
        }
    )
    return stage_data


@router.get("/students/{enrollment}/stages", response_model=list[StageResponse])
def get_student_stages(
    enrollment: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> list[dict]:
    """Lists Stages for a student's WorkPlan.

    Args:
        enrollment (str): Student enrollment.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        stages (list[dict]): Saved Stage records.
    """
    return store.list_stages_for_student(enrollment=enrollment)


@router.patch("/stages/{stage_id}", response_model=StageResponse)
def patch_stage(
    stage_id: str,
    body: UpdateStageRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> dict:
    """Updates a Stage.

    Args:
        stage_id (str): Stage identifier.
        body (UpdateStageRequest): Updated Stage values.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        stage_data (dict): Updated Stage record.
    """
    stage_data = store.update_stage(stage_id=stage_id, values={"title": body.title})
    if stage_data is None:
        raise HTTPException(status_code=404, detail="Atividade prevista não encontrada.")
    return stage_data


@router.delete("/stages/{stage_id}", status_code=204)
def delete_stage(
    stage_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> Response:
    """Deletes a Stage and all linked Tasks.

    Args:
        stage_id (str): Stage identifier.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        response (Response): Empty response.
    """
    was_deleted = store.delete_stage(stage_id=stage_id)
    if not was_deleted:
        raise HTTPException(status_code=404, detail="Atividade prevista não encontrada.")
    response = Response(status_code=204)
    return response


@router.get("/stages/{stage_id}/completion", response_model=StageCompletionResponse)
def get_stage_completion(
    stage_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> dict:
    """Calculates a Stage's StageCompletionStatus from its Tasks, at query time.

    Args:
        stage_id (str): Stage identifier.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        completion (dict): {"stage_id", "status"}.
    """
    stage = store.get_stage(stage_id=stage_id)
    if stage is None:
        raise HTTPException(status_code=404, detail="Atividade prevista não encontrada.")
    tasks = store.list_tasks_for_stage(stage_id=stage_id)
    status = calculate_stage_completion(tasks=tasks)
    return {"stage_id": stage_id, "status": status}


@router.post("/stages/{stage_id}/tasks", response_model=TaskResponse, status_code=201)
def post_task(
    stage_id: str,
    body: CreateTaskRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> dict:
    """Creates a Task for a Stage.

    Args:
        stage_id (str): Parent Stage identifier.
        body (CreateTaskRequest): Task title.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        task_data (dict): Saved Task record.
    """
    task = add_task(stage_id=stage_id, title=body.title)
    task_data = store.save_task(
        {
            "task_id": task.task_id,
            "stage_id": task.stage_id,
            "title": task.title,
            "status": task.status,
        }
    )
    return task_data


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def patch_task(
    task_id: str,
    body: UpdateTaskRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> dict:
    """Updates a Task.

    Args:
        task_id (str): Task identifier.
        body (UpdateTaskRequest): Updated Task values.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        task_data (dict): Updated Task record.
    """
    task_data = store.update_task(task_id=task_id, values={"title": body.title})
    if task_data is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
    return task_data


@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> Response:
    """Deletes a Task.

    Args:
        task_id (str): Task identifier.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        response (Response): Empty response.
    """
    was_deleted = store.delete_task(task_id=task_id)
    if not was_deleted:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
    response = Response(status_code=204)
    return response


@router.get("/students/{enrollment}/tasks", response_model=list[TaskResponse])
def get_student_tasks(
    enrollment: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
) -> list[dict]:
    """Lists Tasks linked to a student.

    Args:
        enrollment (str): Student enrollment.
        store (WorkPlanStore): Injected WorkPlan data-layer store.

    Returns:
        tasks (list[dict]): Saved Task records.
    """
    tasks = store.list_tasks_for_student(enrollment=enrollment)
    return list(reversed(tasks))


# Woven by aspects (authorization + audit) on TaskStatusCommands (see domain/work_plan.py).
@router.post("/tasks/{task_id}/report-done", response_model=TaskResponse)
def report_task_done(
    task_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
    _actor: None = Depends(set_request_actor),
) -> dict:
    """Reports a pending Task as done, on behalf of the Student.

    Args:
        task_id (str): Task identifier.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        _actor (None): Dependency that binds the acting Role for the aspects.

    Returns:
        task_data (dict): Updated Task record with status "reported_done".
    """
    commands = TaskStatusCommands(store=store)
    try:
        task_data = commands.report_task_done(task_id=task_id)
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied))
    except ValueError as refusal:
        raise HTTPException(status_code=409, detail=str(refusal))
    return task_data


# Woven by aspects (authorization + audit) on TaskStatusCommands (see domain/work_plan.py).
@router.post("/tasks/{task_id}/close", response_model=TaskResponse)
def close_task(
    task_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
    _actor: None = Depends(set_request_actor),
) -> dict:
    """Closes a Task the Student reported done, on behalf of the Advisor.

    Args:
        task_id (str): Task identifier.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        _actor (None): Dependency that binds the acting Role for the aspects.

    Returns:
        task_data (dict): Updated Task record with status "closed".
    """
    commands = TaskStatusCommands(store=store)
    try:
        task_data = commands.close_task(task_id=task_id)
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied))
    except ValueError as refusal:
        raise HTTPException(status_code=409, detail=str(refusal))
    return task_data


# Woven by aspects (authorization + audit) on TaskStatusCommands (see domain/work_plan.py).
@router.post("/tasks/{task_id}/reopen", response_model=TaskResponse)
def reopen_task(
    task_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
    _actor: None = Depends(set_request_actor),
) -> dict:
    """Reopens a reported or closed Task back to pending, on behalf of the Advisor.

    Args:
        task_id (str): Task identifier.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        _actor (None): Dependency that binds the acting Role for the aspects.

    Returns:
        task_data (dict): Updated Task record with status "pending".
    """
    commands = TaskStatusCommands(store=store)
    try:
        task_data = commands.reopen_task(task_id=task_id)
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied))
    except ValueError as refusal:
        raise HTTPException(status_code=409, detail=str(refusal))
    return task_data


# Woven by aspects (authorization + audit) on PlannedActivityCommands (see domain/work_plan.py).
@router.post(
    "/students/{enrollment}/work-plan/planned-activities", response_model=PlannedActivityResponse, status_code=201
)
def post_planned_activity(
    enrollment: str,
    body: CreatePlannedActivityRequest,
    store: WorkPlanStore = Depends(get_work_plan_store),
    _actor: None = Depends(set_request_actor),
) -> dict:
    """Adds a planned course/component to a Student's active WorkPlan, on behalf of the Advisor.

    Args:
        enrollment (str): Student enrollment.
        body (CreatePlannedActivityRequest): Planned activity fields.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        _actor (None): Dependency that binds the acting Role for the aspects.

    Returns:
        created_activity (dict): The newly added planned activity.
    """
    commands = PlannedActivityCommands(store=store)
    try:
        created_activity = commands.add_planned_activity(
            enrollment=enrollment, name=body.name, credits=body.credits, expected_semester=body.expected_semester
        )
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied))
    except ValueError as refusal:
        raise HTTPException(status_code=404, detail=str(refusal))
    return created_activity


# Woven by aspects (authorization + audit) on PlannedActivityCommands (see domain/work_plan.py).
@router.delete("/students/{enrollment}/work-plan/planned-activities/{activity_id}", status_code=204)
def delete_planned_activity(
    enrollment: str,
    activity_id: str,
    store: WorkPlanStore = Depends(get_work_plan_store),
    _actor: None = Depends(set_request_actor),
) -> Response:
    """Removes a planned course/component from a Student's active WorkPlan, on behalf of the Advisor.

    Args:
        enrollment (str): Student enrollment.
        activity_id (str): Identifier of the planned activity to remove.
        store (WorkPlanStore): Injected WorkPlan data-layer store.
        _actor (None): Dependency that binds the acting Role for the aspects.

    Returns:
        response (Response): Empty response.
    """
    commands = PlannedActivityCommands(store=store)
    try:
        commands.remove_planned_activity(enrollment=enrollment, activity_id=activity_id)
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied))
    except ValueError as refusal:
        raise HTTPException(status_code=404, detail=str(refusal))
    return Response(status_code=204)
