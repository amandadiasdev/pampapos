"""Firestore data-layer implementation for NormativeInstruction records.

Provides a thin store that isolates Firebase access from domain and API code.
"""

from data.firebase import get_db


class NormativeInstructionStore:
    """Concrete data-layer interface for NormativeInstruction operations."""

    def list(self, include_inactive: bool = False) -> list[dict]:
        """Lists NormativeInstruction records.

        Args:
            include_inactive (bool): Whether inactive records should be returned.

        Returns:
            records (list[dict]): Saved NormativeInstruction records.
        """
        db = get_db()
        docs = db.collection("normative_instructions").stream()
        records = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        if include_inactive:
            return records
        active_records = [record for record in records if record.get("active")]
        return active_records

    def save(self, record: dict) -> dict:
        """Persists a NormativeInstruction record.

        Args:
            record (dict): NormativeInstruction record.

        Returns:
            record (dict): Saved record.
        """
        db = get_db()
        normative_instruction_id = record.get("normative_instruction_id")
        if not normative_instruction_id:
            raise ValueError("O identificador da instrução normativa é obrigatório.")

        db.collection("normative_instructions").document(normative_instruction_id).set(record)
        return record

    def update(self, normative_instruction_id: str, values: dict) -> dict | None:
        """Updates a NormativeInstruction record.

        Args:
            normative_instruction_id (str): NormativeInstruction identifier.
            values (dict): Updated values.

        Returns:
            record (dict | None): Updated record, or None.
        """
        db = get_db()
        document = db.collection("normative_instructions").document(normative_instruction_id)
        record = document.get().to_dict()
        if record is None:
            return None
        updated_record = {**record, **values}
        document.set(updated_record)
        return updated_record

    def get(self, normative_instruction_id: str) -> dict | None:
        """Retrieves a single NormativeInstruction record.

        Args:
            normative_instruction_id (str): NormativeInstruction identifier.

        Returns:
            record (dict | None): The retrieved record or None.
        """
        db = get_db()
        doc = db.collection("normative_instructions").document(normative_instruction_id).get()
        return doc.to_dict() if doc.exists else None

