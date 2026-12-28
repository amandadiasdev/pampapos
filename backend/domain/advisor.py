"""Domain entity and operation for Advisor registration.

An Advisor is the faculty member responsible for guiding Students. This module
keeps registration validation in the domain while persistence stays in data/.
"""

from dataclasses import dataclass
from uuid import uuid4


@dataclass
class Advisor:
    """Represents a faculty advisor tracked by Coordination."""

    advisor_id: str
    name: str
    email: str


def register_advisor(name: str, email: str) -> Advisor:
    """Creates an Advisor managed by Coordination.

    Args:
        name (str): Advisor full name.
        email (str): Institutional email.

    Returns:
        advisor (Advisor): Created Advisor.
    """
    if not name:
        raise ValueError("O nome do orientador não pode estar vazio.")

    if not email:
        raise ValueError("O e-mail do orientador não pode estar vazio.")

    advisor = Advisor(advisor_id=str(uuid4()), name=name, email=email)
    return advisor
