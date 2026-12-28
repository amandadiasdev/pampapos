import uuid
from typing import List, Dict
from data.firebase import get_db


class WorkPlanTemplateStore:
    """Firestore data-layer interface for StageTemplate and TaskTemplate."""

    def save_work_plan_template(self, template: Dict) -> Dict:
        """Persists a reusable WorkPlan template."""
        db = get_db()
        template_id = template.get("work_plan_template_id")
        db.collection("work_plan_templates").document(template_id).set(template)
        return template

    def list_work_plan_templates(self, include_inactive: bool = False) -> List[Dict]:
        """Lists reusable WorkPlan templates, active by default."""
        docs = get_db().collection("work_plan_templates").stream()
        templates = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        if include_inactive:
            return templates
        return [template for template in templates if template.get("active")]

    def get_work_plan_template(self, template_id: str) -> Dict | None:
        """Returns one WorkPlan template by identifier."""
        document = get_db().collection("work_plan_templates").document(template_id).get()
        return document.to_dict() if document.exists else None

    # StageTemplate
    def save_stage_template(self, stage_template: Dict) -> Dict:
        db = get_db()
        stage_template_id = stage_template.get("stage_template_id")
        db.collection("stage_templates").document(stage_template_id).set(stage_template)
        return stage_template

    def list_stage_templates(
        self, include_inactive: bool = False, work_plan_template_id: str | None = None
    ) -> List[Dict]:
        db = get_db()
        docs = db.collection("stage_templates").stream()
        templates = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        if work_plan_template_id is not None:
            templates = [
                template for template in templates if template.get("work_plan_template_id") == work_plan_template_id
            ]
        if include_inactive:
            return templates
        return [t for t in templates if t.get("active")]

    def update_stage_template(self, stage_template_id: str, values: Dict) -> Dict | None:
        db = get_db()
        doc_ref = db.collection("stage_templates").document(stage_template_id)
        doc = doc_ref.get()
        if not doc.exists:
            return None
        updated = {**doc.to_dict(), **values}
        doc_ref.set(updated)
        return updated

    def deactivate_stage(self, stage_template_id: str) -> None:
        db = get_db()
        doc_ref = db.collection("stage_templates").document(stage_template_id)
        if doc_ref.get().exists:
            doc_ref.update({"active": False})

    # TaskTemplate
    def save_task_template(self, task_template: Dict) -> Dict:
        db = get_db()
        task_template_id = task_template.get("task_template_id")
        db.collection("task_templates").document(task_template_id).set(task_template)
        return task_template

    def list_task_templates(self, stage_template_id: str, include_inactive: bool = False) -> List[Dict]:
        db = get_db()
        docs = db.collection("task_templates").where("stage_template_id", "==", stage_template_id).stream()
        templates = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        if include_inactive:
            return templates
        return [t for t in templates if t.get("active")]

    def update_task_template(self, task_template_id: str, values: Dict) -> Dict | None:
        db = get_db()
        doc_ref = db.collection("task_templates").document(task_template_id)
        doc = doc_ref.get()
        if not doc.exists:
            return None
        updated = {**doc.to_dict(), **values}
        doc_ref.set(updated)
        return updated

    def deactivate_task(self, task_template_id: str) -> None:
        db = get_db()
        doc_ref = db.collection("task_templates").document(task_template_id)
        if doc_ref.get().exists:
            doc_ref.update({"active": False})
