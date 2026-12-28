from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel
from typing import List

from domain.progress_update import (
    delete_progress_update,
    submit_progress_update,
    update_progress_update_text,
    review_progress_update,
    list_progress_updates_for_task,
    list_progress_updates_for_student,
    ProgressUpdate,
)
from data.progress_updates import ProgressUpdateStore

router = APIRouter()


def get_progress_update_store() -> ProgressUpdateStore:
    return ProgressUpdateStore()


class ProgressUpdateSubmitReq(BaseModel):
    student_id: str
    text: str


class ProgressUpdateReviewReq(BaseModel):
    review_status: str
    advisor_note: str


class ProgressUpdateTextReq(BaseModel):
    text: str


@router.post("/tasks/{task_id}/progress-updates", status_code=201)
def create_progress_update(task_id: str, payload: ProgressUpdateSubmitReq, store=Depends(get_progress_update_store)):
    try:
        return submit_progress_update(task_id, payload.student_id, payload.text, store)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/tasks/{task_id}/progress-updates")
def get_updates_for_task(task_id: str, store=Depends(get_progress_update_store)):
    return list_progress_updates_for_task(task_id, store)


@router.get("/students/{student_id}/progress-updates")
def get_updates_for_student(student_id: str, store=Depends(get_progress_update_store)):
    return list_progress_updates_for_student(student_id, store)


@router.patch("/progress-updates/{progress_update_id}/review")
def review_update(progress_update_id: str, payload: ProgressUpdateReviewReq, store=Depends(get_progress_update_store)):
    try:
        return review_progress_update(progress_update_id, payload.review_status, payload.advisor_note, store)
    except ValueError as e:
        if "não encontrado" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        raise HTTPException(status_code=422, detail=str(e))


@router.patch("/progress-updates/{progress_update_id}")
def update_progress_text(progress_update_id: str, payload: ProgressUpdateTextReq, store=Depends(get_progress_update_store)):
    try:
        return update_progress_update_text(progress_update_id, payload.text, store)
    except ValueError as e:
        if "não encontrado" in str(e).lower():
            raise HTTPException(status_code=404, detail=str(e))
        raise HTTPException(status_code=422, detail=str(e))


@router.delete("/progress-updates/{progress_update_id}", status_code=204)
def delete_update(progress_update_id: str, store=Depends(get_progress_update_store)):
    try:
        delete_progress_update(progress_update_id, store)
        return Response(status_code=204)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
