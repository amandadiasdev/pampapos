"""Request-scoped current actor channel via contextvars (ADR 0007).

The current actor and her roles travel here, not in business-operation
signatures, so aspects (authorization, audit) can read them anywhere in the
call without polluting domain code. contextvars is native Python and safe with
FastAPI's async model, unlike threading.local.
"""

import contextvars

_current_actor: contextvars.ContextVar = contextvars.ContextVar(
    "current_actor", default={"actor_id": None, "roles": []}
)


def set_current_actor(actor_id: str, roles: list[str]) -> None:
    """Stores the acting person and her roles in the request context (ADR 0007).

    Args:
        actor_id (str): Identifier of the acting person (e.g. an Enrollment).
        roles (list[str]): Roles the person holds ("student", "coordination", ...).

    Returns:
        None: The actor is bound to the current context.
    """
    _current_actor.set({"actor_id": actor_id, "roles": list(roles)})


def get_current_actor() -> dict[str, object]:
    """Reads the acting person from the request context.

    Returns:
        current_actor (dict[str, object]): {"actor_id": str | None, "roles": list[str]}.
    """
    current_actor = _current_actor.get()
    return current_actor
