"""Firestore data-layer implementation for WorkPlan entities.

Provides the concrete WorkPlanStore class and keeps Firebase access isolated from the domain layer.
"""

from data.firebase import get_db


class WorkPlanStore:
    """Concrete data-layer interface for WorkPlan operations."""

    def save_work_plan(self, work_plan: dict) -> dict:
        """Persists a WorkPlan dictionary to Firestore.

        Args:
            work_plan (dict): WorkPlan data.

        Returns:
            work_plan (dict): Saved WorkPlan data.
        """
        db = get_db()
        work_plan_id = work_plan.get("work_plan_id")
        if not work_plan_id:
            raise ValueError("O identificador do plano de estudos é obrigatório.")

        db.collection("work_plans").document(work_plan_id).set(work_plan)
        return work_plan

    def get_work_plan_for_student(self, enrollment: str) -> dict | None:
        """Retrieves the live WorkPlan for a student.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            work_plan (dict | None): Saved WorkPlan, or None.
        """
        db = get_db()
        docs = db.collection("work_plans").where("enrollment", "==", enrollment).limit(1).stream()
        for doc in docs:
            work_plan = doc.to_dict()
            return work_plan
        return None

    def update_work_plan_for_student(self, enrollment: str, values: dict) -> dict | None:
        """Updates the live WorkPlan for a student.

        Args:
            enrollment (str): Student enrollment.
            values (dict): Updated WorkPlan values.

        Returns:
            work_plan (dict | None): Updated WorkPlan, or None.
        """
        db = get_db()
        docs = db.collection("work_plans").where("enrollment", "==", enrollment).limit(1).stream()
        for doc in docs:
            work_plan = doc.to_dict()
            if work_plan is None:
                return None
            updated_work_plan = {**work_plan, **values}
            db.collection("work_plans").document(doc.id).set(updated_work_plan)
            return updated_work_plan
        return None

    def save_stage(self, stage: dict) -> dict:
        """Persists a Stage dictionary to Firestore.

        Args:
            stage (dict): Stage data.

        Returns:
            stage (dict): Saved Stage data.
        """
        db = get_db()
        stage_id = stage.get("stage_id")
        if not stage_id:
            raise ValueError("O identificador da etapa é obrigatório.")

        db.collection("work_plan_stages").document(stage_id).set(stage)
        return stage

    def list_stages_for_student(self, enrollment: str) -> list[dict]:
        """Lists Stage records linked to a student's WorkPlan.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            stages (list[dict]): Stages linked to the student's WorkPlan.
        """
        db = get_db()
        work_plan_docs = db.collection("work_plans").where("enrollment", "==", enrollment).stream()
        work_plan_ids = [
            doc.to_dict().get("work_plan_id")
            for doc in work_plan_docs
            if doc.to_dict() is not None
        ]
        stage_docs = db.collection("work_plan_stages").stream()
        stages = [
            doc.to_dict()
            for doc in stage_docs
            if doc.to_dict() is not None and doc.to_dict().get("work_plan_id") in work_plan_ids
        ]
        return stages

    def get_stage(self, stage_id: str) -> dict | None:
        """Gets a Stage record by id.

        Args:
            stage_id (str): Stage identifier.

        Returns:
            stage (dict | None): Stage record, or None when not found.
        """
        db = get_db()
        stage = db.collection("work_plan_stages").document(stage_id).get().to_dict()
        return stage

    def update_stage(self, stage_id: str, values: dict) -> dict | None:
        """Updates a Stage dictionary in Firestore.

        Args:
            stage_id (str): Stage identifier.
            values (dict): Updated Stage values.

        Returns:
            stage (dict | None): Updated Stage, or None.
        """
        db = get_db()
        document = db.collection("work_plan_stages").document(stage_id)
        stage = document.get().to_dict()
        if stage is None:
            return None
        updated_stage = {**stage, **values}
        document.set(updated_stage)
        return updated_stage

    def delete_stage(self, stage_id: str) -> bool:
        """Deletes a Stage dictionary and all linked tasks from Firestore.

        Args:
            stage_id (str): Stage identifier.

        Returns:
            was_deleted (bool): True when a Stage was deleted.
        """
        db = get_db()
        stage_document = db.collection("work_plan_stages").document(stage_id)
        stage = stage_document.get().to_dict()
        if stage is None:
            return False
        task_docs = db.collection("work_plan_tasks").stream()
        for task_doc in task_docs:
            task = task_doc.to_dict()
            if task is not None and task.get("stage_id") == stage_id:
                db.collection("work_plan_tasks").document(task_doc.id).delete()
        stage_document.delete()
        return True

    def save_task(self, task: dict) -> dict:
        """Persists a Task dictionary to Firestore.

        Args:
            task (dict): Task data.

        Returns:
            task (dict): Saved Task data.
        """
        db = get_db()
        task_id = task.get("task_id")
        if not task_id:
            raise ValueError("O identificador da tarefa é obrigatório.")

        db.collection("work_plan_tasks").document(task_id).set(task)
        return task

    def get_task(self, task_id: str) -> dict | None:
        """Gets a Task record by id.

        Args:
            task_id (str): Task identifier.

        Returns:
            task (dict | None): Task record, or None when not found.
        """
        db = get_db()
        task = db.collection("work_plan_tasks").document(task_id).get().to_dict()
        return task

    def list_tasks_for_stage(self, stage_id: str) -> list[dict]:
        """Lists Task records linked to a Stage.

        Args:
            stage_id (str): Stage identifier.

        Returns:
            tasks (list[dict]): Task records belonging to the stage.
        """
        db = get_db()
        task_docs = db.collection("work_plan_tasks").stream()
        tasks = [
            doc.to_dict() for doc in task_docs if doc.to_dict() is not None and doc.to_dict().get("stage_id") == stage_id
        ]
        return tasks

    def update_task(self, task_id: str, values: dict) -> dict | None:
        """Updates a Task dictionary in Firestore.

        Args:
            task_id (str): Task identifier.
            values (dict): Updated Task values.

        Returns:
            task (dict | None): Updated Task, or None.
        """
        db = get_db()
        document = db.collection("work_plan_tasks").document(task_id)
        task = document.get().to_dict()
        if task is None:
            return None
        updated_task = {**task, **values}
        document.set(updated_task)
        return updated_task

    def delete_task(self, task_id: str) -> bool:
        """Deletes a Task dictionary from Firestore.

        Args:
            task_id (str): Task identifier.

        Returns:
            was_deleted (bool): True when a Task was deleted.
        """
        db = get_db()
        document = db.collection("work_plan_tasks").document(task_id)
        task = document.get().to_dict()
        if task is None:
            return False
        document.delete()
        return True

    def list_tasks_for_student(self, enrollment: str) -> list[dict]:
        """Retrieves all tasks linked to a student's WorkPlan records.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            tasks (list[dict]): Task documents linked to the student.
        """
        db = get_db()
        work_plan_docs = db.collection("work_plans").where("enrollment", "==", enrollment).stream()
        work_plan_ids = [doc.to_dict().get("work_plan_id") for doc in work_plan_docs if doc.to_dict() is not None]
        stage_docs = db.collection("work_plan_stages").stream()
        stage_ids = [
            doc.to_dict().get("stage_id")
            for doc in stage_docs
            if doc.to_dict() is not None and doc.to_dict().get("work_plan_id") in work_plan_ids
        ]
        task_docs = db.collection("work_plan_tasks").stream()
        tasks = [
            doc.to_dict()
            for doc in task_docs
            if doc.to_dict() is not None and doc.to_dict().get("stage_id") in stage_ids
        ]
        return tasks
