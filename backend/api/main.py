"""FastAPI application entrypoint (integration seam, issue #8).

Registers the sprint-01 routers: production/venue registration (#4) and
coordination validation (#7). The validation router weaves authorization and
audit aspects on its domain command; the production router persists through the
Firestore data layer. Run with: ``uv run uvicorn api.main:app --reload``.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.productions import router as productions_router
from api.validation import router as validation_router
from api.advisors import router as advisors_router
from api.students import router as students_router
from api.work_plans import router as work_plans_router
from api.credits import router as credits_router
from api.milestones import router as milestones_router
from api.defense import router as defense_router
from api.integralization import router as integralization_router
from api.program_config import router as program_config_router
from api.examining_boards import router as examining_boards_router
from api.defense_records import router as defense_records_router
from api.final_versions import router as final_versions_router
from api.deadline_extensions import router as deadline_extensions_router
from api.enrollment_locks import router as enrollment_locks_router
from api.leaves import router as leaves_router
from api.progress_updates import router as progress_updates_router
from api.examinations import router as examinations_router
from api.requirements import router as requirements_router
from api.work_plan_templates import router as work_plan_templates_router
from api.dashboards import router as dashboards_router
from api.data_transfer import router as data_transfer_router
# Allowing the Vite dev frontend to call the API from the browser (front-back integration).
FRONTEND_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"]

app = FastAPI(title="PampaPós API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(students_router)
app.include_router(advisors_router)
app.include_router(work_plans_router)
app.include_router(credits_router)
app.include_router(milestones_router)
app.include_router(defense_router)
app.include_router(integralization_router)
app.include_router(program_config_router)
app.include_router(productions_router)
app.include_router(validation_router)
app.include_router(examining_boards_router)
app.include_router(defense_records_router)
app.include_router(final_versions_router)
app.include_router(deadline_extensions_router)
app.include_router(enrollment_locks_router)
app.include_router(leaves_router)
app.include_router(progress_updates_router)
app.include_router(requirements_router)
app.include_router(work_plan_templates_router)
app.include_router(examinations_router)
app.include_router(dashboards_router)
app.include_router(data_transfer_router)
