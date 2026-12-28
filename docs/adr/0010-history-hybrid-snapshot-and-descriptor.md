# Hybrid history: snapshot for entities, descriptor for policy attributes

The history/versioning aspect uses two mechanisms, each where it is the honest fit:

- **Snapshot via around-advice** (same auto-woven machinery from `__init_subclass__`)
  for **whole-entity** versions — work plan and checklist. Takes a photograph of the
  state before the operation: one coherent version per operation, even if the operation
  modifies several fields.
- **Descriptor** for **configurable policy attributes** — venue relevance level and the
  score/limits of a CreditableActivityType. Each write to those attributes is genuinely
  a version ("relevance dropped from high to medium on such date"); the join point is
  the attribute write. This is the example the assignment statement gives for history
  ("institutional rules change over time").

A descriptor is not used for work plan/checklist because it intercepts one attribute at
a time: an operation that changes 3 fields would produce 3 fragments, breaking the
semantics of "plan version" (which is the entire state at one instant). Snapshot
resolves this.

Auditing and history both capture the previous value but are not duplication: auditing
is an append-only log ("who changed what, when"); history is a recoverable version
chain ("the previous state, to compare or restore"). They may share a capture helper,
but their destination differs.

## Considered Options

- **Everything via snapshot** (rejected): simple, but does not demonstrate the
  descriptor, which the assignment statement lists (AOP-02).
- **Everything via descriptor** (rejected): fragments the work plan/checklist version
  into multiple writes per operation — incoherent version semantics.
