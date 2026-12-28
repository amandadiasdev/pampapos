# Aggregation at load time, policy as facts

The inference engine does NOT implement arithmetic aggregation (sum/count). Mechanical
sums — total credits per CourseGroup, count per category — are computed in Python when
loading the fact base and asserted as facts (e.g., `credits_in_group(student, "basic", 18)`).
The engine gains only minimal built-in comparators (`>=`, `<=`, `==`).

Every program policy decision — thresholds (minimum credits per CourseGroup), weights
(venue relevance level), per-category limits, definition of which activities belong to
each group — is represented as a **configurable fact**, never as a literal in code. The
rule only compares an aggregated fact against a threshold fact.

The dividing line: summing what is already registered is bookkeeping (fine in Python);
a number whose change is a program decision is policy (must be a fact). Required by
LP-04/IG-05 ("changing policy = altering facts/rules, not code") and by the named
anti-pattern of not hardcoding venue relevance.

## Considered Options

- **(A) Purist engine with built-in aggregation** (rejected): resolver performs sums and
  counts over the fact base. More faithful to Prolog, but this is where from-scratch
  projects sink under complexity.
- **(B) Pure Python — Python computes everything, including comparisons against literal
  thresholds** (rejected): violates LP-04 and the venue-relevance anti-pattern.
