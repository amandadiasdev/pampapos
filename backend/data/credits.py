"""Thin data layer for credit persistence."""


class CreditStore:
    """Thin data layer for credit persistence.

    Uses Firestore when available and falls back to an in-memory store when
    Firestore is not configured (tests and local development without credentials).
    """

    # Storing one doc per credit with student_id, source, group, and amount.

    def __init__(self, use_firestore: bool = False) -> None:
        self._memory_store: dict[str, list[dict]]
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._memory_store = None
        else:
            self._db = None
            self._memory_store = {}

    def add(self, enrollment: str, credit: dict) -> None:
        """Persists a new credit entry for the given enrollment in Firestore.

        Args:
            enrollment (str): Student enrollment identifier.
            credit (dict): Credit data to store.

        Returns:
            None
        """
        if self._memory_store is not None:
            if enrollment not in self._memory_store:
                self._memory_store[enrollment] = []
            self._memory_store[enrollment].append(credit)
            return

        doc_ref = self._db.collection("credits").document()
        payload = {
            "enrollment": enrollment,
            "source": credit.get("source"),
            "group": credit.get("group"),
            "amount": credit.get("amount", 0.0),
        }
        doc_ref.set(payload)

    def list_for(self, enrollment: str) -> list[dict]:
        """Retrieves all credit entries for the given enrollment from Firestore.

        Args:
            enrollment (str): Student enrollment identifier.

        Returns:
            credits (list[dict]): All stored credits, or empty list.
        """
        if self._memory_store is not None:
            return list(self._memory_store.get(enrollment, []))

        docs = self._db.collection("credits").where("enrollment", "==", enrollment).stream()
        credits = []
        for doc in docs:
            data = doc.to_dict() or {}
            credits.append(
                {
                    "source": data.get("source"),
                    "group": data.get("group"),
                    "amount": data.get("amount", 0.0),
                }
            )
        return credits
