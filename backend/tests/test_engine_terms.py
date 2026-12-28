"""Tests for term representation, unification, and substitution in isolation."""

from engine.terms import is_variable, substitute, unify


def test_variable_is_a_string_starting_with_question_mark():
    assert is_variable("?activity") is True
    assert is_variable("act-1") is False
    assert is_variable(24) is False


def test_unify_identical_atoms_succeeds_with_unchanged_bindings():
    assert unify(term_a="publication", term_b="publication", bindings={}) == {}


def test_unify_different_atoms_fails():
    assert unify(term_a="publication", term_b="software", bindings={}) is None


def test_unify_variable_with_value_binds_it():
    assert unify(term_a="?type", term_b="publication", bindings={}) == {"?type": "publication"}


def test_unify_respects_an_existing_binding():
    bindings = {"?type": "publication"}
    assert unify(term_a="?type", term_b="publication", bindings=bindings) == {"?type": "publication"}
    assert unify(term_a="?type", term_b="software", bindings=bindings) is None


def test_unify_does_not_mutate_the_bindings_passed_in():
    bindings = {}
    unify(term_a="?type", term_b="publication", bindings=bindings)
    assert bindings == {}


def test_unify_condition_with_fact_binds_elementwise():
    condition = ("has_proof", "?activity")
    fact = ("has_proof", "act-1")
    assert unify(term_a=condition, term_b=fact, bindings={}) == {"?activity": "act-1"}


def test_unify_tuples_with_different_predicates_fails():
    assert unify(term_a=("has_proof", "?activity"), term_b=("type_active", "act-1"), bindings={}) is None


def test_unify_tuples_with_different_lengths_fails():
    assert unify(term_a=("a", "b"), term_b=("a", "b", "c"), bindings={}) is None


def test_unify_propagates_bindings_across_positions():
    condition = ("same", "?x", "?x")
    fact = ("same", "act-1", "act-2")
    assert unify(term_a=condition, term_b=fact, bindings={}) is None


def test_substitute_replaces_bound_variables_and_keeps_unbound_ones():
    condition = ("type_of", "?activity", "?type")
    bindings = {"?activity": "act-1"}
    assert substitute(term=condition, bindings=bindings) == ("type_of", "act-1", "?type")


def test_substitute_on_an_atom_returns_it_unchanged():
    assert substitute(term="publication", bindings={"?type": "x"}) == "publication"