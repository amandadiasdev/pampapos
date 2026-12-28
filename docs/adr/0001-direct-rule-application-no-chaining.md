# Direct rule application, no chaining

The inference engine resolves each rule as a pure function over raw registered facts,
with no backtracking and no chaining: the conclusion of one rule never becomes a
condition of another inside the resolver. Inferences that depend on the result of
others (e.g., `academic_situation` using elapsed deadlines) receive those results as
external input, assembled by the caller of `engine/query.py`.

Chosen because it is the simplest approach (YAGNI), because it literally satisfies the
assignment statement constraint ("direct application, no backtracking"), and because it
keeps each rule independent and testable in isolation — a project requirement.

## Considered Options

- **Single-level forward chaining** (rejected): materialize conclusions as derived facts
  and re-run dependent rules. Adds evaluation order and complexity that the "no
  backtracking" constraint is meant to avoid.
