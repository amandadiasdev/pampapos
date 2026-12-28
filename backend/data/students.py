"""Firestore data-layer implementation for Student entities (ADR 0002).

Provides the concrete StudentStore class which handles persistence
and retrieval of student records using Google Cloud Firestore.
"""

from data.firebase import get_db


class StudentStore:
    """Concrete data-layer interface for student operations.

    This class communicates directly with Firebase/Firestore, encapsulating
    the database logic so the domain layer remains purely focused on business rules.
    """

    def save(self, student: dict) -> None:
        """Persists a new or updated student dictionary to the database.

        Args:
            student (dict): Student data including enrollment, name, regime, and situation.
        """
        db = get_db()
        enrollment = student.get("enrollment")
        if not enrollment:
            raise ValueError("O número de matrícula é obrigatório para salvar o discente.")

        db.collection("students").document(enrollment).set(
            {
                "enrollment": enrollment,
                "name": student.get("name", ""),
                "regime": student.get("regime", ""),
                "advisor_id": student.get("advisor_id"),
                "co_advisor_ids": student.get("co_advisor_ids", []),
                "special_course_names": student.get("special_course_names", []),
                "situation": student.get("situation", "regular"),
            }
        )

    def get(self, enrollment: str) -> dict | None:
        """Retrieves a student record from the database by enrollment number.

        Args:
            enrollment (str): The unique enrollment identifier.

        Returns:
            student (dict | None): The student data dictionary, or None if not found.
        """
        db = get_db()
        doc = db.collection("students").document(enrollment).get()
        if doc.exists:
            return doc.to_dict()
        return None

    def list_all(self, advisor_id: str | None = None) -> list[dict]:
        """Retrieves all registered students from the database.

        Returns:
            students (list[dict]): A list of all student data dictionaries.
        """
        db = get_db()
        docs = db.collection("students").stream()
        students = [doc.to_dict() for doc in docs if doc.to_dict() is not None]
        if advisor_id is None:
            return students
        return [
            student
            for student in students
            if student.get("advisor_id") == advisor_id or advisor_id in student.get("co_advisor_ids", [])
        ]

    def update_situation(self, enrollment: str, situation: str) -> None:
        """Updates only the situation field of a student document.

        Args:
            enrollment (str): The enrollment identifier of the student.
            situation (str): The new situation value (e.g. "in_extension").

        Raises:
            ValueError: If no student document is found with the given enrollment.
        """
        db = get_db()
        doc_ref = db.collection("students").document(enrollment)
        doc = doc_ref.get()
        if not doc.exists:
            raise ValueError(f"Discente com matrícula '{enrollment}' não encontrado.")

        doc_ref.update({"situation": situation})

    def list_milestones_for(self, enrollment: str) -> list[dict]:
        """Returns milestones for one student enrollment from Firestore.

        Args:
            enrollment (str): The student enrollment identifier.

        Returns:
            milestones (list[dict]): Milestone records for this student.
        """
        db = get_db()
        docs = db.collection("milestones").where("enrollment", "==", enrollment).stream()
        return [doc.to_dict() for doc in docs if doc.to_dict()]
