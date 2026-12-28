"""Per-aspect on/off configuration, checked at call time (ADR 0012).

Default: every aspect enabled. The toggle is read inside the woven wrapper on
every call, so flipping it never changes the class structure and needs no
restart. Disabling authorization is for development and tests only.
"""

_ASPECT_NAMES = ("authorization", "audit", "history", "alerts", "deadlines")

_enabled_by_aspect = {aspect_name: True for aspect_name in _ASPECT_NAMES}


def is_enabled(aspect_name: str) -> bool:
    """Checks whether an aspect is currently enabled.

    Args:
        aspect_name (str): Aspect key ("authorization", "audit", ...).

    Returns:
        aspect_is_enabled (bool): True when the aspect must run its advice.
    """
    aspect_is_enabled = _enabled_by_aspect.get(aspect_name, True)
    return aspect_is_enabled


def disable(aspect_name: str) -> None:
    """Disables one aspect at runtime, so its advice short-circuits.

    Args:
        aspect_name (str): Aspect key to turn off.

    Returns:
        None: The toggle is updated in place.
    """
    _enabled_by_aspect[aspect_name] = False


def enable_all() -> None:
    """Re-enables every known aspect (default state and test teardown helper).

    Returns:
        None: Every toggle is set back to enabled.
    """
    for aspect_name in _ASPECT_NAMES:
        _enabled_by_aspect[aspect_name] = True
