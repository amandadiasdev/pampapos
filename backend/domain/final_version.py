import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, asdict

@dataclass
class FinalVersion:
    final_version_id: str
    enrollment: str
    delivered_at: str
    proof_path: str
    status: str


def deliver_final_version(enrollment: str, proof_path: str, store: object) -> FinalVersion:
    """Registers FinalVersion delivery for a Student.

    Args:
        enrollment (str): Student enrollment.
        proof_path (str): Stored proof/document path.
        store (object): FinalVersion persistence interface.

    Returns:
        final_version (FinalVersion): Delivered final version record.
    """
    final_version = FinalVersion(
        final_version_id=str(uuid.uuid4()),
        enrollment=enrollment,
        delivered_at=datetime.now(timezone.utc).isoformat(),
        proof_path=proof_path,
        status="delivered",
    )

    store.save(asdict(final_version))

    return final_version