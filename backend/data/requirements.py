"""Firestore data-layer implementation for Requirement records.

Provides a thin store that isolates Firebase access from domain and API code.
"""

from data.firebase import get_db


class RequirementStore:
    """Concrete data-layer interface for Requirement operations."""

    def list(self, include_inactive: bool = False) -> list[dict]:
        """Lists Requirement records.

        Args:
            include_inactive (bool): Whether inactive records should be returned.

        Returns:
            records (list[dict]): Saved Requirement records.
        """
        db = get_db()
        docs = db.collection("requirements").stream()
        records = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        if include_inactive:
            return records
        active_records = [record for record in records if record.get("active")]
        return active_records

    def save(self, record: dict) -> dict:
        """Persists a Requirement record.

        Args:
            record (dict): Requirement record.

        Returns:
            record (dict): Saved record.
        """
        db = get_db()
        requirement_id = record.get("requirement_id")
        if not requirement_id:
            raise ValueError("O identificador da exigência é obrigatório.")

        db.collection("requirements").document(requirement_id).set(record)
        return record

    def update(self, requirement_id: str, values: dict) -> dict | None:
        """Updates a Requirement record.

        Args:
            requirement_id (str): Requirement identifier.
            values (dict): Updated values.

        Returns:
            record (dict | None): Updated record, or None.
        """
        db = get_db()
        document = db.collection("requirements").document(requirement_id)
        record = document.get().to_dict()
        if record is None:
            return None
        updated_record = {**record, **values}
        document.set(updated_record)
        return updated_record

    def get(self, requirement_id: str) -> dict | None:
        """Retrieves a single Requirement record.

        Args:
            requirement_id (str): Requirement identifier.

        Returns:
            record (dict | None): The retrieved record or None.
        """
        db = get_db()
        doc = db.collection("requirements").document(requirement_id).get()
        return doc.to_dict() if doc.exists else None

