"""Firestore data-layer implementation for ProgressUpdate entities.

Provides the ProgressUpdateStore class and keeps persistence details outside the domain layer.
"""

from data.firebase import get_db


class ProgressUpdateStore:
    """Concrete data-layer interface for ProgressUpdate operations."""

    def save(self, progress_update: dict) -> dict:
        """Persists a ProgressUpdate dictionary.

        Args:
            progress_update (dict): ProgressUpdate data.

        Returns:
            progress_update (dict): Saved ProgressUpdate data.
        """
        db = get_db()
        progress_update_id = progress_update["progress_update_id"]
        db.collection("progress_updates").document(progress_update_id).set(progress_update)
        return progress_update

    def get(self, progress_update_id: str) -> dict | None:
        """Retrieves a ProgressUpdate by identifier.

        Args:
            progress_update_id (str): ProgressUpdate identifier.

        Returns:
            progress_update (dict | None): Saved ProgressUpdate or None.
        """
        db = get_db()
        document = db.collection("progress_updates").document(progress_update_id).get()
        progress_update = document.to_dict()
        return progress_update

    def list_by_task(self, task_id: str) -> list[dict]:
        """Lists ProgressUpdates for a Task.

        Args:
            task_id (str): Task identifier.

        Returns:
            progress_updates (list[dict]): ProgressUpdates linked to the Task.
        """
        db = get_db()
        docs = db.collection("progress_updates").where("task_id", "==", task_id).stream()
        progress_updates = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        return progress_updates

    def list_by_student(self, student_id: str) -> list[dict]:
        """Lists ProgressUpdates submitted by a Student.

        Args:
            student_id (str): Student enrollment.

        Returns:
            progress_updates (list[dict]): ProgressUpdates submitted by the Student.
        """
        db = get_db()
        docs = db.collection("progress_updates").where("student_id", "==", student_id).stream()
        progress_updates = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        return progress_updates

    def update_review(self, progress_update_id: str, review_status: str, advisor_note: str, reviewed_at: str) -> dict | None:
        """Updates Advisor review fields.

        Args:
            progress_update_id (str): ProgressUpdate identifier.
            review_status (str): Review status.
            advisor_note (str): Advisor note.
            reviewed_at (str): Review timestamp.

        Returns:
            progress_update (dict | None): Updated ProgressUpdate or None.
        """
        db = get_db()
        document = db.collection("progress_updates").document(progress_update_id)
        progress_update = document.get().to_dict()
        if progress_update is None:
            return None
        updated_progress_update = {
            **progress_update,
            "review_status": review_status,
            "advisor_note": advisor_note,
            "reviewed_at": reviewed_at,
        }
        document.set(updated_progress_update)
        return updated_progress_update

    def update_text(self, progress_update_id: str, text: str) -> dict | None:
        """Updates Student text and resets review state.

        Args:
            progress_update_id (str): ProgressUpdate identifier.
            text (str): Updated progress text.

        Returns:
            progress_update (dict | None): Updated ProgressUpdate or None.
        """
        db = get_db()
        document = db.collection("progress_updates").document(progress_update_id)
        progress_update = document.get().to_dict()
        if progress_update is None:
            return None
        updated_progress_update = {
            **progress_update,
            "text": text,
            "review_status": "pending_review",
            "advisor_note": "",
            "reviewed_at": None,
        }
        document.set(updated_progress_update)
        return updated_progress_update

    def delete(self, progress_update_id: str) -> bool:
        """Deletes a ProgressUpdate.

        Args:
            progress_update_id (str): ProgressUpdate identifier.

        Returns:
            was_deleted (bool): True when a ProgressUpdate was deleted.
        """
        db = get_db()
        document = db.collection("progress_updates").document(progress_update_id)
        progress_update = document.get().to_dict()
        if progress_update is None:
            return False
        document.delete()
        return True
