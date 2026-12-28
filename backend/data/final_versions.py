class FinalVersionStore:
    """Store for FinalVersion records.

    Uses Firestore when available and falls back to an in-memory dictionary when
    Firestore is not configured.
    """

    def __init__(self, use_firestore: bool = False):
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._records = None
        else:
            self._db = None
            self._records = {}

    def save(self, final_version: dict) -> dict:
        """Persists one FinalVersion record."""
        version_id = final_version["final_version_id"]
        if self._records is not None:
            self._records[version_id] = final_version
            return final_version

        self._db.collection("final_versions").document(version_id).set(final_version)
        return final_version

    def get_by_enrollment(self, enrollment: str) -> dict | None:
        """Returns the most recent FinalVersion for the given enrollment."""
        if self._records is not None:
            matches = [item for item in self._records.values() if item.get("enrollment") == enrollment]
            return matches[-1] if matches else None

        docs = self._db.collection("final_versions").where("enrollment", "==", enrollment).stream()
        matches = [doc.to_dict() for doc in docs]
        return matches[-1] if matches else None
