# Situation precedence is a configurable fact; AT_RISK shadows milestones; engine returns secondary states

The `academic_situation` rule infers ALL applicable states for a Student and selects
one as the `inferred_situation` (singular, as the assignment statement requires). The
selection follows a precedence order represented as a **configurable fact** (ordered
list), not as a fixed order in code — changing the priority is program policy and
should mean editing a fact, not rewriting a rule (LP-04, consistent with ADR-0003).

Adopted order:

```
DISMISSED < COMPLETED < AT_RISK < IN_DEFENSE < QUALIFIED < EXTENDED < REGULAR
```

Principle that fixes the order: **risk is an alert that no context may silence; a
reached milestone is information that must not disappear.** Therefore AT_RISK shadows
milestones in the primary label (serving US-09 — advisor prioritises attention), but
the engine also returns the **secondary states** detected, so `QUALIFIED`/`IN_DEFENSE`
remain visible without being the label:

```
inferred_situation: AT_RISK
secondary_states: [QUALIFIED]
```

Terminal states (DISMISSED, COMPLETED) rank above AT_RISK, but without conflict: a
concluded or dismissed Student does not satisfy the risk facts, so AT_RISK is not
inferred for them anyway.

## Considered Options

- **Reached milestones (QUALIFIED/IN_DEFENSE) beat risk** (rejected): would hide the
  alert from exactly the student who needs attention; contradicts US-09.
- **Precedence as fixed order in code** (rejected): changing priority would require
  rewriting the rule — violates LP-04.
