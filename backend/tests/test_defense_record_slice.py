"""Tests for ExaminingBoard, DefenseRecord, FinalVersion, and checklist integration."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

VALID_DEFENSE_MEMBERS = [
    {"name": "Prof. A", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
    {"name": "Prof. B", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
    {"name": "Prof. C", "institution": "UFSM", "is_external": True, "has_doctorate": True},
]


class FakeExaminingBoardStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, examining_board: dict) -> dict:
        self.items[examining_board["examining_board_id"]] = examining_board
        return examining_board

    def get(self, examining_board_id: str) -> dict | None:
        return self.items.get(examining_board_id)

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item["enrollment"] == enrollment]


class FakeDefenseRecordStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, defense_record: dict) -> dict:
        self.items[defense_record["defense_record_id"]] = defense_record
        return defense_record

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item["enrollment"] == enrollment]


class FakeFinalVersionStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, final_version: dict) -> dict:
        self.items[final_version["final_version_id"]] = final_version
        return final_version

    def get_by_enrollment(self, enrollment: str) -> dict | None:
        matches = [item for item in self.items.values() if item["enrollment"] == enrollment]
        return matches[-1] if matches else None


def test_defense_board_requires_at_least_three_doctors():
    from domain.examining_board import create_examining_board

    store = FakeExaminingBoardStore()
    members = [VALID_DEFENSE_MEMBERS[0], VALID_DEFENSE_MEMBERS[2]]

    try:
        create_examining_board(
            enrollment="2026000001",
            kind="defense",
            chair_advisor_id="advisor-1",
            members=members,
            store=store,
        )
    except ValueError as error:
        assert "three doctors" in str(error) or "três doutores" in str(error)
    else:
        raise AssertionError("Expected invalid defense board to raise ValueError")


def test_defense_board_requires_external_member():
    from domain.examining_board import create_examining_board

    store = FakeExaminingBoardStore()
    members = [dict(member, is_external=False) for member in VALID_DEFENSE_MEMBERS]

    try:
        create_examining_board(
            enrollment="2026000001",
            kind="defense",
            chair_advisor_id="advisor-1",
            members=members,
            store=store,
        )
    except ValueError as error:
        assert "external" in str(error) or "externo" in str(error)
    else:
        raise AssertionError("Expected board without external member to raise ValueError")


def test_create_examining_board_persists_members():
    from domain.examining_board import create_examining_board

    store = FakeExaminingBoardStore()

    examining_board = create_examining_board(
        enrollment="2026000001",
        kind="defense",
        chair_advisor_id="advisor-1",
        members=VALID_DEFENSE_MEMBERS,
        store=store,
    )

    assert examining_board.examining_board_id in store.items
    assert len(store.items[examining_board.examining_board_id]["members"]) == 3


def test_defense_board_uses_configured_minimum_doctors():
    from domain.examining_board import create_examining_board

    store = FakeExaminingBoardStore()
    members = [VALID_DEFENSE_MEMBERS[0], VALID_DEFENSE_MEMBERS[2]]

    examining_board = create_examining_board(
        enrollment="2026000001",
        kind="defense",
        chair_advisor_id="advisor-1",
        members=members,
        store=store,
        program_config={"defense_requirements": {"min_doctors": 2, "min_external_members": 1}},
    )

    assert examining_board.examining_board_id in store.items


def test_record_approved_defense_updates_defense_requirement():
    from domain.defense_record import record_defense_result

    store = FakeDefenseRecordStore()

    defense_record = record_defense_result(
        enrollment="2026000001",
        examining_board_id="board-1",
        scheduled_date="2026-11-10",
        result="approved",
        store=store,
    )

    saved = store.list_by_enrollment("2026000001")
    assert defense_record.result == "approved"
    assert any(item.get("result") == "approved" for item in saved)


def test_final_version_delivery_updates_requirement():
    from domain.final_version import deliver_final_version

    store = FakeFinalVersionStore()

    final_version = deliver_final_version(enrollment="2026000001", proof_path="proofs/final.pdf", store=store)

    saved = store.get_by_enrollment("2026000001")
    assert final_version.status == "delivered"
    assert saved.get("status") == "delivered"


def test_defense_and_final_version_are_independent_requirements():
    defense_store = FakeDefenseRecordStore()
    final_version_store = FakeFinalVersionStore()
    defense_store.save(
        {
            "defense_record_id": "defense-1",
            "enrollment": "2026000001",
            "examining_board_id": "board-1",
            "scheduled_date": "2026-11-10",
            "result": "approved",
        }
    )

    defense_approved = any(item.get("result") == "approved" for item in defense_store.list_by_enrollment("2026000001"))
    final_version_delivered = final_version_store.get_by_enrollment("2026000001") is not None

    assert defense_approved is True
    assert final_version_delivered is False
