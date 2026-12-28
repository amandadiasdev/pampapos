"""API: FastAPI routers, one per resource.

Routers stay thin and delegate to ``domain``. Request and response bodies are
Pydantic models, separate from domain entities. Cross-cutting concerns live in
aspects, never in route handlers.
"""
