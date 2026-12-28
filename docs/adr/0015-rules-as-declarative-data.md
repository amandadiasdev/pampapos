# Rule as declarative data, not a Python function

Each rule is represented as data — a clause `(name, head, [body conditions])`,
where each condition is a predicate over facts (including the built-in comparators
`>=`/`<=` from ADR-0003). The resolver walks the body matching each condition
against the fact base. The rule describes conditions; it does not execute a flow.

Why data and not a function:

1. **Declarativeness guaranteed, not promised.** There is no way to hide a policy
   if/else chain inside a datum — the form forces policy to be conditions + facts,
   eliminating at the root the anti-pattern the assignment statement most fears
   (LP-04/IG-05).
2. **The resolver reports conditions for free.** By applying the rule
   condition-by-condition (ADR-0001), the resolver knows which conditions held —
   exactly the per-condition structured result of ADR-0014.
3. **Trivial and independent toggle.** Each rule is a named datum in the rule base
   (separate from resolution, LP-05); enabling/disabling it means not loading the
   datum, without touching any other rule (LP-03).

The cost (an interpreter that matches conditions against facts) is not extra: it
is the resolver itself that the assignment statement requires building from scratch
(unification + substitution + application).

## Considered Options

- **Rule as a Python function** (rejected): imperative logic in disguise; opens
  the door to policy if/else chains inside the function — "declarative" becomes a
  promise, not a guarantee.
