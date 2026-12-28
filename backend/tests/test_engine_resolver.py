"""Tests for direct rule application and the generic per-condition query interface."""

from engine.query import query
from engine.resolver import apply_rule, match_condition

ELIGIBILITY_RULE = (
    "activity_eligibility",
    ("eligible", "?activity"),
    [
        ("within_course_period", "?activity"),
        ("has_proof", "?activity"),
        ("type_of", "?activity", "?type"),
        ("type_active", "?type"),
        ("within_category_limit", "?activity"),
    ],
)

ELIGIBLE_FACTS = [
    ("within_course_period", "act-1"),
    ("has_proof", "act-1"),
    ("type_of", "act-1", "publication"),
    ("type_active", "publication"),
    ("within_category_limit", "act-1"),
]


def test_match_condition_finds_bindings_against_facts():
    bindings_found = match_condition(
        condition=("type_of", "?activity", "?type"), facts=ELIGIBLE_FACTS, bindings={}
    )
    assert {"?activity": "act-1", "?type": "publication"} in bindings_found


def test_match_condition_returns_empty_when_nothing_matches():
    assert match_condition(condition=("has_proof", "?activity"), facts=[], bindings={}) == []


def test_apply_rule_all_conditions_hold():
    result = apply_rule(rule=ELIGIBILITY_RULE, facts=ELIGIBLE_FACTS, params={"?activity": "act-1"})
    assert result.get("verdict") is True
    assert all(result.get("conditions").values())


def test_apply_rule_reports_exactly_which_condition_failed():
    facts_without_proof = [fact for fact in ELIGIBLE_FACTS if fact[0] != "has_proof"]
    result = apply_rule(rule=ELIGIBILITY_RULE, facts=facts_without_proof, params={"?activity": "act-1"})
    assert result.get("verdict") is False
    assert result.get("conditions").get("has_proof") is False
    assert result.get("conditions").get("within_course_period") is True


def test_comparator_condition_greater_or_equal():
    rule = ("enough_credits", ("enough", "?student"), [("credits_of", "?student", "?credits"), (">=", "?credits", 24)])
    result = apply_rule(rule=rule, facts=[("credits_of", "2026001", 30)], params={"?student": "2026001"})
    assert result.get("verdict") is True
    result = apply_rule(rule=rule, facts=[("credits_of", "2026001", 12)], params={"?student": "2026001"})
    assert result.get("verdict") is False


def test_query_resolves_a_goal_by_name_and_hides_engine_internals():
    result = query(
        goal="activity_eligibility",
        facts=ELIGIBLE_FACTS,
        rules=[ELIGIBILITY_RULE],
        params={"?activity": "act-1"},
    )
    assert result == {
        "verdict": True,
        "conditions": {
            "within_course_period": True,
            "has_proof": True,
            "type_of": True,
            "type_active": True,
            "within_category_limit": True,
        },
    }


def test_query_with_unknown_goal_raises_with_the_goal_name():
    try:
        query(goal="nonexistent_inference", facts=[], rules=[ELIGIBILITY_RULE], params={})
        raised = False
    except ValueError as error:
        raised = True
        assert "nonexistent_inference" in str(error)
    assert raised