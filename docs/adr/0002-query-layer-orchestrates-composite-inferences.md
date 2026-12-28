# Query layer orchestrates composite inferences

Inferences that depend on the result of others (e.g., `academic_situation`) are
orchestrated inside `engine/query.py`, not by the domain caller. The resolver remains
without chaining (see ADR-0001); `query.py`, one layer above the resolver, knows the
order: it computes the base inferences and passes the results as facts to the composite
rule.

Required by rule LP-05 of the assignment statement: "the rest of the system must query
the engine through a query interface, without knowing the internal details of
resolution". If the domain sequenced base→composite, it would depend on the engine's
internal inference graph — the opposite of what is required.
