"""Firestore data layer for coordination's validation of creditable activities.

A Production is a CreditableActivity (see CONTEXT.md), so the activities the
coordination validates are the registered productions. This store reads the
``productions`` collection and exposes it through the validation store interface
(list_pending, get_activity, update_activity_status), mapping each production
document to the flat activity dict the engine's fact assembly expects.

Mapping decisions for this sprint (productions are the only activity subtype):
``type`` is "publication"; ``count_in_category`` defaults to 1 (per-category
limit tracking is out of scope, PRD #2); ``activity_id`` is the document id.
"""

from data.firebase import get_db

_PRODUCTIONS_COLLECTION = "productions"


def _to_activity(document_id: str, data: dict) -> dict:
    """Maps one production document to the flat activity dict the engine expects.

    Args:
        document_id (str): Firestore document id, used as the activity id.
        data (dict): Raw production document fields.

    Returns:
        activity (dict): Activity shape with id, type, year, proof_path, assessments, status.
    """
    activity = {
        "activity_id": document_id,
        "type": data.get("type", "publication"),
        "title": data.get("title", ""),
        "year": data.get("year"),
        "proof_path": data.get("proof_path", ""),
        "observation": data.get("observation", ""),
        "assessments": data.get("assessments", {}),
        "count_in_category": 1,
        "status": data.get("status", "pending"),
    }
    return activity


class ActivityStore:
    """Validation store backed by the productions collection in Firestore."""

    def list_pending(self) -> list[dict]:
        """Lists registered productions whose status is pending, as activities.

        Returns:
            pending_activities (list[dict]): Activities awaiting validation.
        """
        db = get_db()
        documents = db.collection(_PRODUCTIONS_COLLECTION).where("status", "==", "pending").stream()
        pending_activities = [
            _to_activity(document_id=document.id, data=document.to_dict() or {}) for document in documents
        ]
        return pending_activities

    def get_activity(self, activity_id: str) -> dict:
        """Fetches one production by id, mapped to the activity shape.

        Args:
            activity_id (str): Production document id.

        Returns:
            activity (dict): The activity data.

        Raises:
            ValueError: When no production document has the given id.
        """
        db = get_db()
        document = db.collection(_PRODUCTIONS_COLLECTION).document(activity_id).get()
        if not document.exists:
            raise ValueError(f"Atividade '{activity_id}' não encontrada.")
        activity = _to_activity(document_id=activity_id, data=document.to_dict() or {})
        return activity

    def update_activity_status(self, activity_id: str, status: str, score: float, justification: str = "") -> None:
        """Records the validation outcome on the production document.

        Args:
            activity_id (str): Production document id.
            status (str): "accepted" or "rejected".
            score (float): Credits the activity yields (0.0 when rejected).
            justification (str): Coordination's reason for a rejection, shown to the Student.

        Returns:
            None: The document is updated in place.
        """
        db = get_db()
        db.collection(_PRODUCTIONS_COLLECTION).document(activity_id).update(
            {"status": status, "score": score, "justification": justification}
        )
