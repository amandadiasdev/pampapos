"""Audit aspect: append-only trail of domain command attempts.

Join points: command methods of AspectWovenBase subclasses. Advice (after the
authorization decision, ADR 0011): append one entry recording who acted, which
operation, on which target, when, and the outcome ("ok" | "denied"). Denied
attempts are recorded too (the per-condition tests in issue #5 require it, a
deliberate divergence from ADR 0011). Weaving: the ``__init_subclass__`` chain
in ``weaving.py`` invokes ``record``. The aspect honours its call-time toggle
(ADR 0012): when disabled, nothing is recorded and the operation still runs.
"""

from datetime import datetime, timezone

from aspects import config

_audit_trail: list[dict[str, object]] = []


def record(actor: dict[str, object], operation: str, target: object, outcome: str) -> None:
    """Appends one audit entry for a command attempt, unless the aspect is disabled.

    Args:
        actor (dict[str, object]): Current actor as {"actor_id", "roles"}.
        operation (str): Command method name (e.g. "validate").
        target (object): The subject the command acted on (e.g. an activity id).
        outcome (str): "ok" when the operation ran, "denied" when authorization blocked it.

    Returns:
        None: The entry is appended in place, or skipped when audit is disabled.
    """
    if not config.is_enabled("audit"):
        return

    entry = {
        "actor_id": actor.get("actor_id"),
        "operation": operation,
        "target": target,
        "outcome": outcome,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    _audit_trail.append(entry)


def get_audit_trail() -> list[dict[str, object]]:
    """Returns the recorded audit entries.

    Returns:
        audit_entries (list[dict[str, object]]): A copy of the trail, oldest first.
    """
    audit_entries = list(_audit_trail)
    return audit_entries


def clear_audit_trail() -> None:
    """Empties the audit trail (test helper).

    Returns:
        None: The trail is cleared in place.
    """
    _audit_trail.clear()
