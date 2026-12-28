from fastapi import APIRouter, Depends, status, HTTPException
from pydantic import BaseModel

from data.final_versions import FinalVersionStore
from domain.final_version import deliver_final_version


class FinalVersionIn(BaseModel):
    """Request body for POST /students/{enrollment}/final-version."""
    proof_path: str


router = APIRouter()


def get_final_version_store() -> FinalVersionStore:
    """Dependency that returns a Firestore-backed FinalVersionStore."""
    return FinalVersionStore(use_firestore=True)


@router.post("/students/{enrollment}/final-version", status_code=status.HTTP_201_CREATED)
def post_final_version(
    enrollment: str,
    body: FinalVersionIn,
    store: FinalVersionStore = Depends(get_final_version_store),
):
    """Registers FinalVersion delivery for the student."""
    try:
        return deliver_final_version(
            enrollment=enrollment,
            proof_path=body.proof_path,
            store=store,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/students/{enrollment}/final-version")
def get_final_version(
    enrollment: str,
    store: FinalVersionStore = Depends(get_final_version_store),
):
    """Returns the most recent FinalVersion for the student."""
    result = store.get_by_enrollment(enrollment)
    if not result:
        raise HTTPException(status_code=404, detail="Final version not found")
    return result
