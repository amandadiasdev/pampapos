# Aspects are woven at the domain layer, not in the API routes

Aspects intercept the command operations of the domain (`domain/`), not the FastAPI
route handlers (`api/`). The API remains thin — it only translates HTTP. Any path that
executes the operation (route, test, script, internal call) passes through the aspect,
making it impossible to bypass authorization/auditing through a side door.

Weaving at the routes would leave domain operations "unlocked": a direct call to
`plan.create_task(...)` would run without authorization or auditing. Weaving at the
domain guarantees the interception point is at the place that matters (AOP-04: adding
an operation must not require rewriting authorization/auditing/history).

As a bonus: fact loading reads the repository directly, it is not a domain command
operation, so it does not trigger authorization/auditing — correct, because internal
reads for inference are not user actions.

## Considered Options

- **Weave at the API routes** (rejected): allows bypassing aspects through any call
  that does not pass through the HTTP controller (test, script, internal call).
