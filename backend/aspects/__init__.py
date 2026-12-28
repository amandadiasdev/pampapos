"""Aspects: cross-cutting concerns implemented with native Python only.

One module per aspect (authorization, auditing, change history, deadline
validation, alerts), woven into domain operations through decorators,
metaclasses, descriptors, ``__init_subclass__``, or ``inspect``. Each aspect
documents its join points, advices, and weaving mechanism. Aspect activation
is configurable without touching business logic.
"""
