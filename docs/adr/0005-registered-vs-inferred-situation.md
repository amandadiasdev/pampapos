# Registered and inferred situation coexist; registered is never overwritten automatically

A Student has two situation fields over the same set of 7 states. The
**Registered Situation** is the administrative truth, changes only through a human
act, and may be out of date. The **Inferred Situation** is deduced by the engine from
the facts at query time, always fresh. The two may diverge, and the divergence is
first-class information — it is what gives value to US-09 (advisor prioritises
attention by seeing "officially regular, but inferred at risk").

The engine never overwrites the Registered Situation automatically. Human acts
(granting an extension, approving a defense, dismissing a student) are recorded as
**administrative facts**; the engine reads those facts and infers the state. The act
produces the fact, not the state — which keeps all 7 states inferable (requirement
from the assignment statement: "the same list applies to registered and inferred")
without falling back to if/else chains (LP-04).

## Considered Options

- **Inferred overwrites registered (inferred as cache)** (rejected): would make the
  registered field useless and would violate "keep them distinct"; it would eliminate
  the divergence, which is precisely the valuable signal.
