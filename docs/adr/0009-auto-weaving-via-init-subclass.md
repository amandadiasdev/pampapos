# Call aspects woven automatically via **init_subclass**

The four aspects that intercept operation calls (authorization, auditing, deadline
validation, alerts) are applied automatically: domain classes inherit from a base that,
in `__init_subclass__`, wraps all command methods with the aspect chain. Operations are
written clean; weaving happens on its own.

This truly satisfies AOP-04: a new operation is born covered simply by existing in the
class — no duplication, and no reliance on someone remembering to paste decorators.
Decorating by hand would make protection hostage to human discipline (forgetting
decorators = operation without authorization/auditing), which technically means
"rewriting authorization for every operation".

`__init_subclass__` was chosen over a metaclass for being simpler and sufficient: a
metaclass would only be justified if we needed to interfere with class creation itself
(YAGNI).

## Considered Options

- **Decorate each method by hand** (rejected): fragile (easy to forget), violates
  AOP-04.
- **Metaclass** (rejected): unnecessary complexity; `__init_subclass__` covers the
  case.
