class DefenseRecordStore:
    """Store for DefenseRecord records.

    Uses Firestore by default and falls back to an in-memory dictionary only
    when tests explicitly request it.
    """

    def __init__(self, use_firestore: bool = True):
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._records = None
        else:
            self._db = None
            self._records = {}

    def save(self, defense_record: dict) -> dict:
        """Persists one DefenseRecord record."""
        record_id = defense_record["defense_record_id"]
        if self._records is not None:
            self._records[record_id] = defense_record
            return defense_record

        self._db.collection("defense_records").document(record_id).set(defense_record)
        return defense_record

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all DefenseRecords belonging to the given enrollment."""
        if self._records is not None:
            return [item for item in self._records.values() if item.get("enrollment") == enrollment]

        docs = self._db.collection("defense_records").where("enrollment", "==", enrollment).stream()
        return [doc.to_dict() or {} for doc in docs]
