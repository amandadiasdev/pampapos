# Aspect toggle: checked at call time, per aspect, all aspects disableable

Each aspect can be enabled/disabled via `aspects/config.py`. The toggle is read
**at call time**: the method is always wrapped by weaving; inside the wrapper it
calls `config.enabled(<aspect>)` and short-circuits if off. This allows
enabling/disabling at runtime without restarting or recompiling, and keeps the
class structure identical regardless of configuration (easier to reason about).
The cost is one dictionary lookup per call — negligible.

Granularity: one global boolean **per aspect** (5 keys), not per operation
(AOP-05 refers to enabling/disabling "cross-cutting concerns", not individual
operations; YAGNI).

All aspects are disableable, **including authorization** (required by AOP-05;
useful for testing the domain in isolation from the aspects, which the assignment
statement hints at), with **default = all enabled** and a comment in `config.py`
stating that disabling authorization is for development/testing only.

## Considered Options

- **Read the toggle at weaving time** (rejected): would require a restart to
  change a toggle, and the class structure would vary with configuration.
- **Authorization non-disableable** (rejected): safer, but violates AOP-05, which
  requires all concerns to be configurable.
