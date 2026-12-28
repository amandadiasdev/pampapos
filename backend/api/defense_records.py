from fastapi import APIRouter, Depends, status, HTTPException
from pydantic import BaseModel
from typing import Literal

from data.defense_records import DefenseRecordStore
from domain.defense_record import record_defense_result


class DefenseRecordIn(BaseModel):
    """Request body for POST /students/{enrollment}/defense-records."""
    examining_board_id: str
    scheduled_date: str
    result: Literal["approved", "not_approved"]


router = APIRouter()


def get_defense_record_store() -> DefenseRecordStore:
    """Dependency that returns a Firestore-backed DefenseRecordStore."""
    return DefenseRecordStore(use_firestore=True)


@router.post("/students/{enrollment}/defense-records", status_code=status.HTTP_201_CREATED)
def post_defense_record(
    enrollment: str,
    body: DefenseRecordIn,
    store: DefenseRecordStore = Depends(get_defense_record_store),
):
    """Records the Defense result for the student."""
    try:
        return record_defense_result(
            enrollment=enrollment,
            examining_board_id=body.examining_board_id,
            scheduled_date=body.scheduled_date,
            result=body.result,
            store=store,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/students/{enrollment}/defense-records")
def get_defense_records(
    enrollment: str,
    store: DefenseRecordStore = Depends(get_defense_record_store),
):
    """Returns all Defense records registered for the student."""
    return store.list_by_enrollment(enrollment)
