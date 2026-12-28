"""Tests for WorkPlan templates and automatic copying into WorkPlans."""

from fastapi.testclient import TestClient

from api.main import app
from api.work_plan_templates import get_work_plan_template_store
from api.work_plans import get_work_plan_store


class FakeTemplateStore:
    def __init__(self) -> None:
        self.work_plan_templates: list[dict] = []
        self.stage_templates: list[dict] = []
        self.task_templates: list[dict] = []

    def save_work_plan_template(self, template: dict) -> dict:
        self.work_plan_templates.append(template)
        return template

    def list_work_plan_templates(self, include_inactive: bool = False) -> list[dict]:
        if include_inactive:
            return self.work_plan_templates
        return [template for template in self.work_plan_templates if template.get("active")]

    def get_work_plan_template(self, template_id: str) -> dict | None:
        return next(
            (template for template in self.work_plan_templates if template.get("work_plan_template_id") == template_id),
            None,
        )

    def save_stage_template(self, stage_template: dict) -> dict:
        self.stage_templates.append(stage_template)
        return stage_template

    def save_task_template(self, task_template: dict) -> dict:
        self.task_templates.append(task_template)
        return task_template

    def list_stage_templates(
        self, include_inactive: bool = False, work_plan_template_id: str | None = None
    ) -> list[dict]:
        templates = self.stage_templates
        if work_plan_template_id is not None:
            templates = [
                template for template in templates if template.get("work_plan_template_id") == work_plan_template_id
            ]
        if include_inactive:
            return templates
        return [template for template in templates if template.get("active")]

    def list_task_templates(self, stage_template_id: str, include_inactive: bool = False) -> list[dict]:
        templates = [
            template for template in self.task_templates if template.get("stage_template_id") == stage_template_id
        ]
        if include_inactive:
            return templates
        return [template for template in templates if template.get("active")]


class FakeWorkPlanStore:
    def __init__(self) -> None:
        self.work_plans: list[dict] = []
        self.stages: list[dict] = []
        self.tasks: list[dict] = []

    def get_work_plan_for_student(self, enrollment: str) -> dict | None:
        for work_plan in self.work_plans:
            if work_plan.get("enrollment") == enrollment:
                return work_plan
        return None

    def save_work_plan(self, work_plan: dict) -> dict:
        self.work_plans.append(work_plan)
        return work_plan

    def save_stage(self, stage: dict) -> dict:
        self.stages.append(stage)
        return stage

    def save_task(self, task: dict) -> dict:
        self.tasks.append(task)
        return task


def test_creating_work_plan_copies_active_templates() -> None:
    template_store = FakeTemplateStore()
    work_plan_store = FakeWorkPlanStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    app.dependency_overrides[get_work_plan_store] = lambda: work_plan_store
    client = TestClient(app)

    stage_response = client.post(
        "/stage-templates",
        json={
            "title": "Qualificação",
            "description": "Preparação da qualificação",
            "default_order": 1,
            "recommended_month_offset": 18,
        },
    )
    assert stage_response.status_code == 201
    stage_template_id = stage_response.json()["stage_template_id"]

    task_response = client.post(
        f"/stage-templates/{stage_template_id}/task-templates",
        json={"title": "Enviar texto à banca", "description": "Enviar versão para leitura", "default_order": 1},
    )
    assert task_response.status_code == 201

    response = client.post("/students/2026000001/work-plan", json={"title": "Plano de estudos", "study_plan": {}})

    assert response.status_code == 201
    assert work_plan_store.stages[0]["title"] == "Qualificação"
    assert work_plan_store.stages[0]["stage_template_id"] == stage_template_id
    assert work_plan_store.tasks[0]["title"] == "Enviar texto à banca"
    assert work_plan_store.tasks[0]["task_template_id"] == task_response.json()["task_template_id"]
    assert work_plan_store.tasks[0]["status"] == "pending"

    app.dependency_overrides.clear()


def test_advisor_chooses_one_work_plan_template() -> None:
    """Creating a WorkPlan copies only the selected template snapshot."""
    template_store = FakeTemplateStore()
    work_plan_store = FakeWorkPlanStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    app.dependency_overrides[get_work_plan_store] = lambda: work_plan_store
    client = TestClient(app)

    first_template = client.post(
        "/work-plan-templates",
        json={"title": "Percurso com qualificação", "description": "Fluxo de qualificação."},
    )
    second_template = client.post(
        "/work-plan-templates",
        json={"title": "Percurso sem qualificação", "description": "Fluxo alternativo."},
    )
    assert first_template.status_code == 201
    assert second_template.status_code == 201
    first_id = first_template.json()["work_plan_template_id"]
    second_id = second_template.json()["work_plan_template_id"]

    first_stage = client.post(
        "/stage-templates",
        json={
            "title": "Qualificação",
            "description": "Preparação",
            "default_order": 1,
            "recommended_month_offset": 12,
            "work_plan_template_id": first_id,
        },
    )
    second_stage = client.post(
        "/stage-templates",
        json={
            "title": "Pesquisa aplicada",
            "description": "Desenvolvimento",
            "default_order": 1,
            "recommended_month_offset": 12,
            "work_plan_template_id": second_id,
        },
    )
    assert first_stage.status_code == 201
    assert second_stage.status_code == 201

    first_plan = client.post(
        "/students/2026000001/work-plan",
        json={"title": "Plano de estudos", "study_plan": {}, "work_plan_template_id": first_id},
    )
    second_plan = client.post(
        "/students/2026000003/work-plan",
        json={"title": "Plano de estudos", "study_plan": {}, "work_plan_template_id": second_id},
    )

    assert first_plan.status_code == 201
    assert second_plan.status_code == 201
    assert [stage["title"] for stage in work_plan_store.stages] == ["Qualificação", "Pesquisa aplicada"]
    assert first_plan.json()["work_plan_template_id"] == first_id
    assert second_plan.json()["work_plan_template_id"] == second_id
    app.dependency_overrides.clear()


def test_advisor_can_create_blank_work_plan_without_template_stages() -> None:
    """An explicit null template creates an empty editable WorkPlan."""
    template_store = FakeTemplateStore()
    work_plan_store = FakeWorkPlanStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    app.dependency_overrides[get_work_plan_store] = lambda: work_plan_store
    client = TestClient(app)

    response = client.post(
        "/students/2026000001/work-plan",
        json={"title": "Plano em branco", "study_plan": {}, "work_plan_template_id": None},
    )

    assert response.status_code == 201
    assert response.json()["work_plan_template_id"] is None
    assert work_plan_store.stages == []
    app.dependency_overrides.clear()


def test_coordination_updates_stage_template() -> None:
    """Coordenação pode editar campos de um StageTemplate existente."""
    template_store = FakeTemplateStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    client = TestClient(app)

    create = client.post(
        "/stage-templates",
        json={"title": "Original", "description": "desc", "default_order": 1, "recommended_month_offset": 12},
    )
    assert create.status_code == 201
    st_id = create.json()["stage_template_id"]

    patch = client.patch(
        f"/stage-templates/{st_id}",
        json={"title": "Atualizado", "description": "nova desc", "default_order": 5, "recommended_month_offset": 24},
    )
    assert patch.status_code == 200
    data = patch.json()
    assert data["title"] == "Atualizado"
    assert data["description"] == "nova desc"
    assert data["default_order"] == 5
    assert data["recommended_month_offset"] == 24
    app.dependency_overrides.clear()


def test_stage_template_update_preserves_parent_model() -> None:
    """Editing an activity does not detach it from its WorkPlan template."""
    template_store = FakeTemplateStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    client = TestClient(app)

    model = client.post("/work-plan-templates", json={"title": "Modelo", "description": ""})
    model_id = model.json()["work_plan_template_id"]
    stage = client.post(
        "/stage-templates",
        json={
            "title": "Atividade original",
            "description": "desc",
            "default_order": 1,
            "recommended_month_offset": None,
            "work_plan_template_id": model_id,
        },
    )
    stage_id = stage.json()["stage_template_id"]

    patch = client.patch(
        f"/stage-templates/{stage_id}",
        json={"title": "Atividade atualizada", "description": "nova", "default_order": 2},
    )

    assert patch.status_code == 200
    assert patch.json()["work_plan_template_id"] == model_id
    app.dependency_overrides.clear()


def test_coordination_deactivates_task_template() -> None:
    """Coordenação pode desativar um TaskTemplate (ativa → inactive)."""
    template_store = FakeTemplateStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    client = TestClient(app)

    stage = client.post(
        "/stage-templates",
        json={"title": "S", "description": "", "default_order": 1, "recommended_month_offset": None},
    )
    assert stage.status_code == 201
    stage_id = stage.json()["stage_template_id"]
    task = client.post(
        f"/stage-templates/{stage_id}/task-templates",
        json={"title": "T", "description": "", "default_order": 1},
    )
    assert task.status_code == 201
    task_id = task.json()["task_template_id"]

    deactivate = client.post(f"/task-templates/{task_id}/deactivate")
    assert deactivate.status_code == 200

    list_resp = client.get(f"/stage-templates/{stage_id}/task-templates")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 0

    list_all = client.get(f"/stage-templates/{stage_id}/task-templates?include_inactive=true")
    assert list_all.status_code == 200
    assert len(list_all.json()) == 1
    assert list_all.json()[0]["active"] is False

    app.dependency_overrides.clear()


def test_inactive_stage_template_is_not_copied_to_new_work_plan() -> None:
    """StageTemplates marcados como inativos não devem aparecer no WorkPlan criado."""
    template_store = FakeTemplateStore()
    work_plan_store = FakeWorkPlanStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    app.dependency_overrides[get_work_plan_store] = lambda: work_plan_store
    client = TestClient(app)

    active_resp = client.post(
        "/stage-templates",
        json={"title": "Ativo", "description": "ativo", "default_order": 1, "recommended_month_offset": None},
    )
    assert active_resp.status_code == 201
    active_id = active_resp.json()["stage_template_id"]
    inactive_resp = client.post(
        "/stage-templates",
        json={"title": "Inativo", "description": "inativo", "default_order": 2, "recommended_month_offset": None},
    )
    assert inactive_resp.status_code == 201
    inactive_id = inactive_resp.json()["stage_template_id"]

    deactivate = client.post(f"/stage-templates/{inactive_id}/deactivate")
    assert deactivate.status_code == 200

    wp_resp = client.post("/students/2026000001/work-plan", json={"title": "Plano", "study_plan": {}})
    assert wp_resp.status_code == 201

    assert len(work_plan_store.stages) == 1
    assert work_plan_store.stages[0]["stage_template_id"] == active_id

    app.dependency_overrides.clear()


def test_inactive_task_template_is_not_copied_to_new_work_plan() -> None:
    """TaskTemplates inativos não devem ser copiados nas Tasks do WorkPlan."""
    template_store = FakeTemplateStore()
    work_plan_store = FakeWorkPlanStore()
    app.dependency_overrides[get_work_plan_template_store] = lambda: template_store
    app.dependency_overrides[get_work_plan_store] = lambda: work_plan_store
    client = TestClient(app)
    # Stage ativo
    stage_resp = client.post(
        "/stage-templates",
        json={"title": "Qualificação", "description": "", "default_order": 1, "recommended_month_offset": None},
    )
    assert stage_resp.status_code == 201
    stage_id = stage_resp.json()["stage_template_id"]

    active_task = client.post(
        f"/stage-templates/{stage_id}/task-templates",
        json={"title": "Ativa", "description": "", "default_order": 1},
    )
    assert active_task.status_code == 201
    active_id = active_task.json()["task_template_id"]

    inactive_task = client.post(
        f"/stage-templates/{stage_id}/task-templates",
        json={"title": "Inativa", "description": "", "default_order": 2},
    )
    assert inactive_task.status_code == 201
    inactive_id = inactive_task.json()["task_template_id"]

    deact = client.post(f"/task-templates/{inactive_id}/deactivate")
    assert deact.status_code == 200

    wp_resp = client.post("/students/2026000001/work-plan", json={"title": "Plano", "study_plan": {}})
    assert wp_resp.status_code == 201

    assert len(work_plan_store.tasks) == 1
    assert work_plan_store.tasks[0]["task_template_id"] == active_id
    assert work_plan_store.tasks[0]["status"] == "pending"
    app.dependency_overrides.clear()
