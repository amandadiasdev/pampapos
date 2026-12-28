"""FastAPI router and schemas for Advisor registration.

Exposes endpoints to create and list advisors. The router handles HTTP shapes
and delegates registration rules to the domain layer.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from data.advisors import AdvisorStore
from domain.advisor import register_advisor

router = APIRouter(tags=["Advisors"])


def get_advisor_store() -> AdvisorStore:
    """Provides the advisor data-layer store.

    Args:
        None.

    Returns:
        store (AdvisorStore): Firestore-backed advisor store.
    """
    store = AdvisorStore()
    return store


class CreateAdvisorRequest(BaseModel):
    """Schema representing the request payload to register an advisor."""

    name: str
    email: str


class UpdateAdvisorRequest(BaseModel):
    """Schema representing the request payload to update an advisor."""

    name: str
    email: str


class AdvisorResponse(BaseModel):
    """Schema representing an advisor in API responses."""

    advisor_id: str
    name: str
    email: str


@router.post("/advisors", response_model=AdvisorResponse, status_code=201)
def create_advisor(
    body: CreateAdvisorRequest,
    store: AdvisorStore = Depends(get_advisor_store),
) -> dict:
    """Registers a new advisor.

    Args:
        body (CreateAdvisorRequest): Advisor name and email.
        store (AdvisorStore): Injected advisor data-layer store.

    Returns:
        advisor_data (dict): Saved advisor record.
    """
    try:
        advisor = register_advisor(name=body.name, email=body.email)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    advisor_data = store.save(
        {
            "advisor_id": advisor.advisor_id,
            "name": advisor.name,
            "email": advisor.email,
        }
    )
    return advisor_data


@router.get("/advisors", response_model=list[AdvisorResponse])
def list_advisors(store: AdvisorStore = Depends(get_advisor_store)) -> list[dict]:
    """Lists registered advisors.

    Args:
        store (AdvisorStore): Injected advisor data-layer store.

    Returns:
        advisors (list[dict]): Saved advisor records.
    """
    advisors = store.list_all()
    return advisors


@router.patch("/advisors/{advisor_id}", response_model=AdvisorResponse)
def update_advisor(
    advisor_id: str,
    body: UpdateAdvisorRequest,
    store: AdvisorStore = Depends(get_advisor_store),
) -> dict:
    """Updates an existing advisor.

    Args:
        advisor_id (str): Advisor identifier.
        body (UpdateAdvisorRequest): Advisor name and email.
        store (AdvisorStore): Injected advisor data-layer store.

    Returns:
        advisor_data (dict): Saved advisor record.
    """
    if not body.name.strip():
        raise HTTPException(status_code=422, detail="O nome do orientador não pode estar vazio.")
    if not body.email.strip():
        raise HTTPException(status_code=422, detail="O e-mail do orientador não pode estar vazio.")

    advisor_data = store.save(
        {
            "advisor_id": advisor_id,
            "name": body.name,
            "email": body.email,
        }
    )
    return advisor_data


from api.students import get_student_store, get_checklist_store
from data.students import StudentStore
from data.checklists import ChecklistStore


@router.get("/advisors/{advisor_id}/dashboard")
def get_advisor_dashboard(
    advisor_id: str,
    student_store: StudentStore = Depends(get_student_store),
    checklist_store: ChecklistStore = Depends(get_checklist_store),
):
    """Retrieves the advisor's dashboard."""
    from domain.advisor_dashboard import build_advisor_dashboard
    from api.students import _assemble_all_student_facts
    from domain.academic_summary import infer_academic_summary

    advisees = student_store.list_all(advisor_id=advisor_id)
    summaries = []

    for s in advisees:
        s_data = checklist_store.get_student_data(s["enrollment"])
        if s_data:
            facts = _assemble_all_student_facts(s["enrollment"], s_data, {})
            summary = infer_academic_summary(s_data, facts)
            summary_dict = {
                "student_id": summary.student_id,
                "name": s_data.get("name"),
                "registered_situation": summary.registered_situation,
                "inferred_situation": summary.inferred_situation,
                "secondary_states": summary.secondary_states,
                "priority": 0,
                "next_action_url": "",
                "reasons": [
                    {"code": r.code, "message": r.message, "target_url": r.target_url} for r in summary.reasons
                ],
            }
            summaries.append(summary_dict)

    dashboard = build_advisor_dashboard(advisor_id, summaries)
    return dashboard
