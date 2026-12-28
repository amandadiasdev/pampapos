# contextvars at the boundary as the aspect runtime context channel

The current user and role reach the aspects (authorization, auditing) via
`contextvars` (stdlib, PEP 567). A FastAPI dependency, at the API boundary, reads the
token, resolves the user/role, and sets the context variable. Aspects read that
variable; business logic never receives `current_user` in its signature.

This keeps business logic free of cross-cutting concerns (constraint 3 / IG-04):
authorization is relation-based ("an advisor may only modify plans of their own
advisees") and needs the current user, but the operation
(`submit_progress(task_id, text)`) does not carry it.

`contextvars` is safe with async — FastAPI's model — and is a native Python feature,
satisfying the requirement that aspects use only native Python (AOP-02).

## Considered Options

- **Pass `current_user` in every operation** (rejected): pollutes all signatures with
  cross-cutting data — violates constraint 3.
- **`threading.local`** (rejected): breaks with async; FastAPI runs coroutines that
  switch threads, causing thread-local values to leak or vanish between requests.
