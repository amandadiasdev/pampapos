"""Tests for the milestones slice: rules, domain/store, API, and alerts aspect."""

import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI

from aspects import config
from aspects.alerts import get_alerts, clear_alerts
from aspects.context import set_current_actor
from knowledge.milestone_rules import MILESTONE_RULES, assemble_milestone_facts
from engine.query import query
from domain.milestones import record_milestone
from data.milestones import MilestoneStore
from api.milestones import get_milestone_store, router

ALL_APPROVED_MILESTONES = [
    {"kind": "qualification", "status": "approved"},
    {"kind": "progress_seminar", "status": "approved"},
    {"kind": "teaching_internship", "status": "approved"},
    {"kind": "proficiency", "status": "approved"},
]

STUDENT_ID = "2026001"


def _make_app(store: MilestoneStore) -> TestClient:
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_milestone_store] = lambda: store
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_aspect_state():
    config.enable_all()
    clear_alerts()
    yield
    config.enable_all()
    clear_alerts()


def test_milestones_met_when_all_approved():
    facts = assemble_milestone_facts(student_id=STUDENT_ID, milestones=ALL_APPROVED_MILESTONES)
    result = query(
        goal="milestones_met",
        facts=facts,
        rules=MILESTONE_RULES,
        params={"?student": STUDENT_ID},
    )
    assert result.get("verdict") is True
    assert all(result.get("conditions").values())


def test_teaching_internship_waived_still_satisfies_internship_done():
    milestones = [
        {"kind": "qualification", "status": "approved"},
        {"kind": "progress_seminar", "status": "approved"},
        {"kind": "teaching_internship", "status": "waived"},
        {"kind": "proficiency", "status": "approved"},
    ]
    facts = assemble_milestone_facts(student_id=STUDENT_ID, milestones=milestones)
    result = query(
        goal="milestones_met",
        facts=facts,
        rules=MILESTONE_RULES,
        params={"?student": STUDENT_ID},
    )
    assert result.get("verdict") is True
    assert result.get("conditions").get("internship_done") is True


def test_pending_proficiency_blocks_milestones_met():
    milestones = [
        {"kind": "qualification", "status": "approved"},
        {"kind": "progress_seminar", "status": "approved"},
        {"kind": "teaching_internship", "status": "approved"},
        {"kind": "proficiency", "status": "pending"},
    ]
    facts = assemble_milestone_facts(student_id=STUDENT_ID, milestones=milestones)
    result = query(
        goal="milestones_met",
        facts=facts,
        rules=MILESTONE_RULES,
        params={"?student": STUDENT_ID},
    )
    assert result.get("verdict") is False
    assert result.get("conditions").get("proficiency_approved") is False


def test_facts_assembly_does_not_emit_internship_done_for_pending():
    milestones = [{"kind": "teaching_internship", "status": "pending"}]
    facts = assemble_milestone_facts(student_id=STUDENT_ID, milestones=milestones)
    assert ("internship_done", STUDENT_ID) not in facts


def test_facts_assembly_emits_internship_done_for_waived():
    milestones = [{"kind": "teaching_internship", "status": "waived"}]
    facts = assemble_milestone_facts(student_id=STUDENT_ID, milestones=milestones)
    assert ("internship_done", STUDENT_ID) in facts


def test_record_milestone_persists_to_store():
    store = MilestoneStore()
    record_milestone(
        enrollment=STUDENT_ID,
        kind="qualification",
        status="approved",
        store=store,
    )
    saved = store.list_by_enrollment(enrollment=STUDENT_ID)
    assert len(saved) == 1
    assert saved[0].get("kind") == "qualification"
    assert saved[0].get("status") == "approved"


def test_list_by_enrollment_returns_only_that_student():
    store = MilestoneStore()
    record_milestone(enrollment=STUDENT_ID, kind="proficiency", status="approved", store=store)
    record_milestone(enrollment="9999999", kind="proficiency", status="approved", store=store)
    assert len(store.list_by_enrollment(enrollment=STUDENT_ID)) == 1


def test_post_milestone_returns_201_and_persists():
    store = MilestoneStore()
    client = _make_app(store=store)
    response = client.post(
        f"/students/{STUDENT_ID}/milestones",
        json={"kind": "qualification", "status": "approved"},
    )
    assert response.status_code == 201
    assert len(store.list_by_enrollment(enrollment=STUDENT_ID)) == 1


def test_post_milestone_invalid_kind_returns_422():
    store = MilestoneStore()
    client = _make_app(store=store)
    response = client.post(
        f"/students/{STUDENT_ID}/milestones",
        json={"kind": "invalid_kind", "status": "approved"},
    )
    assert response.status_code == 422


def test_get_milestones_returns_registered_entries():
    store = MilestoneStore()
    store.save(milestone={"enrollment": STUDENT_ID, "kind": "proficiency", "status": "pending"})
    client = _make_app(store=store)
    response = client.get(f"/students/{STUDENT_ID}/milestones")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0].get("kind") == "proficiency"


def test_registering_milestone_with_pending_siblings_generates_alert():
    set_current_actor(actor_id="2026001", roles=["student"])
    store = MilestoneStore()
    record_milestone(
        enrollment=STUDENT_ID,
        kind="qualification",
        status="approved",
        store=store,
    )
    alerts = get_alerts()
    assert len(alerts) >= 1
    assert any(a.get("enrollment") == STUDENT_ID for a in alerts)


def test_registering_all_milestones_approved_generates_no_pending_alert():
    set_current_actor(actor_id="2026001", roles=["student"])
    store = MilestoneStore()
    for milestone in ALL_APPROVED_MILESTONES:
        record_milestone(
            enrollment=STUDENT_ID,
            kind=milestone.get("kind"),
            status=milestone.get("status"),
            store=store,
        )
    alerts = get_alerts()
    pending_alerts = [a for a in alerts if a.get("has_pending_milestones") is True]
    assert len(pending_alerts) == 0


def test_disabled_alerts_aspect_does_not_produce_alerts():
    set_current_actor(actor_id="2026001", roles=["student"])
    config.disable("alerts")
    store = MilestoneStore()
    record_milestone(
        enrollment=STUDENT_ID,
        kind="qualification",
        status="approved",
        store=store,
    )
    assert get_alerts() == []
