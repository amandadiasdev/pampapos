class MilestoneStore:
    """Store for Milestone records.

    Uses Firestore when available and falls back to an in-memory list when
    Firestore is not configured.
    """

    def __init__(self, use_firestore: bool = False):
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._records = None
        else:
            self._db = None
            self._records = []

    def save(self, milestone: dict) -> None:
        """Persists one milestone record.
        Args:
            milestone (dict): Dictionary with keys enrollment, kind, and status.
        """
        if self._records is not None:
            student_enrollment = milestone.get("enrollment")
            kind = milestone.get("kind")
            self._records = [
                record
                for record in self._records
                if not (record.get("enrollment") == student_enrollment and record.get("kind") == kind)
            ]
            self._records.append(milestone)
            return

        student_enrollment = milestone.get("enrollment")
        kind = milestone.get("kind")
        document_id = f"{student_enrollment}:{kind}"
        self._db.collection("milestones").document(document_id).set(milestone)

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all milestones belonging to the given enrollment.
        Args:
            enrollment (str): The student enrollment identifier.
        Returns:
            milestones (list[dict]): Registered milestone records.
        """
        if self._records is not None:
            return [m for m in self._records if m.get("enrollment") == enrollment]

        docs = self._db.collection("milestones").where("enrollment", "==", enrollment).stream()
        milestones = []
        for doc in docs:
            milestones.append(doc.to_dict() or {})
        return milestones
