"""FastAPI router for WorkPlan template management (StageTemplate & TaskTemplate)."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import uuid4


# Dependency injection – in production this would return the real store.
# In tests the dependency is overridden with a FakeTemplateStore.
def get_work_plan_template_store():
    from data.work_plan_templates import WorkPlanTemplateStore

    return WorkPlanTemplateStore()


router = APIRouter(tags=["WorkPlan Templates"])


# ---------- Pydantic schemas ----------
class StageTemplateCreate(BaseModel):
    title: str = Field(..., description="Template title")
    description: str = Field(..., description="Template description")
    default_order: int = Field(..., description="Suggested order in a WorkPlan")
    recommended_month_offset: Optional[int] = Field(None, description="Optional month offset from admission")
    work_plan_template_id: str | None = Field(None, description="Parent WorkPlan template identifier")


class StageTemplateResponse(StageTemplateCreate):
    stage_template_id: str = Field(..., description="Identifier of the stage template")
    active: bool = Field(True, description="Whether the template is active")


class TaskTemplateCreate(BaseModel):
    title: str = Field(..., description="Task title")
    description: str = Field(..., description="Task description")
    default_order: int = Field(..., description="Suggested order inside the stage")


class TaskTemplateResponse(TaskTemplateCreate):
    task_template_id: str = Field(..., description="Identifier of the task template")
    stage_template_id: str = Field(..., description="Parent stage template identifier")
    active: bool = Field(True, description="Whether the task template is active")


class WorkPlanTemplateCreate(BaseModel):
    """Payload for a reusable WorkPlan template."""

    title: str
    description: str = ""


class WorkPlanTemplateResponse(WorkPlanTemplateCreate):
    """Reusable WorkPlan template returned by the API."""

    work_plan_template_id: str
    active: bool = True


# ---------- Helper to inject store ----------
def _store(dep=Depends(get_work_plan_template_store)):
    return dep


@router.post("/work-plan-templates", response_model=WorkPlanTemplateResponse, status_code=status.HTTP_201_CREATED)
def create_work_plan_template(payload: WorkPlanTemplateCreate, store=Depends(_store)):
    """Creates a reusable named WorkPlan template."""
    template = payload.model_dump()
    template.update({"work_plan_template_id": f"plan-template-{uuid4().hex}", "active": True})
    store.save_work_plan_template(template)
    return template


@router.get("/work-plan-templates", response_model=List[WorkPlanTemplateResponse])
def list_work_plan_templates(include_inactive: bool = Query(False), store=Depends(_store)):
    """Lists reusable WorkPlan templates for the creation flow."""
    return store.list_work_plan_templates(include_inactive=include_inactive)


# StageTemplate endpoints
@router.post("/stage-templates", response_model=StageTemplateResponse, status_code=status.HTTP_201_CREATED)
def create_stage_template(payload: StageTemplateCreate, store=Depends(_store)):
    stage_template_id = f"stage-{uuid4().hex}"
    data = payload.model_dump()
    data.update({"stage_template_id": stage_template_id, "active": True})
    store.save_stage_template(data)
    return data


@router.get("/stage-templates", response_model=List[StageTemplateResponse])
def list_stage_templates(
    include_inactive: bool = Query(False),
    work_plan_template_id: str | None = Query(None),
    store=Depends(_store),
):
    return store.list_stage_templates(include_inactive=include_inactive, work_plan_template_id=work_plan_template_id)


@router.patch("/stage-templates/{stage_template_id}", response_model=StageTemplateResponse)
def update_stage_template(stage_template_id: str, payload: StageTemplateCreate, store=Depends(_store)):
    values = payload.model_dump(exclude_unset=True)
    if hasattr(store, "update_stage_template"):
        updated = store.update_stage_template(stage_template_id, values)
        if updated is None:
            raise HTTPException(status_code=404, detail="StageTemplate not found")
        return updated

    for tmpl in store.stage_templates:
        if tmpl["stage_template_id"] == stage_template_id:
            tmpl.update(values)
            return tmpl
    raise HTTPException(status_code=404, detail="StageTemplate not found")


@router.post("/stage-templates/{stage_template_id}/deactivate", status_code=status.HTTP_200_OK)
def deactivate_stage_template(stage_template_id: str, store=Depends(_store)):
    if hasattr(store, "deactivate_stage"):
        store.deactivate_stage(stage_template_id)
    else:
        for template in store.stage_templates:
            if template.get("stage_template_id") == stage_template_id:
                template["active"] = False
                break
    return {"detail": "deactivated"}


# TaskTemplate endpoints
@router.get("/stage-templates/{stage_template_id}/task-templates", response_model=List[TaskTemplateResponse])
def list_task_templates(stage_template_id: str, include_inactive: bool = Query(False), store=Depends(_store)):
    return store.list_task_templates(stage_template_id=stage_template_id, include_inactive=include_inactive)


@router.post(
    "/stage-templates/{stage_template_id}/task-templates",
    response_model=TaskTemplateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task_template(stage_template_id: str, payload: TaskTemplateCreate, store=Depends(_store)):
    task_template_id = f"task-{uuid4().hex}"
    data = payload.model_dump()
    data.update({"task_template_id": task_template_id, "stage_template_id": stage_template_id, "active": True})
    store.save_task_template(data)
    return data


@router.patch("/task-templates/{task_template_id}", response_model=TaskTemplateResponse)
def update_task_template(task_template_id: str, payload: TaskTemplateCreate, store=Depends(_store)):
    values = payload.model_dump(exclude_unset=True)
    if hasattr(store, "update_task_template"):
        updated = store.update_task_template(task_template_id, values)
        if updated is None:
            raise HTTPException(status_code=404, detail="TaskTemplate not found")
        return updated

    for tmpl in store.task_templates:
        if tmpl["task_template_id"] == task_template_id:
            tmpl.update(values)
            return tmpl
    raise HTTPException(status_code=404, detail="TaskTemplate not found")


@router.post("/task-templates/{task_template_id}/deactivate", status_code=status.HTTP_200_OK)
def deactivate_task_template(task_template_id: str, store=Depends(_store)):
    if hasattr(store, "deactivate_task"):
        store.deactivate_task(task_template_id)
    else:
        for template in store.task_templates:
            if template.get("task_template_id") == task_template_id:
                template["active"] = False
                break
    return {"detail": "deactivated"}
