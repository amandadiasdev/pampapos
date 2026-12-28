"""Authorization aspect: role-based access to domain command methods.

Join points: command methods of AspectWovenBase subclasses marked with
``@requires_role``. Advice (before, ADR 0011): deny when the current actor does
not hold the required Role, aborting before the operation runs or any side
effect happens. Weaving: the ``__init_subclass__`` chain in ``weaving.py``
invokes ``check`` as the outermost advice. The aspect honours its call-time
toggle (ADR 0012); disabling it is for development and tests only.
"""

from aspects import config


class AuthorizationError(Exception):
    """Raised when the current actor lacks the role an operation requires."""


def requires_role(role: str):
    """Marks a command method with the Role it requires; enforcement is woven later.

    Args:
        role (str): Role the caller must hold ("coordination", "advisor", ...).

    Returns:
        mark (callable): Decorator that tags the method and returns it unchanged.
    """

    def mark(method: object) -> object:
        method._required_role = role
        return method

    return mark


def check(method: object, actor: dict[str, object]) -> None:
    """Denies the call when the actor lacks the method's required role (the before-advice).

    Args:
        method (object): The original command method, possibly tagged by requires_role.
        actor (dict[str, object]): Current actor as {"actor_id", "roles"}.

    Returns:
        None: Returns silently when authorized or when the aspect is disabled.
    """
    if not config.is_enabled("authorization"):
        return

    required_role = getattr(method, "_required_role", None)
    if required_role is None:
        return

    actor_roles = actor.get("roles", [])
    if required_role not in actor_roles:
        actor_id = actor.get("actor_id")
        raise AuthorizationError(f"Actor {actor_id!r} lacks required role {required_role!r} for {method.__name__!r}.")
