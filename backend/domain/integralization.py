from dataclasses import dataclass

from aspects.deadlines import enforces_deadline
from engine.query import query
from knowledge.integralization_rules import INTEGRALIZATION_RULES, assemble_integralization_facts


@dataclass
class ChecklistItem:
    """A single integralization requirement with its current status.

    Attributes:
        name (str): Machine-readable requirement name (matches rule condition).
        label (str): Human-readable PT-BR label for the UI.
        status (str): Either 'fulfilled' or 'pending'.
    """

    name: str
    label: str
    status: str


@dataclass
class IntegralizationChecklist:
    """The full set of integralization requirements for one student.

    Attributes:
        student_id (str): The student's enrollment identifier.
        items (list[ChecklistItem]): One item per integralization requirement.
    """

    student_id: str
    items: list[ChecklistItem]


def _status(flag: bool) -> str:
    """Converts a boolean flag to a ChecklistItem status string."""
    return "fulfilled" if flag else "pending"


def build_checklist(student_data: dict, program_config: dict | None = None) -> IntegralizationChecklist:
    """Builds the integralization checklist from registered student data.

    Produces one ChecklistItem per requirement. Each item's status is
    'fulfilled' when the corresponding data field confirms the requirement,
    and 'pending' otherwise. The nine items mirror the conditions in
    INTEGRALIZATION_RULES.

    Args:
        student_data (dict): Registered data for the student (credits, flags,
            deadline, etc.).

    Returns:
        checklist (IntegralizationChecklist): Checklist ready for is_complete
            and assemble_integralization_facts.
    """
    config = program_config or {}
    min_total = config.get("min_total", 24)
    min_from_courses_required = config.get("min_from_courses", 12)
    total_credits = student_data.get("total_credits", 0)
    min_from_courses = student_data.get("min_credits_from_courses", 0)
    credits_per_group = student_data.get("credits_per_group", {})
    enrollment = student_data.get("enrollment", "")

    items = [
        ChecklistItem(
            name="min_credits_met",
            label="Mínimo de créditos totais e de disciplinas",
            status=_status(total_credits >= min_total and min_from_courses >= min_from_courses_required),
        ),
        ChecklistItem(
            name="credits_per_group_met",
            label="Créditos por grupo curricular",
            status=_status(bool(credits_per_group)),
        ),
        ChecklistItem(
            name="proficiency_approved",
            label="Proficiência em língua estrangeira",
            status=_status(bool(student_data.get("proficiency_approved"))),
        ),
        ChecklistItem(
            name="qualified",
            label="Qualificação aprovada",
            status=_status(bool(student_data.get("qualified"))),
        ),
        ChecklistItem(
            name="teaching_internship_done",
            label="Estágio de docência",
            status=_status(bool(student_data.get("teaching_internship_done"))),
        ),
        ChecklistItem(
            name="progress_seminar_presented",
            label="Seminário de andamento apresentado",
            status=_status(bool(student_data.get("progress_seminar_presented"))),
        ),
        ChecklistItem(
            name="has_validated_activity",
            label="Atividade creditável validada",
            status=_status(bool(student_data.get("has_validated_activity"))),
        ),
        ChecklistItem(
            name="defense_approved",
            label="Defesa aprovada",
            status=_status(bool(student_data.get("defense_approved"))),
        ),
        ChecklistItem(
            name="final_version_delivered",
            label="Versão final entregue",
            status=_status(bool(student_data.get("final_version_delivered"))),
        ),
    ]
    return IntegralizationChecklist(student_id=enrollment, items=items)


def is_complete(checklist: IntegralizationChecklist) -> bool:
    """Decides whether all integralization requirements are fulfilled.

    Queries the engine with the student's checklist facts and
    INTEGRALIZATION_RULES. Returns True only when the engine's verdict is True.

    Args:
        checklist (IntegralizationChecklist): Checklist produced by build_checklist.

    Returns:
        complete (bool): True if all conditions hold, False otherwise.
    """
    facts = assemble_integralization_facts(student_id=checklist.student_id, checklist=checklist)
    result = query(
        goal="integralization_complete",
        facts=facts,
        rules=INTEGRALIZATION_RULES,
        params={"?student": checklist.student_id},
    )
    return result.get("verdict") is True


@enforces_deadline
def conclude_program(student_data: dict) -> None:
    """Marks the student as concluded after verifying integralization is complete.

    This command is decorated with enforces_deadline. The decorator intercepts
    the call before the body runs and raises DeadlineError if the student is
    past the maximum deadline without a granted extension.

    Args:
        student_data (dict): Registered data including checklist fields,
            max_deadline, and extension_granted.
    """
    checklist = build_checklist(student_data)
    if not is_complete(checklist):
        raise ValueError("O estudante não cumpriu todos os requisitos de integralização.")

    student_data["academic_situation"] = "concluded"
