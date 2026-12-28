"""Domain entity and operations for Student registration and situation transitions (ADR 0002).

A Student is defined by an Enrollment and a StudentRegime.
AcademicSituation transitions are validated through the logic engine rules.
"""

from dataclasses import dataclass
from dataclasses import field
from aspects.history import records_history
from engine.query import query
from knowledge.situation_rules import SITUATION_RULES, assemble_situation_facts


@dataclass
class Student:
    """Represents a graduate Student tracked through the program."""

    enrollment: str
    name: str
    regime: str
    advisor_id: str
    co_advisor_ids: list[str] = field(default_factory=list)
    special_course_names: list[str] = field(default_factory=list)
    situation: str = "regular"


def register_student(
    enrollment: str,
    name: str,
    regime: str,
    advisor_id: str = "",
    co_advisor_ids: list[str] | None = None,
    special_course_names: list[str] | None = None,
    enrollment_digits: int = 10,
) -> Student:
    """Initializes a new Student with a default regular situation.

    Args:
        enrollment (str): The unique enrollment identifier.
        name (str): The student's name.
        regime (str): The admission regime ("regular" or "special").
        advisor_id (str): Advisor identifier linked to the student.
        co_advisor_ids (list[str] | None): Optional coadvisor identifiers.
        special_course_names (list[str] | None): Isolated courses for special-regime students.
        enrollment_digits (int): Required enrollment length.

    Returns:
        student (Student): The newly created Student domain entity.
    """
    if regime not in {"regular", "special"}:
        raise ValueError(f"Regime de discente inválido: {regime}.")

    if regime == "regular" and not advisor_id:
        raise ValueError("O orientador principal é obrigatório para cadastrar o discente.")

    has_required_digits = enrollment.isdigit() and len(enrollment) == enrollment_digits
    if not has_required_digits:
        raise ValueError(f"A matrícula deve ter {enrollment_digits} dígitos.")

    student = Student(
        enrollment=enrollment,
        name=name,
        regime=regime,
        advisor_id=advisor_id,
        co_advisor_ids=co_advisor_ids or [],
        special_course_names=special_course_names or [],
    )
    return student


@records_history
def change_situation(student: Student, new_situation: str, program_config: dict) -> Student:
    """Validates and updates the academic situation of a Student.

    Queries the logic engine to verify if the new situation is allowed under
    the student's regime. Raises a ValueError if the transition is forbidden.

    Args:
        student (Student): The Student entity to update.
        new_situation (str): The target AcademicSituation state (e.g. "in_extension").
        program_config (dict): Program policy configurations for allowed situations.

    Returns:
        student (Student): The updated Student entity.

    Raises:
        ValueError: If the logic engine rejects the situation for the student's regime.
    """
    facts = assemble_situation_facts(regime=student.regime, program_config=program_config)
    result = query(
        goal="situation_allowed",
        facts=facts,
        rules=SITUATION_RULES,
        params={"?situation": new_situation},
    )

    if not result.get("verdict"):
        raise ValueError(f"A transição para a situação '{new_situation}' é proibida para o regime '{student.regime}'.")

    student.situation = new_situation
    return student
