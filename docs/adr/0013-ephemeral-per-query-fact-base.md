# Ephemeral per-query fact base

When an inference is queried (e.g. `query("academic_situation", student_x)`),
`query.py` loads only the data relevant to student X plus the program-level
configurable facts (thresholds, weights, precedence) from Firestore, assembles a
small ephemeral fact base, resolves the query, and discards the base. One
Firestore read per query.

There is no global fact base and no cache. Reasons:

1. **Consistent with ADR-0004** (derive deadline facts on the fly, always fresh):
   the ephemeral per-query base is the natural expression of that decision.
2. **Pure, stateless engine**: the fact base is the input to a query, assembled
   per call — no mutable global state, no cache invalidation.
3. **Testable in isolation** (the assignment statement hint "start with the engine
   in isolation"): in a test, the base is built from a dictionary and the engine
   runs without Firestore.

The volume of an academic system does not justify a cache (YAGNI).

## Considered Options

- **Global base loaded at boot** (rejected): grows stale, grows with all students,
  becomes mutable global state with difficult invalidation (worse with multiple
  instances).
- **Hybrid with cache + TTL** (rejected): premature optimisation, no evidence of
  a bottleneck.
