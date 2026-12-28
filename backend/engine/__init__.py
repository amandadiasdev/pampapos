"""Logic engine: terms, unification, substitution, and resolution.

Holds the inference mechanism only, built from scratch with no external
logic-programming library. The rest of the system reaches the engine
exclusively through ``engine.query``; no module depends on resolution
internals.
"""
