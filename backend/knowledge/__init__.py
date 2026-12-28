"""Knowledge base: facts and rules, separate from the engine mechanism.

``facts`` holds the fact base derived from registered data; ``rules`` holds
the program policies expressed as clauses. Both are consumed by the engine
but kept independent from its resolution internals.
"""
