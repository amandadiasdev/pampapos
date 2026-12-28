"""Domain: entities and business operations, free of cross-cutting code.

Academic decisions are resolved as queries to the logic engine, never as
if/else chains here. Cross-cutting concerns are applied through aspects, not
written inside operations. Persistence goes through the ``data`` interface,
never through the Firebase SDK directly.
"""
