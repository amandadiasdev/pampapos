"""Domain entities and operations for student WorkPlans.

WorkPlan, Stage, and Task describe planning records attached to a Student. This
module creates those records and keeps persistence in the data layer. Task
status transitions are woven by aspects (authorization + audit) through
TaskStatusCommands (ADR 0009): a Student may only report a Task done; only an
Advisor may close or reopen it (see CONTEXT.md, TaskStatus).
"""

from dataclasses import dataclass
from typing import Any, Optional
from uuid import uuid4

from aspects.authorization import requires_role
from aspects.weaving import AspectWovenBase


@dataclass
class WorkPlan:
    """Represents a student's study plan."""

    work_plan_id: str
    enrollment: str
    title: str
    study_plan: dict[str, Any]
    work_plan_template_id: Optional[str] = None


# Updated Stage dataclass with template linkage and additional fields
@dataclass
class Stage:
    """Represents a stage inside a WorkPlan, possibly derived from a StageTemplate."""

    stage_id: str
    work_plan_id: str
    title: str
    # New fields
    stage_template_id: Optional[str] = None
    description: Optional[str] = None
    default_order: Optional[int] = None
    recommended_month_offset: Optional[int] = None


# Updated Task dataclass with template linkage and additional fields
@dataclass
class Task:
    """Represents a task inside a Stage, possibly derived from a TaskTemplate."""

    task_id: str
    stage_id: str
    title: str
    status: str
    # New fields
    task_template_id: Optional[str] = None
    description: Optional[str] = None
    default_order: Optional[int] = None


def ensure_planned_activity_ids(study_plan: dict[str, Any]) -> dict[str, Any]:
    """Assigns an activity_id to every planned activity that doesn't already have one.

    A planned activity without an activity_id (e.g. one of the form's default
    rows) cannot later be targeted by the remove-planned-activity endpoint, so
    every planned activity gets one as soon as it is persisted.

    Args:
        study_plan (dict[str, Any]): Current study_plan fields.

    Returns:
        normalized_study_plan (dict[str, Any]): study_plan with every planned activity carrying an activity_id.
    """
    planned_activities = study_plan.get("planned_activities", [])
    normalized_activities = [
        activity if activity.get("activity_id") else {**activity, "activity_id": str(uuid4())}
        for activity in planned_activities
    ]
    return {**study_plan, "planned_activities": normalized_activities}


def create_work_plan(
    enrollment: str,
    title: str,
    study_plan: dict[str, Any] | None = None,
    work_plan_template_id: str | None = None,
) -> WorkPlan:
    """Creates the active WorkPlan for a Student.

    Args:
        enrollment (str): Student enrollment.
        title (str): WorkPlan title.
        study_plan (dict[str, Any] | None): Study plan fields from the official form.
        work_plan_template_id (str | None): Selected reusable template, when any.

    Returns:
        work_plan (WorkPlan): Created WorkPlan.
    """
    normalized_study_plan = ensure_planned_activity_ids(study_plan or {})
    work_plan = WorkPlan(
        work_plan_id=str(uuid4()),
        enrollment=enrollment,
        title=title,
        study_plan=normalized_study_plan,
        work_plan_template_id=work_plan_template_id,
    )
    return work_plan


def add_stage(
    work_plan_id: str,
    title: str,
    stage_template_id: Optional[str] = None,
    description: Optional[str] = None,
    default_order: Optional[int] = None,
    recommended_month_offset: Optional[int] = None,
) -> Stage:
    """Adds a Stage to a WorkPlan.

    Args:
        work_plan_id (str): Parent WorkPlan identifier.
        title (str): Stage title.
        stage_template_id (Optional[str]): Linked template ID.
        description (Optional[str]): Template description.
        default_order (Optional[int]): Suggested order.
        recommended_month_offset (Optional[int]): Optional month offset.

    Returns:
        stage (Stage): Created Stage.
    """
    stage = Stage(
        stage_id=str(uuid4()),
        work_plan_id=work_plan_id,
        title=title,
        stage_template_id=stage_template_id,
        description=description,
        default_order=default_order,
        recommended_month_offset=recommended_month_offset,
    )
    return stage


def apply_report_done(task: dict[str, Any]) -> str:
    """Computes the next TaskStatus when a Student reports a pending Task done.

    Args:
        task (dict[str, Any]): Current Task record.

    Returns:
        next_status (str): "reported_done".

    Raises:
        ValueError: When the Task is not currently "pending".
    """
    if task.get("status") != "pending":
        raise ValueError(f"Tarefa {task.get('task_id')} não está pendente.")
    return "reported_done"


def apply_close(task: dict[str, Any]) -> str:
    """Computes the next TaskStatus when the Advisor closes a reported Task.

    Args:
        task (dict[str, Any]): Current Task record.

    Returns:
        next_status (str): "closed".

    Raises:
        ValueError: When the Task was not reported done by the Student.
    """
    if task.get("status") != "reported_done":
        raise ValueError(f"Tarefa {task.get('task_id')} não foi informada como concluída.")
    return "closed"


def apply_reopen(task: dict[str, Any]) -> str:
    """Computes the next TaskStatus when the Advisor reopens a Task.

    Args:
        task (dict[str, Any]): Current Task record.

    Returns:
        next_status (str): "pending".

    Raises:
        ValueError: When the Task is not "reported_done" or "closed".
    """
    if task.get("status") not in ("reported_done", "closed"):
        raise ValueError(f"Tarefa {task.get('task_id')} não pode ser reaberta.")
    return "pending"


def apply_add_planned_activity(
    study_plan: dict[str, Any], name: str, credits: int, expected_semester: str
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Adds a planned course/component to a WorkPlan's study_plan (no new entity, ADR sprint 05).

    Args:
        study_plan (dict[str, Any]): Current study_plan fields.
        name (str): Course or component name.
        credits (int): Expected credits.
        expected_semester (str): Semester the component is expected to be taken.

    Returns:
        result (tuple[dict[str, Any], dict[str, Any]]): (updated_study_plan, created_activity).
    """
    activity = {"activity_id": str(uuid4()), "name": name, "credits": credits, "expected_semester": expected_semester}
    planned_activities = list(study_plan.get("planned_activities", [])) + [activity]
    updated_study_plan = {**study_plan, "planned_activities": planned_activities}
    return updated_study_plan, activity


def apply_remove_planned_activity(study_plan: dict[str, Any], activity_id: str) -> dict[str, Any]:
    """Removes a planned course/component from a WorkPlan's study_plan.

    Args:
        study_plan (dict[str, Any]): Current study_plan fields.
        activity_id (str): Identifier of the planned activity to remove.

    Returns:
        updated_study_plan (dict[str, Any]): study_plan without the removed activity.

    Raises:
        ValueError: When no planned activity matches activity_id.
    """
    planned_activities = study_plan.get("planned_activities", [])
    remaining_activities = [activity for activity in planned_activities if activity.get("activity_id") != activity_id]
    if len(remaining_activities) == len(planned_activities):
        raise ValueError(f"Componente previsto {activity_id} não encontrado.")
    return {**study_plan, "planned_activities": remaining_activities}


def calculate_stage_completion(tasks: list[dict[str, Any]]) -> str:
    """Calculates a Stage's StageCompletionStatus from its Tasks, at query time.

    Args:
        tasks (list[dict[str, Any]]): Tasks belonging to the Stage.

    Returns:
        stage_completion_status (str): "pending", "awaiting_review", or "fulfilled".
    """
    if not tasks:
        return "pending"
    if all(task.get("status") == "closed" for task in tasks):
        return "fulfilled"
    if any(task.get("status") == "reported_done" for task in tasks):
        return "awaiting_review"
    return "pending"


def add_task(
    stage_id: str,
    title: str,
    task_template_id: Optional[str] = None,
    description: Optional[str] = None,
    default_order: Optional[int] = None,
) -> Task:
    """Adds a Task to a Stage.

    Args:
        stage_id (str): Parent Stage identifier.
        title (str): Task title.
        task_template_id (Optional[str]): Linked task template ID.
        description (Optional[str]): Template description.
        default_order (Optional[int]): Suggested order.

    Returns:
        task (Task): Created Task.
    """
    task = Task(
        task_id=str(uuid4()),
        stage_id=stage_id,
        title=title,
        status="pending",
        task_template_id=task_template_id,
        description=description,
        default_order=default_order,
    )
    return task


class TaskStatusCommands(AspectWovenBase):
    """Role-gated TaskStatus transitions for a WorkPlan Task.

    Woven aspects (ADR 0009, 0011): authorization denies any Role other than
    the one required for each transition; audit records every attempt. The
    data layer is held as state so each command keeps a small signature.
    """

    def __init__(self, store: object):
        self.store = store  # data-layer interface (get_task, update_task)

    @requires_role("student")
    def report_task_done(self, task_id: str) -> dict[str, object]:
        """Reports a pending Task as done, on behalf of the Student.

        Args:
            task_id (str): Task being reported.

        Returns:
            updated_task (dict[str, object]): Task with status "reported_done".
        """
        return self._transition(task_id=task_id, apply_transition=apply_report_done)

    @requires_role("advisor")
    def close_task(self, task_id: str) -> dict[str, object]:
        """Closes a Task the Student reported done, on behalf of the Advisor.

        Args:
            task_id (str): Task being closed.

        Returns:
            updated_task (dict[str, object]): Task with status "closed".
        """
        return self._transition(task_id=task_id, apply_transition=apply_close)

    @requires_role("advisor")
    def reopen_task(self, task_id: str) -> dict[str, object]:
        """Reopens a reported or closed Task back to pending, on behalf of the Advisor.

        Args:
            task_id (str): Task being reopened.

        Returns:
            updated_task (dict[str, object]): Task with status "pending".
        """
        return self._transition(task_id=task_id, apply_transition=apply_reopen)

    def _transition(self, task_id: str, apply_transition: Any) -> dict[str, object]:
        """Loads a Task, computes its next status, and persists it.

        Args:
            task_id (str): Task identifier.
            apply_transition (Callable[[dict], str]): Pure function computing the next status.

        Returns:
            updated_task (dict[str, object]): Task with the transitioned status.
        """
        task = self.store.get_task(task_id=task_id)
        if task is None:
            raise ValueError(f"Tarefa {task_id} não encontrada.")
        next_status = apply_transition(task)
        return self.store.update_task(task_id=task_id, values={"status": next_status})


class PlannedActivityCommands(AspectWovenBase):
    """Advisor-only add/remove of planned courses/components in a WorkPlan.

    Woven aspects (ADR 0009, 0011): only the "advisor" Role may add or remove a
    planned activity; audit records every attempt. Planned activities live
    inside the WorkPlan's study_plan array, not as a new entity (sprint 05).
    """

    def __init__(self, store: object):
        self.store = store  # data-layer interface (get_work_plan_for_student, update_work_plan_for_student)

    @requires_role("advisor")
    def add_planned_activity(
        self, enrollment: str, name: str, credits: int, expected_semester: str
    ) -> dict[str, object]:
        """Adds a planned course/component to a Student's active WorkPlan.

        Args:
            enrollment (str): Student enrollment.
            name (str): Course or component name.
            credits (int): Expected credits.
            expected_semester (str): Semester the component is expected to be taken.

        Returns:
            created_activity (dict[str, object]): The newly added planned activity.
        """
        study_plan = self._get_active_study_plan(enrollment=enrollment)
        updated_study_plan, created_activity = apply_add_planned_activity(
            study_plan=study_plan, name=name, credits=credits, expected_semester=expected_semester
        )
        self.store.update_work_plan_for_student(enrollment=enrollment, values={"study_plan": updated_study_plan})
        return created_activity

    @requires_role("advisor")
    def remove_planned_activity(self, enrollment: str, activity_id: str) -> None:
        """Removes a planned course/component from a Student's active WorkPlan.

        Args:
            enrollment (str): Student enrollment.
            activity_id (str): Identifier of the planned activity to remove.

        Returns:
            None: The WorkPlan is updated in place.
        """
        study_plan = self._get_active_study_plan(enrollment=enrollment)
        updated_study_plan = apply_remove_planned_activity(study_plan=study_plan, activity_id=activity_id)
        self.store.update_work_plan_for_student(enrollment=enrollment, values={"study_plan": updated_study_plan})

    def _get_active_study_plan(self, enrollment: str) -> dict[str, object]:
        """Fetches the study_plan of a Student's active WorkPlan.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            study_plan (dict[str, object]): The active WorkPlan's study_plan fields.

        Raises:
            ValueError: When the Student has no active WorkPlan.
        """
        work_plan = self.store.get_work_plan_for_student(enrollment=enrollment)
        if work_plan is None:
            raise ValueError(f"Discente {enrollment} não possui plano de estudos ativo.")
        return work_plan.get("study_plan", {})
