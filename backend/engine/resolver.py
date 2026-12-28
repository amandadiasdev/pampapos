"""Direct rule application for the PampaPós logic engine (ADR 0001, 0003, 0015).

A rule is declarative data — (name, head, [conditions]) — applied condition by
condition against an ephemeral fact base via unification. No backtracking and no
chaining: conclusions never feed other rules here. Built-in comparators ">=" and
"<=" compare bound values. The per-condition outcome is reported so callers see
which policy condition held (ADR 0014).
"""

from engine.terms import substitute, unify

_COMPARATORS = {">=", "<="}


def match_condition(condition: tuple, facts: list[tuple], bindings: dict[str, object]
) -> list[dict[str, object]]:
    """Finds every binding extension under which a condition holds against the facts.

    Args:
        condition (tuple): Body condition, possibly containing variables, or a
            comparator condition ((">=" | "<="), value_term, threshold_term).
        facts (list[tuple]): Ephemeral fact base for this query.
        bindings (dict[str, object]): Bindings accumulated so far.

    Returns:
        bindings_found (list[dict[str, object]]): One extended bindings dict per
            fact the condition unifies with; empty when none.
    """
    if condition[0] in _COMPARATORS:
        _, term1, term2 = condition
        val1 = substitute(term1, bindings)
        val2 = substitute(term2, bindings)
        if (condition[0] == ">=" and val1 >= val2) or (condition[0] == "<=" and val1 <= val2):
            return [dict(bindings)]
        return []

    bindings_found = []
    for fact in facts:
        extended = unify(condition, fact, bindings)
        if extended is not None:
            bindings_found.append(extended)
    return bindings_found


def apply_rule(rule: tuple, facts: list[tuple], params: dict[str, object]) -> dict[str, object]:
    """Applies one declarative rule directly to the facts, reporting per condition.

    Args:
        rule (tuple): Clause (name, head, body_conditions).
        facts (list[tuple]): Ephemeral fact base for this query.
        params (dict[str, object]): Initial bindings fixing the query subject
            (e.g. {"?activity": "act-1"}).

    Returns:
        rule_result (dict[str, object]): {"verdict": bool, "conditions": {name: bool}}
            where each condition is keyed by its predicate (first element).
    """
    body = rule[2]
    conditions_result = {}
    current_bindings = dict(params)
    verdict = True

    for condition in body:
        pred = condition[0]
        matches = match_condition(condition, facts, current_bindings)
        if matches:
            conditions_result[pred] = True
            current_bindings = matches[0]
        else:
            conditions_result[pred] = False
            verdict = False

    return {"verdict": verdict, "conditions": conditions_result}
