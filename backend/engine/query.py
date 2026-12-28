"""Single generic query interface to the logic engine (ADR 0002, 0014).

The rest of the system consults the engine only through query(); resolution
internals (unification, substitution, rule application order) stay hidden.
Composite inferences are orchestrated here, never by callers.
"""

from engine.resolver import apply_rule


def query(goal: str, facts: list[tuple], rules: list[tuple], params: dict[str, object]) -> dict[str, object]:
    """Resolves a named inference and returns the structured per-condition result.

    Args:
        goal (str): Inference name matching a rule name (e.g. "activity_eligibility").
        facts (list[tuple]): Ephemeral fact base assembled by the caller layer.
        rules (list[tuple]): Rule base in effect for this query.
        params (dict[str, object]): Initial bindings fixing the query subject.

    Returns:
        query_result (dict[str, object]): {"verdict": bool, "conditions": {name: bool}}.
    """
    if goal == "academic_summary":
        results = {}
        for rule in rules:
            if rule[0].startswith("marker_"):
                res = apply_rule(rule, facts, params)
                if res["verdict"]:
                    results[rule[0]] = True
        return {"verdict": True, "conditions": results}

    for rule in rules:
        if rule[0] == goal:
            return apply_rule(rule, facts, params)

    raise ValueError(f"No rule found for goal: {goal!r}")
