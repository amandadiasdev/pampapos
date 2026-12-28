from dataclasses import dataclass
from typing import Protocol


class StudentAlertStore(Protocol):
    """Minimal interface needed by the dashboard alert builder."""

    def get(self, student_id: str) -> dict | None:
        """Returns student dict or None."""
        ...

    def list_all(self) -> list[dict]:
        """Returns all students."""
        ...

    def list_milestones_for(self, enrollment: str) -> list[dict]:
        """Returns milestones for one student enrollment."""
        ...


@dataclass
class DashboardAlert:
    """Represents a real alert shown on a profile dashboard."""

    type: str
    message: str
    target_url: str


@dataclass
class ProfileDashboard:
    """Aggregates homepage data for one profile."""

    profile: str
    alerts: list[DashboardAlert]
    indicators: dict[str, object]
    regime: str | None = None
    work_plan: dict | None = None
    deadline_extension: dict | None = None


def build_student_dashboard(
    student_id: str, regime: str, store: StudentAlertStore
) -> ProfileDashboard:
    """Builds the student homepage dashboard.

    Args:
        student_id (str): Student identifier.
        regime (str): The student regime ('regular' or 'special').
        store (StudentAlertStore): Store used to fetch alert data.

    Returns:
        student_dashboard (ProfileDashboard): Dashboard data for the student profile.
    """
    alerts = collect_upcoming_deadline_alerts("student", student_id, store)

    if regime == "special":
        return ProfileDashboard(
            profile="student",
            alerts=alerts,
            indicators={},
            regime="special",
            work_plan=None,
            deadline_extension=None,
        )

    return ProfileDashboard(
        profile="student",
        alerts=alerts,
        indicators={},
        regime="regular",
        work_plan={},
        deadline_extension={},
    )


def build_coordination_dashboard(
    program_id: str,
    store: StudentAlertStore,
    pending_validations_count: int = 0,
    pending_examinations_count: int = 0,
) -> ProfileDashboard:
    """Builds the Coordination homepage dashboard.

    Args:
        program_id (str): Program identifier.
        store (StudentAlertStore): Store used to fetch alert data.
        pending_validations_count (int): Number of pending validation activities.
        pending_examinations_count (int): Number of pending examinations.

    Returns:
        coordination_dashboard (ProfileDashboard): Dashboard data for Coordination.
    """
    alerts = collect_upcoming_deadline_alerts("coordination", "", store)
    students = store.list_all()
    students_by_situation = count_students_by_field(students=students, field="situation")
    students_by_advisor = count_students_by_field(students=students, field="advisor_id")
    at_risk_students = count_at_risk_students(students=students)

    indicators = {
        "students_by_situation": students_by_situation,
        "students_by_advisor": students_by_advisor,
        "at_risk_students": at_risk_students,
        "pending_validations": pending_validations_count,
        "pending_examinations": pending_examinations_count,
        "reports": build_coordination_reports(),
    }

    return ProfileDashboard(
        profile="coordination",
        alerts=alerts,
        indicators=indicators,
    )


def count_students_by_field(students: list[dict], field: str) -> dict[str, int]:
    """Counts students grouped by a given field.

    Args:
        students (list[dict]): Student records.
        field (str): Field name used for grouping.

    Returns:
        counts (dict[str, int]): Number of students per field value.
    """
    counts: dict[str, int] = {}
    for student in students:
        value = student.get(field) or "not_informed"
        counts[value] = counts.get(value, 0) + 1
    return counts


def count_at_risk_students(students: list[dict]) -> int:
    """Counts students with risk-like administrative situations.

    Args:
        students (list[dict]): Student records.

    Returns:
        count (int): Number of students that should appear in the risk report.
    """
    count = sum(1 for student in students if student.get("situation") in {"at_risk", "in_extension"})
    return count


def build_coordination_reports() -> list[dict[str, str]]:
    """Builds the minimal coordination report menu.

    Args:
        None.

    Returns:
        reports (list[dict[str, str]]): Report entries exposed in the dashboard.
    """
    reports = [
        {"code": "students_by_situation", "title": "Discentes por situação", "target_url": "/discentes"},
        {"code": "students_by_advisor", "title": "Discentes por orientador", "target_url": "/orientadores"},
        {"code": "at_risk_students", "title": "Discentes em risco", "target_url": "/discentes"},
    ]
    return reports


def _student_has_upcoming_deadline(student: dict, milestones: list[dict]) -> tuple[bool, str]:
    """Checks if a student has an upcoming deadline alert condition.

    A student triggers an alert when:
    - Their situation is 'in_extension' (prorrogação), OR
    - Their qualification milestone is still pending (or missing).

    Args:
        student (dict): The student document.
        milestones (list[dict]): Milestones belonging to this student.

    Returns:
        (has_alert, message): Tuple with a boolean flag and a PT-BR message.
    """
    situation = student.get("situation", "regular")
    name = student.get("name", "Discente")

    if situation == "in_extension":
        return True, f"{name}: prazo em prorrogação, atenção ao vencimento."

    qualification_milestone = next(
        (m for m in milestones if m.get("kind") == "qualification"),
        None,
    )
    if qualification_milestone is None or qualification_milestone.get("status") == "pending":
        return True, f"{name}: qualificação ainda pendente."

    return False, ""


def collect_upcoming_deadline_alerts(
    profile: str,
    actor_id: str,
    store: StudentAlertStore,
) -> list[DashboardAlert]:
    """Collects real upcoming-deadline alerts for a profile.

    Generates alerts only when there is actual evidence of an upcoming or
    overdue deadline condition. Uses the injected store so tests can provide
    fake data without hitting Firestore.

    Args:
        profile (str): 'student', 'advisor', or 'coordination'.
        actor_id (str): Student enrollment (student) or advisor_id (advisor).
        store (StudentAlertStore): Injected data store.

    Returns:
        alerts (list[DashboardAlert]): Alerts derived from real data.
            Empty list when no conditions are found.
    """
    alerts: list[DashboardAlert] = []

    if profile == "student":
        student = store.get(actor_id)
        if not student:
            return []
        enrollment = student.get("enrollment", actor_id)
        milestones = store.list_milestones_for(enrollment)
        has_alert, message = _student_has_upcoming_deadline(student, milestones)
        if has_alert:
            alerts.append(DashboardAlert(
                type="upcoming_deadline",
                message=message,
                target_url=f"/students/{enrollment}/examinations",
            ))

    elif profile == "advisor":
        for student in store.list_all():
            is_advisor = student.get("advisor_id") == actor_id
            is_co_advisor = actor_id in student.get("co_advisor_ids", [])
            if not (is_advisor or is_co_advisor):
                continue
            enrollment = student.get("enrollment", "")
            milestones = store.list_milestones_for(enrollment)
            has_alert, message = _student_has_upcoming_deadline(student, milestones)
            if has_alert:
                alerts.append(DashboardAlert(
                    type="upcoming_deadline",
                    message=message,
                    target_url="/discentes",
                ))

    elif profile == "coordination":
        for student in store.list_all():
            enrollment = student.get("enrollment", "")
            milestones = store.list_milestones_for(enrollment)
            has_alert, message = _student_has_upcoming_deadline(student, milestones)
            if has_alert:
                alerts.append(DashboardAlert(
                    type="upcoming_deadline",
                    message=message,
                    target_url="/exames",
                ))

    return alerts
