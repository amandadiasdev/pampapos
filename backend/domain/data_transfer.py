"""Selective program data export and import operations.

Join points are the public methods of ``DataTransferCommands``. Authorization
and audit advices are woven by ``AspectWovenBase``; only Coordination may
transfer program data.
"""

from datetime import datetime, timezone

from aspects.authorization import requires_role
from aspects.weaving import AspectWovenBase

TOPIC_COLLECTIONS = {
    "registrations": ("students", "advisors"),
    "work_plans": ("work_plans", "work_plan_stages", "work_plan_tasks", "progress_updates"),
    "credits_and_milestones": ("credits", "milestones"),
    "activities_and_productions": ("productions", "venues", "relevance_metrics"),
    "examinations": ("examination_schedules", "examining_boards", "defense_records", "final_versions"),
    "requests_and_deadlines": ("deadline_extensions", "enrollment_locks", "leaves"),
    "rules_and_templates": (
        "program_config",
        "normative_instructions",
        "requirements",
        "stage_templates",
        "task_templates",
    ),
}


def filter_topic_records(
    topic: str,
    records: dict[str, list[dict[str, object]]],
    enrollments: list[str] | None,
) -> dict[str, list[dict[str, object]]]:
    """Filters one functional topic while retaining its relationships.

    Args:
        topic (str): Functional topic being exported.
        records (dict[str, list[dict[str, object]]]): Records grouped by collection.
        enrollments (list[str] | None): Selected Students, or None for all.

    Returns:
        filtered_records (dict[str, list[dict[str, object]]]): Topic records safe for the requested scope.
    """
    if enrollments is None or topic == "rules_and_templates":
        return records

    selected_enrollments = set(enrollments)
    if topic == "registrations":
        students = [record for record in records["students"] if record["document_id"] in selected_enrollments]
        advisor_ids = {
            advisor_id
            for record in students
            for advisor_id in [
                record["data"].get("advisor_id"),
                *record["data"].get("co_advisor_ids", []),
            ]
            if advisor_id
        }
        return {
            "students": students,
            "advisors": [record for record in records["advisors"] if record["document_id"] in advisor_ids],
        }

    if topic == "work_plans":
        work_plans = [
            record for record in records["work_plans"] if record["data"].get("enrollment") in selected_enrollments
        ]
        work_plan_ids = {record["document_id"] for record in work_plans}
        stages = [
            record for record in records["work_plan_stages"] if record["data"].get("work_plan_id") in work_plan_ids
        ]
        stage_ids = {record["document_id"] for record in stages}
        tasks = [record for record in records["work_plan_tasks"] if record["data"].get("stage_id") in stage_ids]
        task_ids = {record["document_id"] for record in tasks}
        updates = [
            record
            for record in records["progress_updates"]
            if record["data"].get("task_id") in task_ids or record["data"].get("student_id") in selected_enrollments
        ]
        return {
            "work_plans": work_plans,
            "work_plan_stages": stages,
            "work_plan_tasks": tasks,
            "progress_updates": updates,
        }

    student_collections = {
        collection_name: [
            record
            for record in collection_records
            if record["data"].get("enrollment") in selected_enrollments
            or record["data"].get("student_id") in selected_enrollments
        ]
        for collection_name, collection_records in records.items()
    }
    if topic == "activities_and_productions":
        venue_ids = {
            record["data"].get("venue_id")
            for record in student_collections["productions"]
            if record["data"].get("venue_id")
        }
        student_collections["venues"] = [record for record in records["venues"] if record["document_id"] in venue_ids]
        student_collections["relevance_metrics"] = records["relevance_metrics"]
    return student_collections


class DataTransferCommands(AspectWovenBase):
    """Builds portable packages from explicitly allowed program data topics."""

    def __init__(self, store: object):
        """Initializes commands with the data-layer boundary.

        Args:
            store (object): Store exposing collection-level transfer operations.
        """
        self.store = store

    @requires_role("coordination")
    def export_json(self, topics: list[str], enrollments: list[str] | None) -> dict[str, object]:
        """Builds a versioned JSON package for selected topics.

        Args:
            topics (list[str]): Allowed functional topics to export.
            enrollments (list[str] | None): Selected Students, or None for all.

        Returns:
            package (dict[str, object]): Versioned package grouped by topic.

        Raises:
            ValueError: If a requested topic is unknown.
        """
        unknown_topics = set(topics) - TOPIC_COLLECTIONS.keys()
        if unknown_topics:
            raise ValueError(f"Unknown data-transfer topics: {sorted(unknown_topics)}.")

        exported_topics = {
            topic: filter_topic_records(
                topic=topic,
                records={
                    collection_name: self.store.list_records(collection_name)
                    for collection_name in TOPIC_COLLECTIONS[topic]
                },
                enrollments=enrollments,
            )
            for topic in topics
        }
        return {
            "schema_version": 1,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "filters": {"enrollments": enrollments},
            "topics": exported_topics,
        }

    @requires_role("coordination")
    def preview_import(self, topics: list[str], package: dict[str, object]) -> dict[str, object]:
        """Classifies changes from a versioned package without writing them.

        Args:
            topics (list[str]): Topics selected by Coordination for import.
            package (dict[str, object]): Parsed JSON transfer package.

        Returns:
            preview (dict[str, object]): Counts by topic and whether import can proceed.

        Raises:
            ValueError: If the package version or selected topics are unsupported.
        """
        if package.get("schema_version") != 1:
            raise ValueError(f"Unsupported data-transfer schema version: {package.get('schema_version')!r}.")
        package_topics = package.get("topics")
        if not isinstance(package_topics, dict):
            raise ValueError("Data-transfer package must contain a topics object.")
        unknown_topics = set(topics) - TOPIC_COLLECTIONS.keys()
        missing_topics = set(topics) - package_topics.keys()
        if unknown_topics or missing_topics:
            raise ValueError(
                f"Invalid import topics; unknown={sorted(unknown_topics)}, missing={sorted(missing_topics)}."
            )

        preview_topics: dict[str, dict[str, int]] = {}
        total_changes = 0
        for topic in topics:
            counts = {"created": 0, "updated": 0, "unchanged": 0, "invalid": 0, "warnings": 0}
            topic_data = package_topics[topic]
            if not isinstance(topic_data, dict):
                counts["invalid"] += 1
                preview_topics[topic] = counts
                continue
            for collection_name, records in topic_data.items():
                if collection_name not in TOPIC_COLLECTIONS[topic] or not isinstance(records, list):
                    counts["invalid"] += 1
                    continue
                for record in records:
                    if (
                        not isinstance(record, dict)
                        or not isinstance(record.get("document_id"), str)
                        or not record.get("document_id")
                        or not isinstance(record.get("data"), dict)
                    ):
                        counts["invalid"] += 1
                        continue
                    current = self.store.get_record(collection_name, record["document_id"])
                    if current is None:
                        counts["created"] += 1
                    elif current == record["data"]:
                        counts["unchanged"] += 1
                    else:
                        counts["updated"] += 1
                    if record["data"].get("proof_path"):
                        counts["warnings"] += 1
            total_changes += counts["created"] + counts["updated"]
            preview_topics[topic] = counts

        invalid_count = sum(counts["invalid"] for counts in preview_topics.values())
        return {
            "topics": preview_topics,
            "total_changes": total_changes,
            "can_import": invalid_count == 0,
        }

    @requires_role("coordination")
    def import_package(self, topics: list[str], package: dict[str, object]) -> dict[str, object]:
        """Revalidates and atomically merges selected package records.

        Args:
            topics (list[str]): Topics confirmed by Coordination.
            package (dict[str, object]): Parsed JSON transfer package.

        Returns:
            result (dict[str, object]): Imported count and selected topics.

        Raises:
            ValueError: If records are invalid or exceed the atomic batch limit.
        """
        preview = self.preview_import(topics=topics, package=package)
        if not preview["can_import"]:
            raise ValueError("Import contains invalid records and cannot be confirmed.")

        changes = []
        for topic in topics:
            for collection_name, records in package["topics"][topic].items():
                for record in records:
                    if self.store.get_record(collection_name, record["document_id"]) != record["data"]:
                        changes.append(
                            {
                                "collection_name": collection_name,
                                "document_id": record["document_id"],
                                "data": record["data"],
                            }
                        )
        if len(changes) > 500:
            raise ValueError(f"Import has {len(changes)} changes; the atomic limit is 500.")
        if changes:
            self.store.merge_records(changes)
        return {"imported": len(changes), "topics": topics}
