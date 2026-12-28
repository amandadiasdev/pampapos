"""Firestore data-layer implementation for Leave entities."""

from data.firebase import get_db


class LeaveStore:
    """Concrete data-layer interface for leave operations."""

    def save(self, leave: dict) -> dict:
        """Persists a new leave request to the database.

        Args:
            leave (dict): Leave data dictionary.

        Returns:
            leave (dict): Saved data dictionary.
        """
        db = get_db()
        leave_id = leave["leave_id"]
        db.collection("leaves").document(leave_id).set(leave)
        return leave

    def get(self, leave_id: str) -> dict | None:
        """Retrieves a leave by its identifier.

        Args:
            leave_id (str): Unique identifier.

        Returns:
            leave (dict | None): Data dictionary, or None if not found.
        """
        db = get_db()
        doc = db.collection("leaves").document(leave_id).get()
        if doc.exists:
            return doc.to_dict()
        return None

    def update(self, leave_id: str, values: dict) -> dict:
        """Applies partial updates to a leave document.

        Args:
            leave_id (str): Unique identifier.
            values (dict): Fields to update.

        Returns:
            leave (dict): Updated data dictionary.
        """
        db = get_db()
        doc_ref = db.collection("leaves").document(leave_id)
        doc_ref.update(values)
        return doc_ref.get().to_dict()

    def list_pending(self) -> list[dict]:
        """Returns all leaves awaiting coordination decision.

        Returns:
            leaves (list[dict]): Pending leave requests.
        """
        db = get_db()
        docs = db.collection("leaves").where("status", "==", "pending_coordination_decision").stream()
        return [doc.to_dict() for doc in docs]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all leaves for a given student.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            leaves (list[dict]): Leave requests for the student.
        """
        db = get_db()
        docs = db.collection("leaves").where("enrollment", "==", enrollment).stream()
        return [doc.to_dict() for doc in docs]
