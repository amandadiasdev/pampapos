from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from api.program_config import get_program_config
from data.checklists import ChecklistStore
from domain.integralization import build_checklist


class ChecklistItemResponse(BaseModel):
    """Serialized form of a single integralization requirement for the API response."""

    name: str
    label: str
    status: str


class ChecklistResponse(BaseModel):
    """API response for GET /students/{enrollment}/checklist."""

    student_id: str
    items: list[ChecklistItemResponse]


CHECKLIST_FIELDS = [
    "total_credits",
    "min_credits_from_courses",
    "credits_per_group",
    "proficiency_approved",
    "qualified",
    "teaching_internship_done",
    "progress_seminar_presented",
    "has_validated_activity",
    "defense_approved",
    "final_version_delivered",
    "max_deadline",
    "extension_granted",
]


router = APIRouter()


def get_checklist_store():
    """FastAPI dependency that provides a ChecklistStore instance.

    Declared as a standalone function so tests can override it via
    app.dependency_overrides without touching production code.

    Returns:
        store (ChecklistStore): Store instance bound to Firebase.
    """
    return ChecklistStore(use_firestore=True)


def _snapshot_checklist_data(student_data: dict) -> dict:
    """Builds a normalized checklist snapshot from student payload fields."""
    return {field: student_data.get(field) for field in CHECKLIST_FIELDS if field in student_data}


@router.get("/students/{enrollment}/checklist", response_model=ChecklistResponse)
def read_checklist(
    enrollment: str,
    store=Depends(get_checklist_store),
    program_config: dict[str, object] = Depends(get_program_config),
) -> ChecklistResponse:
    """Returns the integralization checklist for one student.

    Args:
        enrollment (str): The student's enrollment identifier (path parameter).
        store (ChecklistStore): Injected data store.

    Returns:
        response (ChecklistResponse): Student id and list of checklist items.

    Raises:
        HTTPException 404: When no student data is found for the enrollment.
    """
    student_data = store.get_student_data(enrollment)
    if not student_data:
        raise HTTPException(status_code=404, detail="Student not found")

    if hasattr(store, "save"):
        store.save(
            enrollment=enrollment,
            checklist_data=_snapshot_checklist_data(student_data=student_data),
        )

    checklist = build_checklist(student_data=student_data, program_config=program_config)
    items = [ChecklistItemResponse(name=item.name, label=item.label, status=item.status) for item in checklist.items]
    return ChecklistResponse(student_id=checklist.student_id, items=items)
