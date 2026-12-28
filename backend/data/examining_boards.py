class ExaminingBoardStore:
    """Store for ExaminingBoard records.

    Uses Firestore by default and falls back to an in-memory dictionary only
    when tests explicitly request it.
    """

    def __init__(self, use_firestore: bool = True):
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._records = None
        else:
            self._db = None
            self._records = {}

    def save(self, examining_board: dict) -> dict:
        """Persists one ExaminingBoard record."""
        board_id = examining_board["examining_board_id"]
        if self._records is not None:
            self._records[board_id] = examining_board
            return examining_board

        self._db.collection("examining_boards").document(board_id).set(examining_board)
        return examining_board

    def get(self, examining_board_id: str) -> dict | None:
        """Returns the ExaminingBoard with the given ID."""
        if self._records is not None:
            return self._records.get(examining_board_id)

        doc = self._db.collection("examining_boards").document(examining_board_id).get()
        if doc.exists:
            return doc.to_dict()
        return None

    def update(self, examining_board_id: str, values: dict) -> dict | None:
        """Updates fields of an existing ExaminingBoard record.

        Args:
            examining_board_id (str): Board identifier.
            values (dict): Fields to update.

        Returns:
            updated (dict | None): Updated record, or None if not found.
        """
        if self._records is not None:
            record = self._records.get(examining_board_id)
            if record is None:
                return None
            record.update(values)
            return record
        ref = self._db.collection("examining_boards").document(examining_board_id)
        ref.update(values)
        return ref.get().to_dict()

    def list_by_enrollment(self, enrollment: str) -> list[dict]:
        """Returns all ExaminingBoards belonging to the given enrollment."""
        if self._records is not None:
            return [item for item in self._records.values() if item.get("enrollment") == enrollment]

        docs = self._db.collection("examining_boards").where("enrollment", "==", enrollment).stream()
        return [doc.to_dict() or {} for doc in docs]
