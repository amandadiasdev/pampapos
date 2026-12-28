from fastapi import APIRouter, Depends, Header, HTTPException

from api.students import get_student_store
from data.students import StudentStore
from api.validation import get_validation_store
from data.validation import ActivityStore
from domain.dashboards import (
    build_student_dashboard,
    build_coordination_dashboard,
    collect_upcoming_deadline_alerts,
    ProfileDashboard,
)

router = APIRouter(tags=["Dashboards"])


def get_dashboard_student_store(
    store: StudentStore = Depends(get_student_store),
) -> StudentStore:
    """Provides the StudentStore as a dashboard-compatible alert store.

    The StudentStore already implements get(), list_all(), and list_milestones_for(),
    which is the full StudentAlertStore protocol required by the domain layer.

    Returns:
        store (StudentStore): Firestore-backed student store.
    """
    return store


def _require_coordination_role(actor_role: str) -> None:
    if actor_role not in {"coordination", "coordinator"}:
        raise HTTPException(
            status_code=403,
            detail="Acesso negado. Apenas coordenação pode acessar este dashboard.",
        )


@router.get("/dashboard/student/{student_id}", response_model=ProfileDashboard)
def get_student_dashboard(
    student_id: str,
    x_role: str = Header(default="student"),
    x_actor_id: str = Header(default=""),
    store: StudentStore = Depends(get_dashboard_student_store),
):
    """Retrieves the dashboard data for a student."""
    if x_role != "student" and x_role not in {"advisor", "coordination", "coordinator"}:
        raise HTTPException(status_code=403, detail="Acesso negado.")

    student = store.get(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Discente não encontrado.")

    regime = student.get("regime", "regular")
    return build_student_dashboard(student_id=student_id, regime=regime, store=store)


@router.get("/dashboard/advisor/{advisor_id}", response_model=ProfileDashboard)
def get_advisor_dashboard(
    advisor_id: str,
    x_role: str = Header(default="advisor"),
    x_actor_id: str = Header(default=""),
    store: StudentStore = Depends(get_dashboard_student_store),
):
    """Retrieves the dashboard data for an advisor.

    The advisor dashboard is owned by Rafaela's issue, but deadline alerts
    for the advisor's advisees are required here (Sprint 05 cross-cutting concern).
    """
    if x_role != "advisor" and x_role not in {"coordination", "coordinator"}:
        raise HTTPException(status_code=403, detail="Acesso negado.")

    alerts = collect_upcoming_deadline_alerts("advisor", advisor_id, store)
    return ProfileDashboard(
        profile="advisor",
        alerts=alerts,
        indicators={},
    )


@router.get("/dashboard/coordination", response_model=ProfileDashboard)
def get_coordination_dashboard(
    x_role: str = Header(default="coordination"),
    x_actor_id: str = Header(default=""),
    validation_store: ActivityStore = Depends(get_validation_store),
    store: StudentStore = Depends(get_dashboard_student_store),
):
    """Retrieves the dashboard data for coordination."""
    _require_coordination_role(x_role)

    pending_validations = len(validation_store.list_pending())

    return build_coordination_dashboard(
        program_id="default",
        store=store,
        pending_validations_count=pending_validations,
    )
