# Single generic query function with per-condition structured result

The engine is exposed through a single generic function `query(goal, **params)`,
where `goal` names the inference (`"defense_eligibility"`, `"academic_situation"`,
...). Adding an inference does not create a new public symbol — the goal is data,
not code. This literally satisfies "expose the engine through a single query
function" (LP-06) and keeps the rest of the system from depending on internals.

The return value is NOT a bare boolean. It is a structured result that exposes the
**per-condition breakdown**, not just the final verdict:

```
{
  "eligible": False,
  "conditions": {
    "minimum_credits": True,
    "proficiency": False,      # checklist marks this as "pending"
    "qualification": True,
    "validated_production": True,
    "plan_concluded": True
  }
}
```

Rationale: US-08 (checklist with fulfilled/pending/at-risk items) needs to know
WHICH condition failed. A boolean would force re-derivation or business logic on
the frontend (forbidden). With the breakdown, the checklist is a direct read of
the map. For `academic_situation`, the return includes the secondary states
(ADR-0006).

The per-condition breakdown is domain information (which policy applied), not
resolution detail (unification, substitution, application order) — those remain
hidden, respecting LP-06.

## Considered Options

- **One function per inference** (rejected): 5 public symbols, violates "single
  function" and couples callers to each inference name.
- **Boolean return** (rejected): forces re-derivation or business logic on the
  frontend to build the checklist.
