import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

VALID_REVIEW_STATUSES = {"pending_review", "reviewed", "changes_requested"}


@dataclass
class ProgressUpdate:
    progress_update_id: str
    task_id: str
    student_id: str
    text: str
    submitted_at: str
    review_status: str
    advisor_note: str
    reviewed_at: str | None


def submit_progress_update(task_id: str, student_id: str, text: str, store: object) -> ProgressUpdate:
    """Registers a Student progress update for a Task."""
    if not text or not text.strip():
        raise ValueError("O texto da atualização não pode estar vazio.")

    progress_update = ProgressUpdate(
        progress_update_id=str(uuid.uuid4()),
        task_id=task_id,
        student_id=student_id,
        text=text.strip(),
        submitted_at=datetime.now(timezone.utc).isoformat(),
        review_status="pending_review",
        advisor_note="",
        reviewed_at=None,
    )

    saved_dict = store.save(asdict(progress_update))
    return ProgressUpdate(**saved_dict)


def review_progress_update(
    progress_update_id: str, review_status: str, advisor_note: str, store: object
) -> ProgressUpdate:
    """Records Advisor review for a ProgressUpdate."""
    if review_status not in VALID_REVIEW_STATUSES:
        raise ValueError(f"Status inválido. Deve ser um dos seguintes: {VALID_REVIEW_STATUSES}")

    existing = store.get(progress_update_id)
    if not existing:
        raise ValueError("Progress update não encontrado.")

    reviewed_at = datetime.now(timezone.utc).isoformat()
    updated_dict = store.update_review(progress_update_id, review_status, advisor_note, reviewed_at)
    return ProgressUpdate(**updated_dict)


def update_progress_update_text(progress_update_id: str, text: str, store: object) -> ProgressUpdate:
    """Updates the text of a Student ProgressUpdate."""
    if not text or not text.strip():
        raise ValueError("O texto da atualização não pode estar vazio.")

    existing = store.get(progress_update_id)
    if not existing:
        raise ValueError("Progress update não encontrado.")

    updated_dict = store.update_text(progress_update_id, text.strip())
    return ProgressUpdate(**updated_dict)


def delete_progress_update(progress_update_id: str, store: object) -> bool:
    """Deletes a Student ProgressUpdate."""
    existing = store.get(progress_update_id)
    if not existing:
        raise ValueError("Progress update não encontrado.")

    was_deleted = store.delete(progress_update_id)
    return was_deleted


def list_progress_updates_for_task(task_id: str, store: object) -> list[ProgressUpdate]:
    """Lists ProgressUpdates attached to a Task."""
    items = store.list_by_task(task_id)
    return [ProgressUpdate(**item) for item in items]


def list_progress_updates_for_student(student_id: str, store: object) -> list[ProgressUpdate]:
    """Lists ProgressUpdates submitted by a Student."""
    items = store.list_by_student(student_id)
    return [ProgressUpdate(**item) for item in items]
