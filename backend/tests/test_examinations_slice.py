"""Tests for Qualification and Defense examination workflows."""

from fastapi.testclient import TestClient

from api.defense import get_defense_service
from api.program_config import get_program_config
from api.examinations import (
    get_checklist_store,
    get_credit_store,
    get_milestone_store,
    get_production_store,
    get_requirement_store,
    DefaultEligibilityService,
    get_eligibility_service,
    get_examination_schedule_store,
    get_examination_record_store,
    get_examination_final_version_store,
    get_examination_board_store,
)
from api.main import app


class FakeExaminationScheduleStore:
    def __init__(self) -> None:
        self.records: dict[str, dict] = {}

    def save(self, record: dict) -> dict:
        self.records[record["examination_schedule_id"]] = record
        return record

    def get(self, examination_schedule_id: str) -> dict | None:
        return self.records.get(examination_schedule_id)

    def update(self, examination_schedule_id: str, values: dict) -> dict | None:
        record = self.records.get(examination_schedule_id)
        if record is None:
            return None
        record.update(values)
        return record

    def list_by_kind(self, kind: str) -> list[dict]:
        return [r for r in self.records.values() if r.get("kind") == kind]

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [r for r in self.records.values() if r.get("enrollment") == enrollment]


class FakeEligibilityService:
    def __init__(self, eligible: bool) -> None:
        self.eligible = eligible

    def infer(self, enrollment: str, event: str) -> dict:
        return {"eligible": self.eligible, "conditions": {}}


class FakeExaminingBoardStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, examining_board: dict) -> dict:
        self.items[examining_board["examining_board_id"]] = examining_board
        return examining_board

    def get(self, examining_board_id: str) -> dict | None:
        return self.items.get(examining_board_id)

    def update(self, examining_board_id: str, values: dict) -> dict | None:
        record = self.items.get(examining_board_id)
        if record is None:
            return None
        record.update(values)
        return record

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item["enrollment"] == enrollment]


class FakeExaminationRecordStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, record: dict) -> dict:
        self.items[record["defense_record_id"]] = record
        return record

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [item for item in self.items.values() if item.get("enrollment") == enrollment]


class FakeFinalVersionStore:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def save(self, final_version: dict) -> dict:
        self.items[final_version["final_version_id"]] = final_version
        return final_version

    def get_by_enrollment(self, enrollment: str) -> dict | None:
        matches = [item for item in self.items.values() if item.get("enrollment") == enrollment]
        return matches[-1] if matches else None


class FakeStudentStore:
    """In-memory StudentStore for conclusion route tests."""

    def __init__(self, students: dict[str, dict]) -> None:
        self.students = dict(students)

    def update_situation(self, enrollment: str, situation: str) -> None:
        self.students[enrollment]["situation"] = situation


class FakeChecklistStore:
    """In-memory ChecklistStore for service-level examination eligibility tests."""

    def __init__(self, student_data: dict[str, dict]) -> None:
        self.student_data = dict(student_data)

    def get_student_data(self, enrollment: str) -> dict:
        return self.student_data.get(enrollment, {})


class FakeRequirementStore:
    """In-memory RequirementStore for examination eligibility tests."""

    def __init__(self, requirements: list[dict]) -> None:
        self.records = list(requirements)

    def list(self, include_inactive: bool = False) -> list[dict]:
        if include_inactive:
            return self.records
        return [record for record in self.records if record.get("active")]


class FakeCreditStore:
    """In-memory CreditStore for examination eligibility tests."""

    def __init__(self, credits: list[dict]) -> None:
        self.credits = list(credits)

    def list_for(self, enrollment: str) -> list[dict]:
        return [dict(credit) for credit in self.credits if credit.get("enrollment") == enrollment]


class FakeMilestoneStore:
    """In-memory MilestoneStore for examination eligibility tests."""

    def __init__(self, milestones: list[dict]) -> None:
        self.milestones = list(milestones)

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        return [dict(milestone) for milestone in self.milestones if milestone.get("enrollment") == enrollment]


class FakeProductionStore:
    """In-memory ProductionStore for qualification eligibility tests."""

    def __init__(self, productions: list[dict]) -> None:
        self.productions = list(productions)

    def list_productions_by_student(self, student_id: str) -> list[dict]:
        return [dict(production) for production in self.productions if production.get("student_id") == student_id]


class FakeDefenseService:
    """Minimal defense service replacement for unit-style service tests."""

    def check(self, enrollment: str) -> dict:
        return {"verdict": True, "conditions": {}}


VALID_DEFENSE_MEMBERS = [
    {"name": "Prof. Dra. Ana Silva", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
    {"name": "Prof. Dr. Carlos Lima", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
    {"name": "Prof. Dr. Bruno Soares", "institution": "UFSM", "is_external": True, "has_doctorate": True},
]


def test_coordination_cannot_confirm_defense_schedule_when_student_is_not_eligible() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=False)
    client = TestClient(app)

    created = client.post(
        "/students/2026000001/examinations/defense/schedule",
        json={"scheduled_at": "2026-10-10T14:00:00", "location": "Sala 101", "title": "Dissertação"},
    )
    assert created.status_code == 201

    schedule_id = created.json()["examination_schedule_id"]
    confirmed = client.post(f"/examination-schedules/{schedule_id}/confirm")

    assert confirmed.status_code == 409
    assert "aptidão" in confirmed.json()["detail"].lower()

    app.dependency_overrides.clear()


def test_consolidated_defense_schedule_confirm_route_blocks_without_eligibility() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=False)
    client = TestClient(app)

    created = client.post(
        "/students/2026000014/examinations/defense/schedule",
        json={"scheduled_at": "2026-10-10T14:00:00", "location": "Sala 101", "title": "Dissertação"},
    )
    schedule_id = created.json()["examination_schedule_id"]

    confirmed = client.post(f"/examinations/defense/schedules/{schedule_id}/confirm")

    assert confirmed.status_code == 409
    assert "aptidão" in confirmed.json()["detail"].lower()

    app.dependency_overrides.clear()


def test_advisor_creates_qualification_schedule_draft() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=True)
    client = TestClient(app)

    created = client.post(
        "/students/2026000002/examinations/qualification/schedule",
        json={"scheduled_at": "2026-08-15T10:00:00", "location": "Sala 201", "title": "Proposta de Pesquisa"},
    )
    assert created.status_code == 201
    data = created.json()
    assert data["review_status"] == "draft"
    assert data["kind"] == "qualification"
    assert data["enrollment"] == "2026000002"

    app.dependency_overrides.clear()


def test_coordination_confirms_qualification_schedule_when_eligible() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=True)
    client = TestClient(app)

    created = client.post(
        "/students/2026000003/examinations/qualification/schedule",
        json={"scheduled_at": "2026-08-20T14:00:00", "location": "Sala 301", "title": "Qualificação"},
    )
    schedule_id = created.json()["examination_schedule_id"]

    confirmed = client.post(f"/examination-schedules/{schedule_id}/confirm")
    assert confirmed.status_code == 200
    assert confirmed.json()["review_status"] == "confirmed"

    app.dependency_overrides.clear()


def test_coordination_rejects_schedule_with_reason() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=True)
    client = TestClient(app)

    created = client.post(
        "/students/2026000004/examinations/defense/schedule",
        json={"scheduled_at": "2026-09-01T09:00:00", "location": "Sala 401", "title": "Defesa"},
    )
    schedule_id = created.json()["examination_schedule_id"]

    rejected = client.post(
        f"/examination-schedules/{schedule_id}/reject",
        json={"reason": "Data indisponível para membros externos."},
    )
    assert rejected.status_code == 200
    data = rejected.json()
    assert data["review_status"] == "rejected"
    assert "indisponível" in data["rejection_reason"]

    app.dependency_overrides.clear()


def test_consolidated_schedule_reject_route_checks_kind() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=True)
    client = TestClient(app)

    created = client.post(
        "/students/2026000016/examinations/qualification/schedule",
        json={"scheduled_at": "2026-09-10T09:00:00", "location": "Sala 402", "title": "Qualificação"},
    )
    schedule_id = created.json()["examination_schedule_id"]

    wrong_kind = client.post(
        f"/examinations/defense/schedules/{schedule_id}/reject",
        json={"reason": "Data indisponível."},
    )
    rejected = client.post(
        f"/examinations/qualification/schedules/{schedule_id}/reject",
        json={"reason": "Data indisponível."},
    )

    assert wrong_kind.status_code == 404
    assert rejected.status_code == 200
    assert rejected.json()["review_status"] == "rejected"
    assert "indisponível" in rejected.json()["rejection_reason"]

    app.dependency_overrides.clear()


def test_examining_board_starts_as_draft() -> None:
    from api.examining_boards import get_examining_board_store
    from api.program_config import get_program_config

    store = FakeExaminingBoardStore()
    app.dependency_overrides[get_examining_board_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: {}
    client = TestClient(app)

    response = client.post(
        "/students/2026000005/examining-boards",
        json={
            "kind": "defense",
            "chair_advisor_id": "advisor-id-1",
            "members": VALID_DEFENSE_MEMBERS,
        },
    )
    assert response.status_code == 201
    assert response.json()["review_status"] == "draft"

    app.dependency_overrides.clear()


def test_coordination_confirms_examining_board() -> None:
    from api.examining_boards import get_examining_board_store
    from api.program_config import get_program_config

    store = FakeExaminingBoardStore()
    app.dependency_overrides[get_examining_board_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: {}
    client = TestClient(app)

    board_resp = client.post(
        "/students/2026000006/examining-boards",
        json={
            "kind": "defense",
            "chair_advisor_id": "advisor-id-2",
            "members": VALID_DEFENSE_MEMBERS,
        },
    )
    board_id = board_resp.json()["examining_board_id"]

    confirmed = client.post(f"/examining-boards/{board_id}/confirm")
    assert confirmed.status_code == 200
    assert confirmed.json()["review_status"] == "confirmed"

    app.dependency_overrides.clear()


def test_coordination_sees_board_validation_messages_before_confirmation() -> None:
    from api.examining_boards import get_examining_board_store
    from api.program_config import get_program_config

    store = FakeExaminingBoardStore()
    store.save(
        {
            "examining_board_id": "board-invalid-external",
            "enrollment": "2026000013",
            "kind": "defense",
            "chair_advisor_id": "advisor-id-3",
            "members": [dict(member, is_external=False) for member in VALID_DEFENSE_MEMBERS],
            "review_status": "draft",
        }
    )
    app.dependency_overrides[get_examining_board_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: {}
    client = TestClient(app)

    response = client.post("/examining-boards/board-invalid-external/validate")

    assert response.status_code == 200
    payload = response.json()
    assert payload["is_valid"] is False
    assert any("externo" in message.lower() for message in payload["messages"])

    app.dependency_overrides.clear()


def test_consolidated_board_validation_route_checks_kind_and_messages() -> None:
    from api.examining_boards import get_examining_board_store
    from api.program_config import get_program_config

    store = FakeExaminingBoardStore()
    store.save(
        {
            "examining_board_id": "board-invalid-consolidated",
            "enrollment": "2026000015",
            "kind": "defense",
            "chair_advisor_id": "advisor-id-4",
            "members": [dict(member, is_external=False) for member in VALID_DEFENSE_MEMBERS],
            "review_status": "draft",
        }
    )
    app.dependency_overrides[get_examining_board_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: {}
    client = TestClient(app)

    response = client.post("/examinations/defense/boards/board-invalid-consolidated/validate")

    assert response.status_code == 200
    payload = response.json()
    assert payload["is_valid"] is False
    assert any("externo" in message.lower() for message in payload["messages"])

    app.dependency_overrides.clear()


def test_defense_board_validation_reports_all_missing_normative_requirements() -> None:
    from api.examining_boards import get_examining_board_store
    from api.program_config import get_program_config

    store = FakeExaminingBoardStore()
    store.save(
        {
            "examining_board_id": "board-invalid-composition",
            "enrollment": "2026000020",
            "kind": "defense",
            "chair_advisor_id": "",
            "members": [
                {"name": "Prof. Ana", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
                {"name": "Prof. Bia", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": False},
            ],
            "has_co_advisor": True,
            "review_status": "draft",
        }
    )
    app.dependency_overrides[get_examining_board_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: {
        "defense_requirements": {
            "min_doctors": 3,
            "min_external_members": 1,
            "requires_coadvisor_extra_member": True,
        }
    }
    client = TestClient(app)

    response = client.post("/examinations/defense/boards/board-invalid-composition/validate")

    assert response.status_code == 200
    payload = response.json()
    assert payload["is_valid"] is False
    messages = " ".join(payload["messages"]).lower()
    assert "quatro" in messages
    assert "três doutores" in messages
    assert "externo" in messages
    assert "orientador presidente" in messages
    assert "coorientador" in messages

    app.dependency_overrides.clear()


def test_consolidated_board_list_route_filters_by_kind() -> None:
    board_store = FakeExaminingBoardStore()
    board_store.save(
        {
            "examining_board_id": "board-qualification-list",
            "enrollment": "2026000019",
            "kind": "qualification",
            "chair_advisor_id": "advisor-id-5",
            "members": VALID_DEFENSE_MEMBERS,
            "review_status": "draft",
        }
    )
    board_store.save(
        {
            "examining_board_id": "board-defense-list",
            "enrollment": "2026000019",
            "kind": "defense",
            "chair_advisor_id": "advisor-id-6",
            "members": VALID_DEFENSE_MEMBERS,
            "review_status": "draft",
        }
    )
    app.dependency_overrides[get_examination_board_store] = lambda: board_store
    client = TestClient(app)

    response = client.get("/students/2026000019/examinations/qualification/boards")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["examining_board_id"] == "board-qualification-list"

    app.dependency_overrides.clear()


def test_student_examinations_summary_groups_exam_data_by_kind() -> None:
    schedule_store = FakeExaminationScheduleStore()
    board_store = FakeExaminingBoardStore()
    record_store = FakeExaminationRecordStore()
    version_store = FakeFinalVersionStore()
    schedule_store.save(
        {
            "examination_schedule_id": "schedule-defense-summary",
            "enrollment": "2026000021",
            "kind": "defense",
            "scheduled_at": "2026-10-10T14:00:00",
            "location": "Sala 101",
            "title": "Dissertação",
            "review_status": "confirmed",
            "rejection_reason": None,
            "created_at": "2026-07-01T00:00:00+00:00",
        }
    )
    schedule_store.save(
        {
            "examination_schedule_id": "schedule-defense-rejected-summary",
            "enrollment": "2026000021",
            "kind": "defense",
            "scheduled_at": "2026-11-10T14:00:00",
            "location": "Sala 102",
            "title": "Defesa rejeitada",
            "review_status": "rejected",
            "rejection_reason": "Data indisponível.",
            "created_at": "2026-07-02T00:00:00+00:00",
        }
    )
    board_store.save(
        {
            "examining_board_id": "board-defense-summary",
            "enrollment": "2026000021",
            "kind": "defense",
            "chair_advisor_id": "advisor-id-7",
            "members": VALID_DEFENSE_MEMBERS,
            "has_co_advisor": False,
            "created_at": "2026-07-01T00:00:00+00:00",
            "review_status": "confirmed",
            "rejection_reason": None,
        }
    )
    record_store.save(
        {
            "defense_record_id": "result-defense-summary",
            "enrollment": "2026000021",
            "examining_board_id": "board-defense-summary",
            "scheduled_date": "2026-10-10",
            "result": "approved",
            "recorded_at": "2026-10-10T18:00:00+00:00",
            "kind": "defense",
        }
    )
    version_store.save(
        {
            "final_version_id": "final-version-summary",
            "enrollment": "2026000021",
            "delivered_at": "2026-10-20T12:00:00+00:00",
            "proof_path": "proofs/final.pdf",
            "status": "delivered",
        }
    )
    app.dependency_overrides[get_examination_schedule_store] = lambda: schedule_store
    app.dependency_overrides[get_examination_board_store] = lambda: board_store
    app.dependency_overrides[get_examination_record_store] = lambda: record_store
    app.dependency_overrides[get_examination_final_version_store] = lambda: version_store
    client = TestClient(app)

    response = client.get("/students/2026000021/examinations")

    assert response.status_code == 200
    qualification = response.json()["examinations"][0]
    defense = response.json()["examinations"][1]
    assert qualification["kind"] == "qualification"
    assert qualification["status"] == "not_started"
    assert defense["kind"] == "defense"
    assert defense["status"] == "completed"
    assert defense["schedules"][0]["examination_schedule_id"] == "schedule-defense-summary"
    assert defense["latest_schedule"]["examination_schedule_id"] == "schedule-defense-summary"
    assert defense["boards"][0]["examining_board_id"] == "board-defense-summary"
    assert defense["results"][0]["defense_record_id"] == "result-defense-summary"
    assert defense["final_version"]["final_version_id"] == "final-version-summary"
    assert defense["pending_actions"] == []

    app.dependency_overrides.clear()


def test_qualification_eligibility_from_requirements_is_false_when_pending() -> None:
    store = FakeChecklistStore(
        {
            "2026000001": {
                "enrollment": "2026000001",
                "situation": "regular",
                "regime": "regular",
                "entry_semester": "2026-1",
            }
        }
    )
    service = DefaultEligibilityService(
        defense_service=FakeDefenseService(),
        checklist_store=store,
        requirement_store=FakeRequirementStore(
            [
                {
                    "requirement_id": "req-qualification-approved",
                    "normative_instruction_code": "IN X",
                    "requirement_type": "qualification_approved",
                    "parameters": {},
                    "applies_to_events": ["qualification"],
                    "applies_to_regimes": ["regular"],
                    "effective_from_semester": "2025-1",
                    "applies_retroactively": False,
                    "active": True,
                }
            ]
        ),
        config={"min_total": 0, "min_from_courses": 0, "min_per_group": {}, "qualifying_qualis": ["A1"]},
        credit_store=FakeCreditStore([]),
        milestone_store=FakeMilestoneStore([]),
        production_store=FakeProductionStore([]),
    )

    result = service.infer("2026000001", "qualification")

    assert result["eligible"] is False
    assert result["conditions"]["req-qualification-approved"] is False


def test_qualification_eligibility_from_requirements_becomes_true_with_facts() -> None:
    store = FakeChecklistStore(
        {
            "2026000002": {
                "enrollment": "2026000002",
                "situation": "regular",
                "regime": "regular",
                "entry_semester": "2026-1",
            }
        }
    )
    service = DefaultEligibilityService(
        defense_service=FakeDefenseService(),
        checklist_store=store,
        requirement_store=FakeRequirementStore(
            [
                {
                    "requirement_id": "req-qualification-approved",
                    "normative_instruction_code": "IN X",
                    "requirement_type": "qualification_approved",
                    "parameters": {},
                    "applies_to_events": ["qualification"],
                    "applies_to_regimes": ["regular"],
                    "effective_from_semester": "2025-1",
                    "applies_retroactively": False,
                    "active": True,
                }
            ]
        ),
        config={"min_total": 0, "min_from_courses": 0, "min_per_group": {}, "qualifying_qualis": ["A1"]},
        credit_store=FakeCreditStore([]),
        milestone_store=FakeMilestoneStore(
            [
                {
                    "milestone_id": "milestone-qualification-approved",
                    "enrollment": "2026000002",
                    "kind": "qualification",
                    "status": "approved",
                }
            ]
        ),
        production_store=FakeProductionStore([]),
    )

    result = service.infer("2026000002", "qualification")

    assert result["eligible"] is True
    assert result["conditions"]["req-qualification-approved"] is True


def test_qualification_checklist_endpoint_reflects_ineligibility() -> None:
    app.dependency_overrides[get_checklist_store] = lambda: FakeChecklistStore(
        {
            "2026000003": {
                "enrollment": "2026000003",
                "situation": "regular",
                "regime": "regular",
                "entry_semester": "2026-1",
            }
        }
    )
    app.dependency_overrides[get_requirement_store] = lambda: FakeRequirementStore(
        [
            {
                "requirement_id": "req-qualification-approved",
                "normative_instruction_code": "IN X",
                "requirement_type": "qualification_approved",
                "parameters": {},
                "applies_to_events": ["qualification"],
                "applies_to_regimes": ["regular"],
                "effective_from_semester": "2025-1",
                "applies_retroactively": False,
                "active": True,
            }
        ]
    )
    app.dependency_overrides[get_credit_store] = lambda: FakeCreditStore([])
    app.dependency_overrides[get_milestone_store] = lambda: FakeMilestoneStore([])
    app.dependency_overrides[get_production_store] = lambda: FakeProductionStore([])
    app.dependency_overrides[get_program_config] = lambda: {
        "min_total": 0,
        "min_from_courses": 0,
        "min_per_group": {},
        "qualifying_qualis": ["A1", "A2", "A3", "A4"],
    }
    app.dependency_overrides[get_defense_service] = lambda: FakeDefenseService()

    response = TestClient(app).get("/students/2026000003/examinations/qualification/checklist")

    assert response.status_code == 200
    payload = response.json()
    assert payload["eligible"] is False
    assert payload["conditions"]["req-qualification-approved"] is False
    assert payload["condition_items"][0]["requirement_id"] == "req-qualification-approved"
    assert payload["condition_items"][0]["requirement_type"] == "qualification_approved"
    assert payload["condition_items"][0]["normative_instruction_code"] == "IN X"
    assert payload["condition_items"][0]["fulfilled"] is False

    app.dependency_overrides.clear()


def test_qualification_checklist_endpoint_returns_404_when_student_not_found() -> None:
    app.dependency_overrides[get_checklist_store] = lambda: FakeChecklistStore({})
    app.dependency_overrides[get_requirement_store] = lambda: FakeRequirementStore([])
    app.dependency_overrides[get_credit_store] = lambda: FakeCreditStore([])
    app.dependency_overrides[get_milestone_store] = lambda: FakeMilestoneStore([])
    app.dependency_overrides[get_production_store] = lambda: FakeProductionStore([])
    app.dependency_overrides[get_program_config] = lambda: {
        "min_total": 0,
        "min_from_courses": 0,
        "min_per_group": {},
        "qualifying_qualis": [],
    }
    app.dependency_overrides[get_defense_service] = lambda: FakeDefenseService()

    response = TestClient(app).get("/students/9999999999/examinations/qualification/checklist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Discente não encontrado."

    app.dependency_overrides.clear()


def test_qualification_result_approved_is_persisted() -> None:
    record_store = FakeExaminationRecordStore()
    board_store = FakeExaminingBoardStore()
    board_store.save(
        {
            "examining_board_id": "board-qual-001",
            "enrollment": "2026000007",
            "kind": "qualification",
            "review_status": "confirmed",
        }
    )
    app.dependency_overrides[get_examination_record_store] = lambda: record_store
    app.dependency_overrides[get_examination_board_store] = lambda: board_store
    client = TestClient(app)

    response = client.post(
        "/students/2026000007/examinations/qualification/result",
        json={
            "examining_board_id": "board-qual-001",
            "scheduled_date": "2026-08-20",
            "result": "approved",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["result"] == "approved"
    assert data["kind"] == "qualification"

    app.dependency_overrides.clear()


def test_defense_result_approved_is_persisted() -> None:
    record_store = FakeExaminationRecordStore()
    board_store = FakeExaminingBoardStore()
    board_store.save(
        {
            "examining_board_id": "board-def-001",
            "enrollment": "2026000008",
            "kind": "defense",
            "review_status": "confirmed",
        }
    )
    app.dependency_overrides[get_examination_record_store] = lambda: record_store
    app.dependency_overrides[get_examination_board_store] = lambda: board_store
    client = TestClient(app)

    response = client.post(
        "/students/2026000008/examinations/defense/result",
        json={
            "examining_board_id": "board-def-001",
            "scheduled_date": "2026-10-10",
            "result": "approved",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["result"] == "approved"
    assert data["kind"] == "defense"

    app.dependency_overrides.clear()


def test_consolidated_defense_result_route_persists_result() -> None:
    record_store = FakeExaminationRecordStore()
    board_store = FakeExaminingBoardStore()
    board_store.save(
        {
            "examining_board_id": "board-def-002",
            "enrollment": "2026000016",
            "kind": "defense",
            "review_status": "confirmed",
        }
    )
    app.dependency_overrides[get_examination_record_store] = lambda: record_store
    app.dependency_overrides[get_examination_board_store] = lambda: board_store
    client = TestClient(app)

    response = client.post(
        "/examinations/defense/results",
        json={
            "student_id": "2026000016",
            "examining_board_id": "board-def-002",
            "scheduled_date": "2026-10-10",
            "result": "approved",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["enrollment"] == "2026000016"
    assert data["result"] == "approved"
    assert data["kind"] == "defense"

    app.dependency_overrides.clear()


def test_final_version_is_allowed_only_for_defense() -> None:
    version_store = FakeFinalVersionStore()
    app.dependency_overrides[get_examination_final_version_store] = lambda: version_store
    client = TestClient(app)

    blocked = client.post(
        "/students/2026000009/examinations/qualification/final-version",
        json={"proof_path": "proofs/qual-final.pdf"},
    )
    assert blocked.status_code == 422
    assert "defesa" in blocked.json()["detail"].lower()

    allowed = client.post(
        "/students/2026000009/examinations/defense/final-version",
        json={"proof_path": "proofs/defense-final.pdf"},
    )
    assert allowed.status_code == 201

    app.dependency_overrides.clear()


def test_consolidated_conclusion_confirm_route_blocks_ineligible_student(monkeypatch) -> None:
    from api import students as students_api

    student = {
        "enrollment": "2026000018",
        "regime": "regular",
        "entry_semester": "2026-1",
        "situation": "regular",
    }
    app.dependency_overrides[students_api.get_student_store] = lambda: FakeStudentStore({"2026000018": student})
    app.dependency_overrides[students_api.get_checklist_store] = lambda: FakeChecklistStore({"2026000018": student})
    app.dependency_overrides[students_api.get_requirement_store] = lambda: FakeRequirementStore(
        [
            {
                "requirement_id": "req-defense",
                "normative_instruction_code": "Regimento",
                "requirement_type": "defense_approved",
                "parameters": {},
                "applies_to_events": ["conclusion"],
                "applies_to_regimes": ["regular"],
                "effective_from_semester": "2026-1",
                "applies_retroactively": False,
                "active": True,
            }
        ]
    )
    monkeypatch.setattr(students_api, "_assemble_all_student_facts", lambda enrollment, student_data, config: [])
    client = TestClient(app)

    response = client.post("/examinations/conclusion/confirm", json={"student_id": "2026000018"})

    assert response.status_code == 400
    assert "elegível" in response.json()["detail"].lower()

    app.dependency_overrides.clear()


def test_consolidated_final_version_route_registers_delivery() -> None:
    version_store = FakeFinalVersionStore()
    app.dependency_overrides[get_examination_final_version_store] = lambda: version_store
    client = TestClient(app)

    response = client.post(
        "/examinations/defense/final-version",
        json={"student_id": "2026000017", "proof_path": "proofs/defense-final.pdf"},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["enrollment"] == "2026000017"
    assert data["status"] == "delivered"

    app.dependency_overrides.clear()


def test_student_cannot_confirm_examination_schedule() -> None:
    store = FakeExaminationScheduleStore()
    app.dependency_overrides[get_examination_schedule_store] = lambda: store
    app.dependency_overrides[get_eligibility_service] = lambda: FakeEligibilityService(eligible=True)
    client = TestClient(app)
    created = client.post(
        "/students/2026000010/examinations/defense/schedule",
        json={"scheduled_at": "2026-10-10T14:00:00", "location": "Sala 101", "title": "Dissertação"},
        headers={"X-Actor-Role": "advisor"},
    )

    response = client.post(
        f"/examination-schedules/{created.json()['examination_schedule_id']}/confirm",
        headers={"X-Actor-Role": "student"},
    )

    assert response.status_code == 403
    app.dependency_overrides.clear()


def test_result_requires_confirmed_matching_board() -> None:
    record_store = FakeExaminationRecordStore()
    board_store = FakeExaminingBoardStore()
    board_store.save(
        {
            "examining_board_id": "board-other-student",
            "enrollment": "2026000099",
            "kind": "defense",
            "review_status": "confirmed",
        }
    )
    app.dependency_overrides[get_examination_record_store] = lambda: record_store
    app.dependency_overrides[get_examination_board_store] = lambda: board_store
    client = TestClient(app)

    response = client.post(
        "/students/2026000011/examinations/defense/result",
        json={
            "examining_board_id": "board-other-student",
            "scheduled_date": "2026-10-10",
            "result": "approved",
        },
        headers={"X-Actor-Role": "coordinator"},
    )

    assert response.status_code == 422
    assert "banca" in response.json()["detail"].lower()
    app.dependency_overrides.clear()


def test_student_cannot_confirm_examining_board() -> None:
    from api.examining_boards import get_examining_board_store

    store = FakeExaminingBoardStore()
    store.save(
        {
            "examining_board_id": "board-draft",
            "enrollment": "2026000012",
            "kind": "qualification",
            "review_status": "draft",
        }
    )
    app.dependency_overrides[get_examining_board_store] = lambda: store
    client = TestClient(app)

    response = client.post(
        "/examining-boards/board-draft/confirm",
        headers={"X-Actor-Role": "student"},
    )

    assert response.status_code == 403
    app.dependency_overrides.clear()
