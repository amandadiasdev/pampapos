"""Behavior tests for selective data export and import."""

import csv
import io
import json
import zipfile

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.data_transfer import get_data_transfer_store, router


class FakeDataTransferStore:
    """In-memory Firestore boundary used by data-transfer API tests."""

    def __init__(self, records: dict[str, list[dict[str, object]]]):
        self.records = records

    def list_records(self, collection_name: str) -> list[dict[str, object]]:
        """Returns records previously arranged for one collection.

        Args:
            collection_name (str): Collection requested by the transfer service.

        Returns:
            records (list[dict[str, object]]): Stored records for the collection.
        """
        return self.records.get(collection_name, [])

    def get_record(self, collection_name: str, document_id: str) -> dict[str, object] | None:
        """Returns stored data for one document.

        Args:
            collection_name (str): Collection containing the document.
            document_id (str): Firestore document identifier.

        Returns:
            data (dict[str, object] | None): Stored fields, or None when absent.
        """
        for record in self.records.get(collection_name, []):
            if record["document_id"] == document_id:
                return record["data"]
        return None

    def merge_records(self, records: list[dict[str, object]]) -> None:
        """Merges records by document identifier.

        Args:
            records (list[dict[str, object]]): Validated collection, identifier, and data entries.
        """
        for incoming in records:
            collection_records = self.records.setdefault(incoming["collection_name"], [])
            existing = next(
                (record for record in collection_records if record["document_id"] == incoming["document_id"]),
                None,
            )
            if existing:
                existing["data"] = incoming["data"]
            else:
                collection_records.append({"document_id": incoming["document_id"], "data": incoming["data"]})


def build_client(store: FakeDataTransferStore) -> TestClient:
    """Builds a client with the Firestore boundary replaced.

    Args:
        store (FakeDataTransferStore): In-memory transfer store.

    Returns:
        client (TestClient): API client for the data-transfer router.
    """
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_data_transfer_store] = lambda: store
    return TestClient(app)


def test_coordination_exports_only_selected_topic_as_json() -> None:
    """Coordination receives a reimportable JSON package with selected data."""
    client = build_client(
        FakeDataTransferStore(
            {
                "students": [{"document_id": "2026000001", "data": {"name": "Ana"}}],
                "advisors": [{"document_id": "advisor-1", "data": {"name": "Bia"}}],
                "credits": [{"document_id": "credit-1", "data": {"amount": 4}}],
            }
        )
    )

    response = client.post(
        "/data-transfer/export",
        headers={"X-Actor-Id": "coord@example.com", "X-Actor-Role": "coordination"},
        json={"format": "json", "topics": ["registrations"], "enrollments": None},
    )

    assert response.status_code == 200
    package = response.json()
    assert package["schema_version"] == 1
    assert package["topics"] == {
        "registrations": {
            "students": [{"document_id": "2026000001", "data": {"name": "Ana"}}],
            "advisors": [{"document_id": "advisor-1", "data": {"name": "Bia"}}],
        }
    }


def test_export_filters_student_records_and_keeps_work_plan_relationships() -> None:
    """A Student filter retains related advising and WorkPlan records only."""
    client = build_client(
        FakeDataTransferStore(
            {
                "students": [
                    {
                        "document_id": "2026000001",
                        "data": {"name": "Ana", "advisor_id": "advisor-1", "co_advisor_ids": []},
                    },
                    {
                        "document_id": "2026000002",
                        "data": {"name": "Carla", "advisor_id": "advisor-2", "co_advisor_ids": []},
                    },
                ],
                "advisors": [
                    {"document_id": "advisor-1", "data": {"name": "Bia"}},
                    {"document_id": "advisor-2", "data": {"name": "Dora"}},
                ],
                "work_plans": [
                    {"document_id": "plan-1", "data": {"work_plan_id": "plan-1", "enrollment": "2026000001"}},
                    {"document_id": "plan-2", "data": {"work_plan_id": "plan-2", "enrollment": "2026000002"}},
                ],
                "work_plan_stages": [
                    {"document_id": "stage-1", "data": {"stage_id": "stage-1", "work_plan_id": "plan-1"}},
                    {"document_id": "stage-2", "data": {"stage_id": "stage-2", "work_plan_id": "plan-2"}},
                ],
                "work_plan_tasks": [
                    {"document_id": "task-1", "data": {"task_id": "task-1", "stage_id": "stage-1"}},
                    {"document_id": "task-2", "data": {"task_id": "task-2", "stage_id": "stage-2"}},
                ],
                "progress_updates": [
                    {"document_id": "update-1", "data": {"task_id": "task-1", "student_id": "2026000001"}},
                    {"document_id": "update-2", "data": {"task_id": "task-2", "student_id": "2026000002"}},
                ],
            }
        )
    )

    response = client.post(
        "/data-transfer/export",
        headers={"X-Actor-Id": "coord@example.com", "X-Actor-Role": "coordination"},
        json={
            "format": "json",
            "topics": ["registrations", "work_plans"],
            "enrollments": ["2026000001"],
        },
    )

    assert response.status_code == 200
    topics = response.json()["topics"]
    assert [record["document_id"] for record in topics["registrations"]["students"]] == ["2026000001"]
    assert [record["document_id"] for record in topics["registrations"]["advisors"]] == ["advisor-1"]
    assert [record["document_id"] for record in topics["work_plans"]["work_plans"]] == ["plan-1"]
    assert [record["document_id"] for record in topics["work_plans"]["work_plan_stages"]] == ["stage-1"]
    assert [record["document_id"] for record in topics["work_plans"]["work_plan_tasks"]] == ["task-1"]
    assert [record["document_id"] for record in topics["work_plans"]["progress_updates"]] == ["update-1"]


def test_coordination_exports_selected_topics_as_csv_archive() -> None:
    """CSV export returns one readable file per selected collection."""
    client = build_client(
        FakeDataTransferStore(
            {
                "students": [
                    {
                        "document_id": "2026000001",
                        "data": {"name": "Ana", "co_advisor_ids": ["advisor-2"]},
                    }
                ],
                "advisors": [],
            }
        )
    )

    response = client.post(
        "/data-transfer/export",
        headers={"X-Actor-Id": "coord@example.com", "X-Actor-Role": "coordination"},
        json={"format": "csv", "topics": ["registrations"], "enrollments": None},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        assert sorted(archive.namelist()) == ["registrations/advisors.csv", "registrations/students.csv"]
        rows = list(csv.DictReader(io.TextIOWrapper(archive.open("registrations/students.csv"), encoding="utf-8")))
    assert rows == [{"document_id": "2026000001", "co_advisor_ids": '["advisor-2"]', "name": "Ana"}]


def test_import_preview_classifies_changes_without_writing() -> None:
    """Preview reports creates, updates, and unchanged records by topic."""
    store = FakeDataTransferStore(
        {
            "students": [
                {"document_id": "same", "data": {"name": "Ana"}},
                {"document_id": "changed", "data": {"name": "Old name"}},
            ]
        }
    )
    client = build_client(store)
    package = {
        "schema_version": 1,
        "topics": {
            "registrations": {
                "students": [
                    {"document_id": "same", "data": {"name": "Ana"}},
                    {"document_id": "changed", "data": {"name": "New name"}},
                    {"document_id": "new", "data": {"name": "Bia"}},
                ],
                "advisors": [],
            }
        },
    }

    response = client.post(
        "/data-transfer/import/preview",
        headers={"X-Actor-Id": "coord@example.com", "X-Actor-Role": "coordination"},
        data={"topics": json.dumps(["registrations"])},
        files={"file": ("pampapos-data.json", json.dumps(package), "application/json")},
    )

    assert response.status_code == 200
    assert response.json() == {
        "topics": {
            "registrations": {
                "created": 1,
                "updated": 1,
                "unchanged": 1,
                "invalid": 0,
                "warnings": 0,
            }
        },
        "total_changes": 2,
        "can_import": True,
    }
    assert store.get_record("students", "changed") == {"name": "Old name"}


def test_confirmed_import_merges_changes_without_deleting_absent_records() -> None:
    """Confirmed import creates and updates records while preserving other data."""
    store = FakeDataTransferStore(
        {
            "students": [
                {"document_id": "changed", "data": {"name": "Old name"}},
                {"document_id": "preserved", "data": {"name": "Keep me"}},
            ]
        }
    )
    client = build_client(store)
    package = {
        "schema_version": 1,
        "topics": {
            "registrations": {
                "students": [
                    {"document_id": "changed", "data": {"name": "New name"}},
                    {"document_id": "new", "data": {"name": "Bia"}},
                ],
                "advisors": [],
            }
        },
    }

    response = client.post(
        "/data-transfer/import",
        headers={"X-Actor-Id": "coord@example.com", "X-Actor-Role": "coordination"},
        data={"topics": json.dumps(["registrations"])},
        files={"file": ("pampapos-data.json", json.dumps(package), "application/json")},
    )

    assert response.status_code == 200
    assert response.json() == {"imported": 2, "topics": ["registrations"]}
    assert store.get_record("students", "changed") == {"name": "New name"}
    assert store.get_record("students", "new") == {"name": "Bia"}
    assert store.get_record("students", "preserved") == {"name": "Keep me"}


def test_non_coordination_role_cannot_transfer_data() -> None:
    """Transfer endpoints deny non-Coordination roles before accessing data."""
    client = build_client(FakeDataTransferStore({"students": [], "advisors": []}))

    response = client.post(
        "/data-transfer/export",
        headers={"X-Actor-Id": "student-1", "X-Actor-Role": "student"},
        json={"format": "json", "topics": ["registrations"], "enrollments": None},
    )

    assert response.status_code == 403


def test_transfer_requires_explicit_actor_identity() -> None:
    """Sensitive transfer endpoints never assume a default Coordination actor."""
    client = build_client(FakeDataTransferStore({"students": [], "advisors": []}))

    response = client.post(
        "/data-transfer/export",
        json={"format": "json", "topics": ["registrations"], "enrollments": None},
    )

    assert response.status_code == 422
