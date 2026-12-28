"""Firestore data-layer implementation for DeadlineExtension entities."""

from data.firebase import get_db


class DeadlineExtensionStore:
    """Concrete data-layer interface for deadline extension operations."""

    def save(self, deadline_extension: dict) -> dict:
        """Persists a new deadline extension request to the database.

        Args:
            deadline_extension (dict): DeadlineExtension data dictionary.

        Returns:
            deadline_extension (dict): The saved data dictionary.
        """
        db = get_db()
        ext_id = deadline_extension["deadline_extension_id"]
        db.collection("deadline_extensions").document(ext_id).set(deadline_extension)
        return deadline_extension

    def get(self, deadline_extension_id: str) -> dict | None:
        """Retrieves a deadline extension by its identifier.

        Args:
            deadline_extension_id (str): The unique identifier.

        Returns:
            deadline_extension (dict | None): The data dictionary, or None if not found.
        """
        db = get_db()
        doc = db.collection("deadline_extensions").document(deadline_extension_id).get()
        if doc.exists:
            return doc.to_dict()
        return None

    def update(self, deadline_extension_id: str, values: dict) -> dict:
        """Applies partial updates to a deadline extension document.

        Args:
            deadline_extension_id (str): The unique identifier.
            values (dict): Fields to update.

        Returns:
            deadline_extension (dict): The updated data dictionary.
        """
        db = get_db()
        doc_ref = db.collection("deadline_extensions").document(deadline_extension_id)
        doc_ref.update(values)
        return doc_ref.get().to_dict()

    def list_pending(self) -> list[dict]:
        """Returns all extensions awaiting coordination decision.

        Returns:
            extensions (list[dict]): Extensions with pending_coordination_decision status.
        """
        db = get_db()
        docs = db.collection("deadline_extensions").where(
            "status", "==", "pending_coordination_decision"
        ).stream()
        return [doc.to_dict() for doc in docs]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all deadline extensions for a given student.

        Args:
            enrollment (str): The student enrollment identifier.

        Returns:
            extensions (list[dict]): All extensions for that enrollment.
        """
        db = get_db()
        docs = db.collection("deadline_extensions").where(
            "enrollment", "==", enrollment
        ).stream()
        return [doc.to_dict() for doc in docs]
