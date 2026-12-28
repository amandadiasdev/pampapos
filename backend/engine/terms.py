"""Term representation, unification, and substitution for the PampaPós logic engine.

A term is a plain value, a tuple (predicate, arg, ...), or a variable — a string
starting with "?". Unification extends a bindings dict so two terms become equal;
substitution applies a bindings dict to a term. Built from scratch (no external
logic-programming library) per the project paradigm rules.
"""

from typing import Optional


def is_variable(term: object) -> bool:
    """Checks whether a term is a logic variable.

    Args:
        term (object): Term to inspect.

    Returns:
        is_logic_variable (bool): True when the term is a string starting with "?".
    """
    return isinstance(term, str) and term.startswith("?")


def substitute(term: object, bindings: dict[str, object]) -> object:
    """Applies bindings to a term, replacing every bound variable by its value.

    Args:
        term (object): Term to rewrite (atom, variable, or tuple of terms).
        bindings (dict[str, object]): Map from variable name to bound value.

    Returns:
        rewritten_term (object): Term with bound variables replaced; unbound variables kept.
    """
    if is_variable(term):
        if term in bindings:
            return substitute(bindings[term], bindings)
        return term
    if isinstance(term, tuple):
        return tuple(substitute(elem, bindings) for elem in term)
    return term


def unify(term_a: object, term_b: object, bindings: dict[str, object]) -> Optional[dict[str, object]]:
    """Unifies two terms under existing bindings, without mutating them.

    Args:
        term_a (object): First term (typically a rule condition with variables).
        term_b (object): Second term (typically a ground fact).
        bindings (dict[str, object]): Bindings accumulated so far.

    Returns:
        extended_bindings (Optional[dict[str, object]]): New bindings dict extending the
            input when unification succeeds; None when the terms cannot be made equal.
    """
    if bindings is None:
        return None

    term_a = substitute(term_a, bindings)
    term_b = substitute(term_b, bindings)

    if term_a == term_b:
        return dict(bindings)

    if is_variable(term_a):
        return {**bindings, term_a: term_b}

    if is_variable(term_b):
        return {**bindings, term_b: term_a}

    if isinstance(term_a, tuple) and isinstance(term_b, tuple):
        if len(term_a) != len(term_b):
            return None
        current = dict(bindings)
        for elem_a, elem_b in zip(term_a, term_b):
            current = unify(elem_a, elem_b, current)
            if current is None:
                return None
        return current

    return None
