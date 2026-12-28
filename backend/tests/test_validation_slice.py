"""Tests for eligibility, scoring, and validation driven through the engine and aspects."""

import pytest

from tests.conftest import FakeValidationStore
from aspects.audit import clear_audit_trail, get_audit_trail
from aspects.context import set_current_actor
from knowledge.activity_rules import assemble_activity_facts
from domain.validation import ValidationCommands, check_eligibility, compute_score

PROGRAM_CONFIG = {
    "active_types": ["publication"],
    "scores_by_type": {"publication": 2.0},
    "score_bonus_by_qualis": {"A1": 2.0, "A2": 1.5, "A4": 1.0},
}

ELIGIBLE_ACTIVITY = {
    "activity_id": "act-1",
    "type": "publication",
    "year": 2026,
    "proof_path": "storage/proofs/paper.pdf",
    "assessments": {"qualis": "A4"},
    "count_in_category": 1,
}


def _coordination_commands(store: object) -> ValidationCommands:
    """Sets a coordination actor and returns a validation command bound to the store."""
    set_current_actor(actor_id="coord-1", roles=["coordination"])
    return ValidationCommands(store=store, program_config=PROGRAM_CONFIG)


def test_eligible_activity_passes_every_condition():
    result = check_eligibility(activity=ELIGIBLE_ACTIVITY, program_config=PROGRAM_CONFIG)
    assert result.get("verdict") is True
    assert all(result.get("conditions").values())


def test_activity_without_proof_fails_exactly_that_condition():
    activity = dict(ELIGIBLE_ACTIVITY, proof_path="")
    result = check_eligibility(activity=activity, program_config=PROGRAM_CONFIG)
    assert result.get("verdict") is False
    assert result.get("conditions").get("has_proof") is False
    assert result.get("conditions").get("type_active") is True


def test_activity_of_inactive_type_is_ineligible():
    activity = dict(ELIGIBLE_ACTIVITY, type="software")
    result = check_eligibility(activity=activity, program_config=PROGRAM_CONFIG)
    assert result.get("verdict") is False
    assert result.get("conditions").get("type_active") is False


def test_score_combines_type_score_and_relevance_bonus():
    score = compute_score(activity=ELIGIBLE_ACTIVITY, program_config=PROGRAM_CONFIG)
    assert score == 3.0


def test_facts_assembly_emits_has_proof_only_when_proof_exists():
    facts = assemble_activity_facts(activity=ELIGIBLE_ACTIVITY, program_config=PROGRAM_CONFIG)
    assert ("has_proof", "act-1") in facts
    facts = assemble_activity_facts(activity=dict(ELIGIBLE_ACTIVITY, proof_path=""), program_config=PROGRAM_CONFIG)
    assert ("has_proof", "act-1") not in facts


def test_accepting_an_eligible_activity_records_status_and_score():
    store = FakeValidationStore(activity=ELIGIBLE_ACTIVITY)
    _coordination_commands(store=store).validate(activity_id="act-1", decision="accepted")
    update = store.updates[0]
    assert update.get("status") == "accepted"
    assert update.get("score") == 3.0


def test_accepting_an_ineligible_activity_is_refused_with_the_failing_condition():
    store = FakeValidationStore(activity=dict(ELIGIBLE_ACTIVITY, proof_path=""))
    with pytest.raises(ValueError) as error:
        _coordination_commands(store=store).validate(activity_id="act-1", decision="accepted")
    assert "has_proof" in str(error.value)


def test_rejecting_skips_scoring():
    store = FakeValidationStore(activity=ELIGIBLE_ACTIVITY)
    _coordination_commands(store=store).validate(
        activity_id="act-1", decision="rejected", justification="Fora do escopo do programa."
    )
    update = store.updates[0]
    assert update.get("status") == "rejected"
    assert update.get("score") == 0.0


def test_rejecting_with_justification_records_the_reason():
    store = FakeValidationStore(activity=ELIGIBLE_ACTIVITY)
    _coordination_commands(store=store).validate(
        activity_id="act-1", decision="rejected", justification="Comprovante ilegível."
    )
    update = store.updates[0]
    assert update.get("status") == "rejected"
    assert update.get("justification") == "Comprovante ilegível."


def test_rejecting_without_justification_is_refused():
    store = FakeValidationStore(activity=ELIGIBLE_ACTIVITY)
    with pytest.raises(ValueError) as error:
        _coordination_commands(store=store).validate(activity_id="act-1", decision="rejected", justification="   ")
    assert "justification" in str(error.value)


def test_validation_audits_the_accept_decision():
    clear_audit_trail()
    store = FakeValidationStore(activity=ELIGIBLE_ACTIVITY)
    _coordination_commands(store=store).validate(activity_id="act-1", decision="accepted")
    trail = get_audit_trail()
    assert any(entry.get("operation") == "validate" and entry.get("outcome") == "ok" for entry in trail)


def test_pending_endpoint_lists_activities_with_eligibility_detail(validation_client):
    client = validation_client(activities=[dict(ELIGIBLE_ACTIVITY, status="pending")])
    response = client.get("/activities/pending")
    assert response.status_code == 200
    listed_activity = response.json()[0]
    assert listed_activity.get("activity_id") == "act-1"
    assert listed_activity.get("has_proof") is True
    assert listed_activity.get("eligibility").get("verdict") is True
    assert listed_activity.get("eligibility").get("conditions").get("has_proof") is True


def test_pending_endpoint_hides_ineligible_activities(validation_client):
    eligible = dict(ELIGIBLE_ACTIVITY, activity_id="act-1", status="pending")
    ineligible = dict(ELIGIBLE_ACTIVITY, activity_id="act-2", proof_path="", status="pending")
    client = validation_client(activities=[eligible, ineligible])

    response = client.get("/activities/pending")

    assert response.status_code == 200
    assert [activity.get("activity_id") for activity in response.json()] == ["act-1"]


def test_pending_endpoint_exposes_title_and_observation(validation_client):
    activity = dict(ELIGIBLE_ACTIVITY, status="pending", title="Estudo sobre grafos", observation="Submetido ao SBC.")
    client = validation_client(activities=[activity])
    response = client.get("/activities/pending")
    listed_activity = response.json()[0]
    assert listed_activity.get("title") == "Estudo sobre grafos"
    assert listed_activity.get("observation") == "Submetido ao SBC."


def test_validation_endpoint_accepts_an_eligible_activity(validation_client):
    client = validation_client(activities=[dict(ELIGIBLE_ACTIVITY, status="pending")])
    response = client.post("/activities/act-1/validation", json={"decision": "accepted"})
    assert response.status_code == 200
    body = response.json()
    assert body.get("status") == "accepted"
    assert body.get("score") == 3.0


def test_validation_endpoint_refuses_accepting_an_ineligible_activity_with_409(validation_client):
    client = validation_client(activities=[dict(ELIGIBLE_ACTIVITY, proof_path="", status="pending")])
    response = client.post("/activities/act-1/validation", json={"decision": "accepted"})
    assert response.status_code == 409
    assert "has_proof" in response.json().get("detail")


def test_validation_endpoint_records_a_rejection_with_zero_score(validation_client):
    client = validation_client(activities=[dict(ELIGIBLE_ACTIVITY, status="pending")])
    response = client.post(
        "/activities/act-1/validation",
        json={"decision": "rejected", "justification": "Comprovante inválido."},
    )
    assert response.status_code == 200
    body = response.json()
    assert body.get("status") == "rejected"
    assert body.get("score") == 0.0


def test_validation_endpoint_refuses_a_rejection_without_justification_with_409(validation_client):
    client = validation_client(activities=[dict(ELIGIBLE_ACTIVITY, status="pending")])
    response = client.post("/activities/act-1/validation", json={"decision": "rejected"})
    assert response.status_code == 409
    assert "justification" in response.json().get("detail")


def test_validation_endpoint_denies_a_student_role_with_403(validation_client):
    client = validation_client(activities=[dict(ELIGIBLE_ACTIVITY, status="pending")])
    response = client.post(
        "/activities/act-1/validation",
        json={"decision": "accepted"},
        headers={"X-Actor-Role": "student", "X-Actor-Id": "2026001"},
    )
    assert response.status_code == 403
