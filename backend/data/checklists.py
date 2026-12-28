"""Data-layer access for integralization checklist state."""

CHECKLIST_FIELDS = [
    "total_credits",
    "min_credits_from_courses",
    "credits_per_group",
    "proficiency_approved",
    "qualified",
    "teaching_internship_done",
    "progress_seminar_presented",
    "has_validated_activity",
    "defense_approved",
    "final_version_delivered",
    "max_deadline",
    "extension_granted",
]


def _sum_credits(credits: list[dict], source: str | None = None) -> float:
    """Sums credit amounts, optionally filtering by source.

    Args:
        credits (list[dict]): Persisted credit records.
        source (str | None): Optional source filter.

    Returns:
        total (float): Sum of matching credit amounts.
    """
    total = sum(credit.get("amount", 0.0) for credit in credits if source is None or credit.get("source") == source)
    return total


def _credits_by_group(credits: list[dict]) -> dict[str, float]:
    """Aggregates course credits by curricular group.

    Args:
        credits (list[dict]): Persisted credit records.

    Returns:
        grouped_credits (dict[str, float]): Course credit totals by group.
    """
    grouped_credits: dict[str, float] = {}
    for credit in credits:
        group = credit.get("group")
        if credit.get("source") == "course" and group:
            grouped_credits[group] = grouped_credits.get(group, 0.0) + credit.get("amount", 0.0)
    return grouped_credits


def _has_milestone(milestones: list[dict], kind: str, statuses: set[str]) -> bool:
    """Checks whether a milestone exists with one of the accepted statuses.

    Args:
        milestones (list[dict]): Persisted milestone records.
        kind (str): Milestone kind to search.
        statuses (set[str]): Accepted milestone statuses.

    Returns:
        has_milestone (bool): True when a matching milestone exists.
    """
    has_milestone = any(
        milestone.get("kind") == kind and milestone.get("status") in statuses for milestone in milestones
    )
    return has_milestone


def _derive_checklist_data(
    student_data: dict,
    credits: list[dict],
    milestones: list[dict],
    productions: list[dict],
    defense_records: list[dict] = None,
    final_versions: list[dict] = None,
) -> dict:
    """Derives checklist fields from the sprint-01 and sprint-02 collections.

    Args:
        student_data (dict): Student document fields.
        credits (list[dict]): Student credit records.
        milestones (list[dict]): Student milestone records.
        productions (list[dict]): Student production records.
        defense_records (list[dict]): Student defense records.
        final_versions (list[dict]): Student final version records.

    Returns:
        checklist_data (dict): Data shape consumed by domain.integralization.
    """
    defense_records = defense_records or []
    final_versions = final_versions or []

    checklist_data = {
        "enrollment": student_data.get("enrollment", ""),
        "total_credits": _sum_credits(credits=credits),
        "min_credits_from_courses": _sum_credits(credits=credits, source="course"),
        "credits_per_group": _credits_by_group(credits=credits),
        "proficiency_approved": _has_milestone(milestones, "proficiency", {"approved"}),
        "qualified": _has_milestone(milestones, "qualification", {"approved"}),
        "teaching_internship_done": _has_milestone(milestones, "teaching_internship", {"approved", "waived"}),
        "progress_seminar_presented": _has_milestone(milestones, "progress_seminar", {"approved"}),
        "has_validated_activity": any(production.get("status") == "accepted" for production in productions),
        "defense_approved": any(r.get("result") == "approved" for r in defense_records) or bool(student_data.get("defense_approved")),
        "final_version_delivered": any(v.get("status") == "delivered" for v in final_versions) or bool(student_data.get("final_version_delivered")),
        "extension_granted": bool(student_data.get("extension_granted")),
    }
    if "max_deadline" in student_data:
        checklist_data["max_deadline"] = student_data.get("max_deadline")
    return checklist_data


class ChecklistStore:
    """Thin data layer for integralization state.

    Reads checklist-related fields from a normalized collection when available,
    and merges legacy fields from students for backward compatibility.
    """

    def __init__(self, use_firestore: bool = False) -> None:
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._memory_store: dict[str, dict] = {}
        else:
            self._db = None
            self._memory_store = {}

    def get_student_data(self, enrollment: str) -> dict:
        """Retrieves consolidated data needed to build a student's checklist.

        Args:
            enrollment (str): The student's enrollment identifier.

        Returns:
            student_data (dict): Consolidated fields for checklist calculation or
                {} when no record exists.
        """
        if self._db is None:
            return dict(self._memory_store.get(enrollment, {}))

        students_doc = self._db.collection("students").document(enrollment).get()
        if not students_doc.exists:
            return {}

        data = students_doc.to_dict() or {}
        checklist_fields = {key: data.get(key) for key in CHECKLIST_FIELDS if key in data}
        derived_fields = self._derive_from_related_collections(enrollment=enrollment, student_data=data)

        checklist_doc = self._db.collection("integralization_checklists").document(enrollment).get()
        if checklist_doc.exists:
            checklist_data = checklist_doc.to_dict() or {}
            data.update(checklist_data)
        elif checklist_fields or derived_fields:
            # ponytail: lazy backfill from legacy fields keeps reads compatible.
            checklist_data = {**checklist_fields, **derived_fields}
            self.save(enrollment=enrollment, checklist_data=checklist_data)
            data.update(checklist_data)

        # Normaliza tipo de data vinda do Firestore para o contrato interno.
        max_deadline = data.get("max_deadline")
        if max_deadline and hasattr(max_deadline, "date"):
            data["max_deadline"] = max_deadline.date()

        return data

    def _derive_from_related_collections(self, enrollment: str, student_data: dict) -> dict:
        """Builds checklist fields from credits, milestones, and productions.

        Args:
            enrollment (str): The student's enrollment identifier.
            student_data (dict): Student document fields.

        Returns:
            checklist_data (dict): Derived checklist fields.
        """
        credits = [
            document.to_dict() or {}
            for document in self._db.collection("credits").where("enrollment", "==", enrollment).stream()
        ]
        milestones = [
            document.to_dict() or {}
            for document in self._db.collection("milestones").where("enrollment", "==", enrollment).stream()
        ]
        productions = [
            document.to_dict() or {}
            for document in self._db.collection("productions").where("student_id", "==", enrollment).stream()
        ]
        defense_records = [
            document.to_dict() or {}
            for document in self._db.collection("defense_records").where("enrollment", "==", enrollment).stream()
        ]
        final_versions = [
            document.to_dict() or {}
            for document in self._db.collection("final_versions").where("enrollment", "==", enrollment).stream()
        ]
        checklist_data = _derive_checklist_data(
            student_data=student_data,
            credits=credits,
            milestones=milestones,
            productions=productions,
            defense_records=defense_records,
            final_versions=final_versions,
        )
        return checklist_data

    def save(self, enrollment: str, checklist_data: dict) -> None:
        """Writes an integralization state snapshot for one student.

        Args:
            enrollment (str): Student enrollment.
            checklist_data (dict): Snapshot-like checklist fields.
        """
        if self._db is None:
            self._memory_store[enrollment] = dict(checklist_data)
            return

        payload = dict(checklist_data)
        payload["enrollment"] = enrollment
        self._db.collection("integralization_checklists").document(enrollment).set(payload)
