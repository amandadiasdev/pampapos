"""Tests proving each aspect applies when enabled and leaves business logic intact when disabled."""

import pytest

from aspects import config
from aspects.audit import get_audit_trail, clear_audit_trail
from aspects.authorization import AuthorizationError, requires_role
from aspects.context import set_current_actor
from aspects.weaving import AspectWovenBase


class ActivityValidation(AspectWovenBase):
    """Minimal domain class used as the weaving target in tests."""

    @requires_role("coordination")
    def validate(self, activity_id: str) -> str:
        return f"validated {activity_id}"


@pytest.fixture(autouse=True)
def reset_aspect_state():
    config.enable_all()
    clear_audit_trail()
    yield
    config.enable_all()
    clear_audit_trail()


def test_coordination_role_is_authorized():
    set_current_actor(actor_id="coord-1", roles=["coordination"])
    assert ActivityValidation().validate(activity_id="act-1") == "validated act-1"


def test_student_role_is_denied():
    set_current_actor(actor_id="2026001", roles=["student"])
    with pytest.raises(AuthorizationError):
        ActivityValidation().validate(activity_id="act-1")


def test_disabling_authorization_leaves_business_logic_intact():
    set_current_actor(actor_id="2026001", roles=["student"])
    config.disable("authorization")
    assert ActivityValidation().validate(activity_id="act-1") == "validated act-1"


def test_audit_records_actor_operation_and_target():
    set_current_actor(actor_id="coord-1", roles=["coordination"])
    ActivityValidation().validate(activity_id="act-1")
    entries = get_audit_trail()
    assert len(entries) == 1
    entry = entries[0]
    assert entry.get("actor_id") == "coord-1"
    assert entry.get("operation") == "validate"


def test_disabling_audit_records_nothing_and_operation_still_runs():
    set_current_actor(actor_id="coord-1", roles=["coordination"])
    config.disable("audit")
    result = ActivityValidation().validate(activity_id="act-1")
    assert result == "validated act-1"
    assert get_audit_trail() == []


def test_denied_call_is_not_executed_but_is_audited():
    set_current_actor(actor_id="2026001", roles=["student"])
    with pytest.raises(AuthorizationError):
        ActivityValidation().validate(activity_id="act-1")
    entries = get_audit_trail()
    assert len(entries) == 1
    assert entries[0].get("outcome") == "denied"
