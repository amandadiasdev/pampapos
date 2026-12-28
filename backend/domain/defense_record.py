import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, asdict

@dataclass
class DefenseRecord:
    defense_record_id: str
    enrollment: str
    examining_board_id: str
    scheduled_date: str
    result: str
    recorded_at: str
    kind: str = "defense"


def record_defense_result(
    enrollment: str,
    examining_board_id: str,
    scheduled_date: str,
    result: str,
    store: object,
    kind: str = "defense",
) -> DefenseRecord:
    """Records the result of a Defense or Qualification exam for a Student.

    Args:
        enrollment (str): Student enrollment.
        examining_board_id (str): ExaminingBoard identifier returned by create_examining_board.
        scheduled_date (str): ISO date YYYY-MM-DD.
        result (str): Either approved or not_approved.
        store (object): DefenseRecord persistence interface.
        kind (str): "defense" or "qualification". Defaults to "defense".

    Returns:
        defense_record (DefenseRecord): Created examination result record.
    """
    if result not in ("approved", "not_approved"):
        raise ValueError(f"Invalid result '{result}'. Must be 'approved' or 'not_approved'.")

    defense_record = DefenseRecord(
        defense_record_id=str(uuid.uuid4()),
        enrollment=enrollment,
        examining_board_id=examining_board_id,
        scheduled_date=scheduled_date,
        result=result,
        recorded_at=datetime.now(timezone.utc).isoformat(),
        kind=kind,
    )

    store.save(asdict(defense_record))

    return defense_record