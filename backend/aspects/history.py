"""History aspect: records entity versions and changes (ADR 0010).

Join points: domain operations (like change_situation) decorated with @track_history.
Advice (around): captures the entity's situation before the call, runs the operation,
and, if enabled and changed, appends a version entry to the history trail.
Weaving: manually woven using the @track_history decorator on specific domain functions.
"""

import functools
from aspects import config

_history_trail: list[dict[str, object]] = []


def records_history(func):
    """Decorator that tracks situation changes on a Student entity.

    Args:
        func (callable): The domain function/method being decorated (e.g. change_situation).

    Returns:
        wrapper (callable): The wrapped function.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Resolving the Student entity from positional or keyword arguments
        student = None
        if args:
            student = args[0]
        else:
            student = kwargs.get("student")

        previous_situation = student.situation if student else None

        # Execute the business operation
        result = func(*args, **kwargs)

        # Record changes only if the history aspect is enabled and situation changed
        if config.is_enabled("history") and student:
            current_situation = student.situation
            if previous_situation != current_situation:
                _history_trail.append(
                    {
                        "enrollment": student.enrollment,
                        "previous": previous_situation,
                        "new": current_situation,
                    }
                )
        return result

    return wrapper


def get_history() -> list[dict[str, object]]:
    """Returns the recorded history entries.

    Returns:
        history_entries (list[dict[str, object]]): A copy of the history log.
    """
    history_entries = list(_history_trail)
    return history_entries


def clear_history() -> None:
    """Empties the history log (test helper).

    Returns:
        None: The trail is cleared in place.
    """
    _history_trail.clear()