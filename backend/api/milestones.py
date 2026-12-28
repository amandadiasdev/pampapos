from typing import Literal
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from data.milestones import MilestoneStore
from domain.milestones import record_milestone


class MilestoneIn(BaseModel):
    """Request body for POST /students/{enrollment}/milestones."""

    kind: Literal["qualification", "progress_seminar", "teaching_internship", "proficiency"]
    status: Literal["approved", "pending", "waived"]


router = APIRouter()


def get_milestone_store() -> MilestoneStore:
    """Dependency that returns a Firestore-backed MilestoneStore."""
    return MilestoneStore(use_firestore=True)


@router.post("/students/{enrollment}/milestones", status_code=status.HTTP_201_CREATED)
def post_milestone(
    enrollment: str,
    body: MilestoneIn,
    store: MilestoneStore = Depends(get_milestone_store),
):
    """Registers a milestone for the student identified by enrollment."""
    return record_milestone(enrollment=enrollment, kind=body.kind, status=body.status, store=store)


@router.get("/students/{enrollment}/milestones")
def get_milestones(
    enrollment: str,
    store: MilestoneStore = Depends(get_milestone_store),
):
    """Returns all milestones registered for the student."""
    return store.list_by_enrollment(enrollment)
