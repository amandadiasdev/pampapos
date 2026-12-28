# Advice stacking order around an operation

Advices stack around each command operation in this order, from outermost to
innermost:

```
AUTHORIZATION (before) — aborts early if denied
  HISTORY/AUDIT — captures the PREVIOUS state
    DEADLINE VALIDATION (before) — checks pre-conditions
      [ BUSINESS OPERATION ]
    DEADLINE VALIDATION (after) — recalculates deadline facts
  AUDIT — writes log (who/when/before→after)
  HISTORY — stores the previous version
  ALERTS (after) — fires notifications
```

Rationale: authorization is the outermost barrier (deny → abort before any
capture, side effect, or notification — cheaper and safer). The previous state is
captured before the operation and the new state after, because audit and history
need both sides. Alerts are the innermost in the "after" layer and fire only on
success.

Fixed decisions:

- **Denied attempts enter the audit log, not the change history.** Authorization aborts
  before the business operation, so there is no "new value" and no entity-history version.
  The audit aspect still records the denied attempt with `outcome="denied"`, because the
  implementation and tests treat attempted sensitive operations as auditable events.
- **Alerts on success only.** An operation that fails (exception) notifies
  nobody — it would be a lie to signal "progress recorded" if it was not.
