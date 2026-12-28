# Engine is the sole owner of AT_RISK; deadline aspect only produces facts

The conclusion "at risk" (and every inferred situation) is decided exclusively by the
`academic_situation` rule in the engine. The deadline-validation aspect does NOT conclude
AT_RISK — it detects and supplies deadline facts ("task overdue", "qualification
approaching", "checklist incomplete near deadline"), which the rule consumes together
with credits and pending items. The aspect is the thermometer (measures); the engine is
the doctor (decides).

Resolves the join between LP-03c ("at risk" is an engine inference) and AOP-04d
(deadline aspect "feeds the at-risk marking"): "feeding" = supplying a fact, not
marking. Guarantees a single owner of the fact (no inconsistency) and zero duplication
of logic (AOP-04).

Derivation at query time (variant B2): when querying `academic_situation`, `query.py`
derives the deadline facts from the current dates. The definition of "what is overdue /
approaching" is extracted into a single pure function, called both by the aspect (on
write operations) and by fact loading (at query time), avoiding duplication. Always
fresh — a deadline that expired without any operation is still reflected.

## Considered Options

- **Aspect persists deadline facts (B1)** (rejected): deadline facts may go stale between
  operations; a deadline that expired without recent activity would not appear until the
  next write.
