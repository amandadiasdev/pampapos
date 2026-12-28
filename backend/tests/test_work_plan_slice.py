"""Tests for WorkPlan, Stage, and Task management."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


class FakeWorkPlanStore:
    """In-memory WorkPlan store used by API tests."""

    def __init__(self) -> None:
        """Initializes the fake store.

        Args:
            None.

        Returns:
            None.
        """
        self.work_plans: dict[str, dict] = {}
        self.stages: dict[str, dict] = {}
        self.tasks: dict[str, dict] = {}

    def save_work_plan(self, work_plan: dict) -> dict:
        """Saves a WorkPlan dictionary in memory.

        Args:
            work_plan (dict): WorkPlan data.

        Returns:
            work_plan (dict): Saved WorkPlan data.
        """
        work_plan_id = work_plan.get("work_plan_id", "")
        self.work_plans[work_plan_id] = work_plan
        return work_plan

    def get_work_plan_for_student(self, enrollment: str) -> dict | None:
        """Gets the saved WorkPlan for a student.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            work_plan (dict | None): Saved WorkPlan, or None.
        """
        for work_plan in self.work_plans.values():
            if work_plan.get("enrollment") == enrollment:
                return work_plan
        return None

    def update_work_plan_for_student(self, enrollment: str, values: dict) -> dict | None:
        """Updates the saved WorkPlan for a student.

        Args:
            enrollment (str): Student enrollment.
            values (dict): Updated WorkPlan values.

        Returns:
            work_plan (dict | None): Updated WorkPlan, or None.
        """
        for work_plan_id, work_plan in self.work_plans.items():
            if work_plan.get("enrollment") == enrollment:
                updated_work_plan = {**work_plan, **values}
                self.work_plans[work_plan_id] = updated_work_plan
                return updated_work_plan
        return None

    def save_stage(self, stage: dict) -> dict:
        """Saves a Stage dictionary in memory.

        Args:
            stage (dict): Stage data.

        Returns:
            stage (dict): Saved Stage data.
        """
        stage_id = stage.get("stage_id", "")
        self.stages[stage_id] = stage
        return stage

    def list_stages_for_student(self, enrollment: str) -> list[dict]:
        """Lists Stage records in memory for a student.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            stages (list[dict]): Saved Stage records for the student.
        """
        plan_ids = [
            work_plan.get("work_plan_id")
            for work_plan in self.work_plans.values()
            if work_plan.get("enrollment") == enrollment
        ]
        return [stage for stage in self.stages.values() if stage.get("work_plan_id") in plan_ids]

    def get_stage(self, stage_id: str) -> dict | None:
        """Gets a Stage from the in-memory store.

        Args:
            stage_id (str): Stage identifier.

        Returns:
            stage (dict | None): Saved Stage, or None when not found.
        """
        return self.stages.get(stage_id)

    def update_stage(self, stage_id: str, values: dict) -> dict | None:
        """Updates a Stage in-memory.

        Args:
            stage_id (str): Stage identifier.
            values (dict): New Stage values.

        Returns:
            stage (dict | None): Updated Stage, or None when missing.
        """
        stage = self.stages.get(stage_id)
        if stage is None:
            return None
        updated_stage = {**stage, **values}
        self.stages[stage_id] = updated_stage
        return updated_stage

    def delete_stage(self, stage_id: str) -> bool:
        """Deletes a Stage in-memory and all linked tasks.

        Args:
            stage_id (str): Stage identifier.

        Returns:
            was_deleted (bool): True when the stage was deleted.
        """
        if stage_id not in self.stages:
            return False
        del self.stages[stage_id]
        task_ids = [task_id for task_id, task in self.tasks.items() if task.get("stage_id") == stage_id]
        for task_id in task_ids:
            del self.tasks[task_id]
        return True

    def save_task(self, task: dict) -> dict:
        """Saves a Task dictionary in memory.

        Args:
            task (dict): Task data.

        Returns:
            task (dict): Saved Task data.
        """
        task_id = task.get("task_id", "")
        self.tasks[task_id] = task
        return task

    def update_task(self, task_id: str, values: dict) -> dict | None:
        """Updates a Task dictionary in memory.

        Args:
            task_id (str): Task identifier.
            values (dict): Updated Task values.

        Returns:
            task (dict | None): Updated Task, or None.
        """
        task = self.tasks.get(task_id)
        if task is None:
            return None
        updated_task = {**task, **values}
        self.tasks[task_id] = updated_task
        return updated_task

    def delete_task(self, task_id: str) -> bool:
        """Deletes a Task dictionary in memory.

        Args:
            task_id (str): Task identifier.

        Returns:
            was_deleted (bool): True when a Task was deleted.
        """
        was_deleted = task_id in self.tasks
        if was_deleted:
            del self.tasks[task_id]
        return was_deleted

    def get_task(self, task_id: str) -> dict | None:
        """Gets a Task from the in-memory store.

        Args:
            task_id (str): Task identifier.

        Returns:
            task (dict | None): Saved Task, or None when not found.
        """
        return self.tasks.get(task_id)

    def list_tasks_for_stage(self, stage_id: str) -> list[dict]:
        """Lists Tasks linked to a Stage in memory.

        Args:
            stage_id (str): Stage identifier.

        Returns:
            tasks (list[dict]): Tasks belonging to the stage.
        """
        return [task for task in self.tasks.values() if task.get("stage_id") == stage_id]

    def list_tasks_for_student(self, enrollment: str) -> list[dict]:
        """Lists tasks linked to a student WorkPlan.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            tasks (list[dict]): Tasks linked to the student.
        """
        plan_ids = [
            work_plan.get("work_plan_id")
            for work_plan in self.work_plans.values()
            if work_plan.get("enrollment") == enrollment
        ]
        stage_ids = [stage.get("stage_id") for stage in self.stages.values() if stage.get("work_plan_id") in plan_ids]
        tasks = [task for task in self.tasks.values() if task.get("stage_id") in stage_ids]
        return tasks


class EmptyTemplateStore:
    """In-memory WorkPlan template store with no active templates."""

    def list_stage_templates(self) -> list[dict]:
        """Lists active StageTemplate records.

        Args:
            None.

        Returns:
            stage_templates (list[dict]): Empty list of templates.
        """
        stage_templates: list[dict] = []
        return stage_templates

    def list_task_templates(self, stage_template_id: str) -> list[dict]:
        """Lists active TaskTemplate records for a StageTemplate.

        Args:
            stage_template_id (str): StageTemplate identifier.

        Returns:
            task_templates (list[dict]): Empty list of templates.
        """
        task_templates: list[dict] = []
        return task_templates


def test_work_plan_lists_stage_tasks_for_student() -> None:
    """Checks the public WorkPlan API flow from plan creation to task listing."""
    from api.work_plan_templates import get_work_plan_template_store
    from api.work_plans import get_work_plan_store, router

    store = FakeWorkPlanStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_work_plan_store] = lambda: store
    app.dependency_overrides[get_work_plan_template_store] = lambda: EmptyTemplateStore()
    client = TestClient(app)

    plan_response = client.post(
        "/students/2026000001/work-plan",
        json={
            "title": "Plano de estudos",
            "study_plan": {
                "course_name": "Mestrado Profissional em Engenharia de Software",
                "research_line": "Eng. de Software Aplicada",
                "entry_semester": "2026/1",
                "expected_completion_semester": "2028/1",
                "planned_activities": [
                    {
                        "name": "Otimização e Complexidade de Algoritmos",
                        "credits": 4,
                        "expected_semester": "2026/2",
                    }
                ],
                "other_activities": [{"title": "Revisão sistemática", "is_done": False}],
                "target_venues": ["Simpósio Brasileiro de Engenharia de Software"],
                "research_theme": "Plataformas acadêmicas para acompanhamento discente",
            },
        },
    )
    stage_response = client.post(
        f"/work-plans/{plan_response.json().get('work_plan_id')}/stages",
        json={"title": "Escrita"},
    )
    task_response = client.post(
        f"/stages/{stage_response.json().get('stage_id')}/tasks",
        json={"title": "Revisar introdução"},
    )
    stage_list_response = client.get("/students/2026000001/stages")
    saved_plan_response = client.get("/students/2026000001/work-plan")
    update_response = client.put(
        "/students/2026000001/work-plan",
        json={
            "title": "Plano de estudos revisado",
            "study_plan": {
                "course_name": "Mestrado Profissional em Engenharia de Software",
                "research_line": "Computação Aplicada",
                "entry_semester": "2026/1",
                "expected_completion_semester": "2028/2",
                "planned_activities": [],
                "other_activities": [],
                "target_venues": [],
                "research_theme": "Tema revisado",
            },
        },
    )
    tasks_response = client.get("/students/2026000001/tasks")
    task_id = task_response.json().get("task_id")
    edited_task_response = client.patch(f"/tasks/{task_id}", json={"title": "Revisar metodologia"})
    delete_task_response = client.delete(f"/tasks/{task_id}")
    empty_tasks_response = client.get("/students/2026000001/tasks")
    update_stage_response = client.patch(
        f"/stages/{stage_response.json().get('stage_id')}",
        json={"title": "Atividade de escrita"},
    )
    delete_stage_response = client.delete(f"/stages/{stage_response.json().get('stage_id')}")
    empty_stage_list_response = client.get("/students/2026000001/stages")

    assert plan_response.status_code == 201
    assert plan_response.json().get("study_plan", {}).get("research_line") == "Eng. de Software Aplicada"
    assert plan_response.json().get("study_plan", {}).get("planned_activities", [])[0].get("credits") == 4
    assert saved_plan_response.status_code == 200
    assert saved_plan_response.json().get("study_plan", {}).get("research_theme") == (
        "Plataformas acadêmicas para acompanhamento discente"
    )
    assert update_response.status_code == 200
    assert update_response.json().get("study_plan", {}).get("research_line") == "Computação Aplicada"
    assert stage_response.status_code == 201
    assert stage_list_response.status_code == 200
    assert stage_list_response.json()[0].get("title") == "Escrita"
    assert task_response.status_code == 201
    assert tasks_response.status_code == 200
    assert tasks_response.json()[0].get("title") == "Revisar introdução"
    assert edited_task_response.status_code == 200
    assert edited_task_response.json().get("title") == "Revisar metodologia"
    assert edited_task_response.json().get("status") == "pending"
    assert delete_task_response.status_code == 204
    assert empty_tasks_response.json() == []
    assert update_stage_response.status_code == 200
    assert update_stage_response.json().get("title") == "Atividade de escrita"
    assert empty_stage_list_response.json() == []
    assert delete_stage_response.status_code == 204


def test_work_plan_rejects_second_live_plan_for_student() -> None:
    """Checks that a student has only one live WorkPlan."""
    from api.work_plan_templates import get_work_plan_template_store
    from api.work_plans import get_work_plan_store, router

    store = FakeWorkPlanStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_work_plan_store] = lambda: store
    app.dependency_overrides[get_work_plan_template_store] = lambda: EmptyTemplateStore()
    client = TestClient(app)

    first_response = client.post("/students/2026000001/work-plan", json={"title": "Plano de estudos"})
    second_response = client.post("/students/2026000001/work-plan", json={"title": "Plano duplicado"})

    assert first_response.status_code == 201
    assert second_response.status_code == 409


class FakeStudentStoreForWorkPlan:
    """In-memory stand-in for StudentStore, used to check regime on WorkPlan creation."""

    def __init__(self, students: dict[str, dict] | None = None) -> None:
        self.students = students or {}

    def get(self, enrollment: str) -> dict | None:
        return self.students.get(enrollment)


def _role_headers(role: str, actor_id: str = "actor-1") -> dict[str, str]:
    """Builds the X-Actor-Role/X-Actor-Id headers used by the aspects (ADR 0007)."""
    return {"X-Actor-Role": role, "X-Actor-Id": actor_id}


def _build_work_plan_client(students: dict[str, dict] | None = None) -> TestClient:
    """Builds a TestClient wired to the WorkPlan router with fake stores."""
    from api.students import get_student_store
    from api.work_plan_templates import get_work_plan_template_store
    from api.work_plans import get_work_plan_store, router

    store = FakeWorkPlanStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_work_plan_store] = lambda: store
    app.dependency_overrides[get_work_plan_template_store] = lambda: EmptyTemplateStore()
    app.dependency_overrides[get_student_store] = lambda: FakeStudentStoreForWorkPlan(students)
    return TestClient(app)


def _create_pending_task(client: TestClient, enrollment: str = "2026000001") -> str:
    """Creates a WorkPlan, a Stage, and a Task for the enrollment; returns the task_id."""
    plan_response = client.post(f"/students/{enrollment}/work-plan", json={"title": "Plano de estudos"})
    stage_response = client.post(
        f"/work-plans/{plan_response.json()['work_plan_id']}/stages", json={"title": "Escrita"}
    )
    task_response = client.post(
        f"/stages/{stage_response.json()['stage_id']}/tasks", json={"title": "Revisar introdução"}
    )
    return task_response.json()["task_id"]


def test_student_reports_pending_task_as_done() -> None:
    """Checks a student can report a pending task as done."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)

    report_response = client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("student"))

    assert report_response.status_code == 200
    assert report_response.json().get("status") == "reported_done"


def test_advisor_cannot_report_task_done() -> None:
    """Checks only the Student may report her own Task done."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)

    report_response = client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("advisor"))

    assert report_response.status_code == 403


def test_advisor_closes_a_reported_task() -> None:
    """Checks the Advisor can close a Task the Student reported done."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)
    client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("student"))

    close_response = client.post(f"/tasks/{task_id}/close", headers=_role_headers("advisor"))

    assert close_response.status_code == 200
    assert close_response.json().get("status") == "closed"


def test_student_cannot_close_a_task() -> None:
    """Checks the Student may not close her own reported Task."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)
    client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("student"))

    close_response = client.post(f"/tasks/{task_id}/close", headers=_role_headers("student"))

    assert close_response.status_code == 403


def test_advisor_reopens_a_closed_task() -> None:
    """Checks the Advisor can reopen a closed Task back to pending."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)
    client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("student"))
    client.post(f"/tasks/{task_id}/close", headers=_role_headers("advisor"))

    reopen_response = client.post(f"/tasks/{task_id}/reopen", headers=_role_headers("advisor"))

    assert reopen_response.status_code == 200
    assert reopen_response.json().get("status") == "pending"


def test_advisor_cannot_close_a_pending_task() -> None:
    """Checks closing a Task the Student has not reported done is refused."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)

    close_response = client.post(f"/tasks/{task_id}/close", headers=_role_headers("advisor"))

    assert close_response.status_code == 409


def test_advisor_adds_planned_activity() -> None:
    """Checks the Advisor can add a planned course/component to the WorkPlan."""
    client = _build_work_plan_client()
    client.post("/students/2026000001/work-plan", json={"title": "Plano de estudos"})

    add_response = client.post(
        "/students/2026000001/work-plan/planned-activities",
        json={"name": "Sistemas Distribuídos", "credits": 4, "expected_semester": "2026/2"},
        headers=_role_headers("advisor"),
    )

    assert add_response.status_code == 201
    assert add_response.json().get("name") == "Sistemas Distribuídos"
    assert add_response.json().get("credits") == 4

    plan_response = client.get("/students/2026000001/work-plan")
    planned_activities = plan_response.json().get("study_plan", {}).get("planned_activities", [])
    assert any(activity.get("name") == "Sistemas Distribuídos" for activity in planned_activities)


def test_advisor_removes_planned_activity() -> None:
    """Checks the Advisor can remove a planned course/component from the WorkPlan."""
    client = _build_work_plan_client()
    client.post("/students/2026000001/work-plan", json={"title": "Plano de estudos"})
    add_response = client.post(
        "/students/2026000001/work-plan/planned-activities",
        json={"name": "Sistemas Distribuídos", "credits": 4, "expected_semester": "2026/2"},
        headers=_role_headers("advisor"),
    )
    activity_id = add_response.json().get("activity_id")

    remove_response = client.delete(
        f"/students/2026000001/work-plan/planned-activities/{activity_id}",
        headers=_role_headers("advisor"),
    )

    assert remove_response.status_code == 204
    plan_response = client.get("/students/2026000001/work-plan")
    planned_activities = plan_response.json().get("study_plan", {}).get("planned_activities", [])
    assert planned_activities == []


def test_student_cannot_add_or_remove_planned_activity() -> None:
    """Checks only the Advisor may add or remove planned courses/components."""
    client = _build_work_plan_client()
    client.post("/students/2026000001/work-plan", json={"title": "Plano de estudos"})

    add_response = client.post(
        "/students/2026000001/work-plan/planned-activities",
        json={"name": "Sistemas Distribuídos", "credits": 4, "expected_semester": "2026/2"},
        headers=_role_headers("student"),
    )
    remove_response = client.delete(
        "/students/2026000001/work-plan/planned-activities/any-id",
        headers=_role_headers("student"),
    )

    assert add_response.status_code == 403
    assert remove_response.status_code == 403


def _create_stage(client: TestClient, enrollment: str = "2026000001") -> str:
    """Creates a WorkPlan and a Stage for the enrollment; returns the stage_id."""
    plan_response = client.post(f"/students/{enrollment}/work-plan", json={"title": "Plano de estudos"})
    stage_response = client.post(
        f"/work-plans/{plan_response.json()['work_plan_id']}/stages", json={"title": "Escrita"}
    )
    return stage_response.json()["stage_id"]


def test_stage_with_no_tasks_is_pending() -> None:
    """Checks a Stage with no Tasks is calculated as pending."""
    client = _build_work_plan_client()
    stage_id = _create_stage(client)

    completion_response = client.get(f"/stages/{stage_id}/completion")

    assert completion_response.status_code == 200
    assert completion_response.json().get("status") == "pending"


def test_stage_with_all_tasks_closed_is_fulfilled() -> None:
    """Checks a Stage whose Tasks are all closed is calculated as fulfilled."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)
    stage_id = client.get("/students/2026000001/stages").json()[0]["stage_id"]
    client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("student"))
    client.post(f"/tasks/{task_id}/close", headers=_role_headers("advisor"))

    completion_response = client.get(f"/stages/{stage_id}/completion")

    assert completion_response.status_code == 200
    assert completion_response.json().get("status") == "fulfilled"


def test_stage_with_a_reported_task_is_awaiting_review() -> None:
    """Checks a Stage with a reported-but-unclosed Task is awaiting the Advisor's review."""
    client = _build_work_plan_client()
    task_id = _create_pending_task(client)
    stage_id = client.get("/students/2026000001/stages").json()[0]["stage_id"]
    client.post(f"/tasks/{task_id}/report-done", headers=_role_headers("student"))

    completion_response = client.get(f"/stages/{stage_id}/completion")

    assert completion_response.status_code == 200
    assert completion_response.json().get("status") == "awaiting_review"


def test_creating_work_plan_assigns_ids_to_planned_activities_without_one() -> None:
    """Checks planned activities without an activity_id get one on creation, so they can later be removed."""
    client = _build_work_plan_client()

    plan_response = client.post(
        "/students/2026000001/work-plan",
        json={
            "title": "Plano de estudos",
            "study_plan": {
                "planned_activities": [
                    {"name": "Otimização e Complexidade de Algoritmos", "credits": 4, "expected_semester": "2026/2"}
                ]
            },
        },
    )

    planned_activities = plan_response.json().get("study_plan", {}).get("planned_activities", [])
    assert planned_activities[0].get("activity_id")

    remove_response = client.delete(
        f"/students/2026000001/work-plan/planned-activities/{planned_activities[0]['activity_id']}",
        headers=_role_headers("advisor"),
    )
    assert remove_response.status_code == 204


def test_updating_work_plan_assigns_ids_to_new_planned_activities_without_one() -> None:
    """Checks a planned activity added inline through the whole-form PUT also gets an activity_id."""
    client = _build_work_plan_client()
    client.post("/students/2026000001/work-plan", json={"title": "Plano de estudos"})

    update_response = client.put(
        "/students/2026000001/work-plan",
        json={
            "title": "Plano de estudos",
            "study_plan": {
                "planned_activities": [
                    {"name": "Sistemas Distribuídos", "credits": 4, "expected_semester": "2026/2"}
                ]
            },
        },
    )

    planned_activities = update_response.json().get("study_plan", {}).get("planned_activities", [])
    assert planned_activities[0].get("activity_id")


def test_creating_work_plan_for_special_regime_student_is_forbidden() -> None:
    """Checks a special-regime Student cannot receive a WorkPlan (CONTEXT.md: WorkPlan)."""
    client = _build_work_plan_client(students={"2026000002": {"enrollment": "2026000002", "regime": "special"}})

    plan_response = client.post("/students/2026000002/work-plan", json={"title": "Plano de estudos"})

    assert plan_response.status_code == 403


def test_getting_work_plan_for_special_regime_student_is_forbidden() -> None:
    """Checks reading a WorkPlan for a special-regime Student is refused, not a plain 404 (CONTEXT.md: WorkPlan)."""
    client = _build_work_plan_client(students={"2026000002": {"enrollment": "2026000002", "regime": "special"}})

    get_response = client.get("/students/2026000002/work-plan")

    assert get_response.status_code == 403
