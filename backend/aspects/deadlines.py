"""Deadlines aspect for PampaPós.

Join point: the conclude_program command in domain/integralization.py.
Advice (before): checks whether the student's max_deadline has passed without
  a granted DeadlineExtension. If the deadline is exceeded and no extension
  was granted, raises DeadlineError, preventing the command from running.
Weaving: plain Python decorator (@enforces_deadline) applied directly to
  conclude_program by the function's owner. Activation is conditional on
  aspects.config.is_enabled("deadlines"), so disabling the concern leaves
  the business logic intact without touching it.
"""

import functools
from datetime import date
from aspects import config

class DeadlineError(Exception):
    """Raised when a student's integralization deadline has passed without a granted extension."""


def enforces_deadline(func):
    """Decorator that blocks conclude_program when the student is past their deadline.

    Reads max_deadline and extension_granted from the first keyword argument
    student_data. When aspects.config.is_enabled("deadlines") is False, the
    check is skipped entirely.

    Args:
        func: The function to wrap (expected signature: func(student_data, ...)).

    Returns:
        wrapper: Wrapped function that enforces the deadline before delegating.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Allow passing student_data as positional or keyword argument
        student_data = kwargs.get("student_data")
        if student_data is None and args:
            student_data = args[0]
            
        if config.is_enabled("deadlines") and student_data:
            deadline = student_data.get("max_deadline")
            extension = student_data.get("extension_granted", False)
            if deadline and date.today() > deadline and not extension:
                raise DeadlineError("Prazo máximo ultrapassado e sem extensão concedida.")
        return func(*args, **kwargs)
    return wrapper