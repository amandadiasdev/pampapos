"""Alerts aspect for the PampaPós milestones domain.
Join points:
    record_milestone in domain/milestones.py, after the milestone is persisted.
Advices:
    After-advice: queries the current milestone state for the enrolled student...
"""

from functools import wraps
from typing import Callable
from aspects import config
from knowledge.milestone_rules import MILESTONE_RULES, assemble_milestone_facts
from engine.query import query

_alerts_store = {}


def emits_alerts(fn: Callable) -> Callable:
    """Decorator that appends a pending-milestones alert after the wrapped call."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)

        if not config.is_enabled("alerts"):
            return result

        enrollment = kwargs.get("enrollment")
        store = kwargs.get("store")

        milestones = store.list_by_enrollment(enrollment)
        facts = assemble_milestone_facts(enrollment, milestones)

        engine_result = query(
            goal="milestones_met",
            facts=facts,
            rules=MILESTONE_RULES,
            params={"?student": enrollment},
        )

        verdict = engine_result.get("verdict", False)

        _alerts_store[enrollment] = {"enrollment": enrollment, "has_pending_milestones": not verdict}

        return result

    return wrapper


def get_alerts() -> list[dict]:
    """Returns all alerts accumulated in this session."""
    return list(_alerts_store.values())


def clear_alerts() -> None:
    """Clears the in-memory alert list."""
    _alerts_store.clear()
