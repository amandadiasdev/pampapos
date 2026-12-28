"""Tests for advisor registration and student advising links."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


class FakeAdvisorStore:
    """In-memory advisor store used by API tests."""

    def __init__(self) -> None:
        """Initializes the fake store.

        Args:
            None.

        Returns:
            None.
        """
        self.advisors: dict[str, dict] = {}

    def save(self, advisor: dict) -> dict:
        """Saves an advisor dictionary in memory.

        Args:
            advisor (dict): Advisor data.

        Returns:
            advisor (dict): Saved advisor data.
        """
        self.advisors[advisor["advisor_id"]] = advisor
        return advisor

    def list_all(self) -> list[dict]:
        """Lists saved advisors.

        Args:
            None.

        Returns:
            advisors (list[dict]): Saved advisors.
        """
        return list(self.advisors.values())


class FakeStudentStore:
    """In-memory student store used by API tests."""

    def __init__(self) -> None:
        """Initializes the fake store.

        Args:
            None.

        Returns:
            None.
        """
        self.students: dict[str, dict] = {}

    def save(self, student: dict) -> None:
        """Saves a student dictionary in memory.

        Args:
            student (dict): Student data.

        Returns:
            None.
        """
        self.students[student["enrollment"]] = student

    def get(self, enrollment: str) -> dict | None:
        """Gets a saved student by enrollment.

        Args:
            enrollment (str): Student enrollment.

        Returns:
            student (dict | None): Saved student, or None.
        """
        return self.students.get(enrollment)

    def list_all(self, advisor_id: str | None = None) -> list[dict]:
        """Lists saved students.

        Args:
            advisor_id (str | None): Optional advisor filter.

        Returns:
            students (list[dict]): Saved students.
        """
        students = list(self.students.values())
        if advisor_id is None:
            return students
        filtered_students = [
            student
            for student in students
            if student.get("advisor_id") == advisor_id or advisor_id in student.get("co_advisor_ids", [])
        ]
        return filtered_students


def test_create_advisor_returns_saved_advisor() -> None:
    from api.advisors import get_advisor_store, router

    store = FakeAdvisorStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_advisor_store] = lambda: store
    client = TestClient(app)

    response = client.post("/advisors", json={"name": "Ada Lovelace", "email": "ada@unipampa.edu.br"})

    assert response.status_code == 201
    body = response.json()
    assert body.get("advisor_id")
    assert body.get("name") == "Ada Lovelace"
    assert body.get("email") == "ada@unipampa.edu.br"


def test_update_advisor_returns_saved_advisor() -> None:
    from api.advisors import get_advisor_store, router

    store = FakeAdvisorStore()
    store.advisors["advisor-1"] = {
        "advisor_id": "advisor-1",
        "name": "Ada Lovelace",
        "email": "ada@unipampa.edu.br",
    }
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_advisor_store] = lambda: store
    client = TestClient(app)

    response = client.patch(
        "/advisors/advisor-1",
        json={"name": "Grace Hopper", "email": "grace@unipampa.edu.br"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body.get("advisor_id") == "advisor-1"
    assert body.get("name") == "Grace Hopper"
    assert body.get("email") == "grace@unipampa.edu.br"


def test_create_student_requires_advisor_id() -> None:
    from api.students import get_student_store, router

    store = FakeStudentStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_student_store] = lambda: store
    client = TestClient(app)

    response = client.post("/students", json={"enrollment": "2026000001", "name": "Discente", "regime": "regular"})

    assert response.status_code == 422


def test_create_student_accepts_multiple_co_advisors() -> None:
    from api.students import get_student_store, router

    store = FakeStudentStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_student_store] = lambda: store
    client = TestClient(app)

    response = client.post(
        "/students",
        json={
            "enrollment": "2026000001",
            "name": "Discente",
            "regime": "regular",
            "advisor_id": "advisor-1",
            "co_advisor_ids": ["advisor-2", "advisor-3"],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body.get("advisor_id") == "advisor-1"
    assert body.get("co_advisor_ids") == ["advisor-2", "advisor-3"]


def test_create_special_student_without_advisor() -> None:
    from api.students import get_student_store, router

    store = FakeStudentStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_student_store] = lambda: store
    client = TestClient(app)

    response = client.post(
        "/students",
        json={
            "enrollment": "2026000002",
            "name": "Discente especial",
            "regime": "special",
            "special_course_names": ["Computação em Nuvem"],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body.get("advisor_id") == ""
    assert body.get("co_advisor_ids") == []
    assert body.get("special_course_names") == ["Computação em Nuvem"]


def test_list_students_accepts_legacy_records_without_advisors() -> None:
    from api.students import get_student_store, router

    store = FakeStudentStore()
    store.students["2026000001"] = {
        "enrollment": "2026000001",
        "name": "Discente legado",
        "regime": "regular",
        "situation": "regular",
    }
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_student_store] = lambda: store
    client = TestClient(app)

    response = client.get("/students")

    assert response.status_code == 200
    body = response.json()
    assert body[0].get("advisor_id") == ""
    assert body[0].get("co_advisor_ids") == []
    assert body[0].get("special_course_names") == []


def test_create_student_requires_configured_enrollment_digits() -> None:
    from api.program_config import get_program_config
    from api.students import get_student_store, router

    store = FakeStudentStore()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_student_store] = lambda: store
    app.dependency_overrides[get_program_config] = lambda: {"enrollment_digits": 10}
    client = TestClient(app)

    response = client.post(
        "/students",
        json={
            "enrollment": "202600001",
            "name": "Discente",
            "regime": "regular",
            "advisor_id": "advisor-1",
        },
    )

    assert response.status_code == 422
