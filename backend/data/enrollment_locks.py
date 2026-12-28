"""Firestore data-layer implementation for EnrollmentLock entities."""

from data.firebase import get_db


class EnrollmentLockStore:
    """Concrete data-layer interface for enrollment lock operations."""

    def save(self, enrollment_lock: dict) -> dict:
        """Persists a new enrollment lock request to the database.

        Args:
            enrollment_lock (dict): EnrollmentLock data dictionary.

        Returns:
            enrollment_lock (dict): Saved data dictionary.
        """
        db = get_db()
        enrollment_lock_id = enrollment_lock["enrollment_lock_id"]
        db.collection("enrollment_locks").document(enrollment_lock_id).set(enrollment_lock)
        return enrollment_lock

    def get(self, enrollment_lock_id: str) -> dict | None:
        """Retrieves an enrollment lock by its identifier.

        Args:
            enrollment_lock_id (str): Unique identifier.

        Returns:
            enrollment_lock (dict | None): Data dictionary, or None if not found.
        """
        db = get_db()
        doc = db.collection("enrollment_locks").document(enrollment_lock_id).get()
        if doc.exists:
            return doc.to_dict()
        return None

    def update(self, enrollment_lock_id: str, values: dict) -> dict:
        """Applies partial updates to an enrollment lock document.

        Args:
            enrollment_lock_id (str): Unique identifier.
            values (dict): Fields to update.

        Returns:
            enrollment_lock (dict): Updated data dictionary.
        """
        db = get_db()
        doc_ref = db.collection("enrollment_locks").document(enrollment_lock_id)
        doc_ref.update(values)
        return doc_ref.get().to_dict()

    def list_pending(self) -> list[dict]:
        """Returns all enrollment locks awaiting coordination decision.

        Returns:
            enrollment_locks (list[dict]): Pending enrollment lock requests.
        """
        db = get_db()
        docs = db.collection("enrollment_locks").where("status", "==", "pending_coordination_decision").stream()
        return [doc.to_dict() for doc in docs]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all enrollment locks for a given student.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            enrollment_locks (list[dict]): Enrollment lock requests for the student.
        """
        db = get_db()
        docs = db.collection("enrollment_locks").where("enrollment", "==", enrollment).stream()
        return [doc.to_dict() for doc in docs]
