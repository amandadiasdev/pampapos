"""Data layer for ExaminationSchedule records.

Uses Firestore by default; tests can explicitly request an in-memory dict.
"""


class ExaminationScheduleStore:
    """Store for ExaminationSchedule records.

    Uses Firestore by default and falls back to an in-memory dictionary only
    when tests explicitly request it.
    """

    def __init__(self, use_firestore: bool = True) -> None:
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._records = None
        else:
            self._db = None
            self._records: dict[str, dict] | None = {}

    def save(self, record: dict) -> dict:
        """Persists one ExaminationSchedule record.

        Args:
            record (dict): Schedule dict with examination_schedule_id key.

        Returns:
            record (dict): The saved record.
        """
        schedule_id = record["examination_schedule_id"]
        if self._records is not None:
            self._records[schedule_id] = record
            return record
        self._db.collection("examination_schedules").document(schedule_id).set(record)
        return record

    def get(self, examination_schedule_id: str) -> dict | None:
        """Returns the ExaminationSchedule with the given ID, or None.

        Args:
            examination_schedule_id (str): Schedule identifier.

        Returns:
            schedule (dict | None): Found record or None.
        """
        if self._records is not None:
            return self._records.get(examination_schedule_id)
        doc = self._db.collection("examination_schedules").document(examination_schedule_id).get()
        return doc.to_dict() if doc.exists else None

    def update(self, examination_schedule_id: str, values: dict) -> dict | None:
        """Updates fields of an existing ExaminationSchedule.

        Args:
            examination_schedule_id (str): Schedule identifier.
            values (dict): Fields to update.

        Returns:
            updated (dict | None): Updated record, or None if not found.
        """
        if self._records is not None:
            record = self._records.get(examination_schedule_id)
            if record is None:
                return None
            record.update(values)
            return record
        ref = self._db.collection("examination_schedules").document(examination_schedule_id)
        ref.update(values)
        return ref.get().to_dict()

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all ExaminationSchedules for the given enrollment.

        Args:
            enrollment (str): Student enrollment identifier.

        Returns:
            schedules (list[dict]): All schedules for the enrollment.
        """
        if self._records is not None:
            return [r for r in self._records.values() if r.get("enrollment") == enrollment]
        docs = self._db.collection("examination_schedules").where("enrollment", "==", enrollment).stream()
        return [doc.to_dict() for doc in docs]

    def list_by_kind(self, kind: str) -> list[dict]:
        """Returns all ExaminationSchedules of the given kind.

        Args:
            kind (str): "qualification" or "defense".

        Returns:
            schedules (list[dict]): All schedules of that kind.
        """
        if self._records is not None:
            return [r for r in self._records.values() if r.get("kind") == kind]
        docs = self._db.collection("examination_schedules").where("kind", "==", kind).stream()
        return [doc.to_dict() for doc in docs]
