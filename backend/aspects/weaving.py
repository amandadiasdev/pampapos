"""Auto-weaving base that wraps domain command methods with the aspect chain (ADR 0009, 0011).

Join points: every public method of a subclass is a command operation. Weaving:
``__init_subclass__`` runs when a domain class inherits this base and replaces
each command method with a wrapper, so a new operation is born covered just by
existing in the class (no hand-pasted decorators). Advice chain order (ADR 0011):
authorization runs first and aborts the call when it denies; audit then records
the attempt's outcome; in between, the business operation runs only when
authorized. Each aspect short-circuits on its own toggle (ADR 0012).
"""

import functools

from aspects import audit, authorization
from aspects.context import get_current_actor


def _first_argument(args: tuple, kwargs: dict) -> object:
    """Picks the command's first business argument as the audit target.

    Args:
        args (tuple): Positional arguments passed to the command (after self).
        kwargs (dict): Keyword arguments passed to the command.

    Returns:
        target (object): The first positional value, else the first keyword value, else None.
    """
    if args:
        return args[0]
    if kwargs:
        return next(iter(kwargs.values()))
    return None


def _weave_command(method: object) -> object:
    """Wraps one command method with the authorization-then-audit advice chain.

    Args:
        method (object): The original command method defined on the subclass.

    Returns:
        woven_command (object): The wrapper enforcing the aspects around the method.
    """

    @functools.wraps(method)
    def woven_command(self: object, *args: object, **kwargs: object) -> object:
        actor = get_current_actor()
        operation = method.__name__
        target = _first_argument(args=args, kwargs=kwargs)

        try:
            authorization.check(method=method, actor=actor)
        except authorization.AuthorizationError:
            audit.record(actor=actor, operation=operation, target=target, outcome="denied")
            raise

        result = method(self, *args, **kwargs)
        audit.record(actor=actor, operation=operation, target=target, outcome="ok")
        return result

    return woven_command


class AspectWovenBase:
    """Base class that auto-weaves the aspect chain around command methods (ADR 0009, 0011).

    Subclassing is the join point: __init_subclass__ wraps every public method so
    each call runs authorization, then audit, then the operation, each advice
    short-circuiting when its aspect is disabled (ADR 0012).
    """

    def __init_subclass__(cls, **kwargs) -> None:
        """Wraps the subclass's command methods with the advice chain.

        Args:
            cls (type): The subclass being defined.
            **kwargs: Forwarded to the standard __init_subclass__ hook.

        Returns:
            None: Each public method of cls is replaced by its woven version.
        """
        super().__init_subclass__(**kwargs)
        for attribute_name, attribute_value in list(vars(cls).items()):
            is_command_method = callable(attribute_value) and not attribute_name.startswith("_")
            if is_command_method:
                setattr(cls, attribute_name, _weave_command(method=attribute_value))
