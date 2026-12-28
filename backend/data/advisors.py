"""Firestore data-layer implementation for Advisor entities.

Provides the concrete AdvisorStore class that keeps Firebase access isolated
from the domain layer.
"""

from data.firebase import get_db


class AdvisorStore:
    """Concrete data-layer interface for advisor operations."""

    def save(self, advisor: dict) -> dict:
        """Persists an advisor dictionary to Firestore.

        Args:
            advisor (dict): Advisor data.

        Returns:
            advisor (dict): Saved advisor data.
        """
        db = get_db()
        advisor_id = advisor.get("advisor_id")
        if not advisor_id:
            raise ValueError("O identificador do orientador é obrigatório.")

        db.collection("advisors").document(advisor_id).set(advisor)
        return advisor

    def list_all(self) -> list[dict]:
        """Retrieves all registered advisors.

        Args:
            None.

        Returns:
            advisors (list[dict]): Advisor documents.
        """
        db = get_db()
        docs = db.collection("advisors").stream()
        advisors = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        return advisors
