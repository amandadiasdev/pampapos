"""Domain function that checks whether a student meets the IN-IV defense conditions."""

from engine.query import query
from knowledge.defense_rules import DEFENSE_RULES, assemble_defense_facts


def check_defense_eligibility(
    student_id: str,
    credit_facts: list[tuple],
    milestone_facts: list[tuple],
    has_qualis_a4_or_patent: bool,
) -> dict[str, object]:
    """Evaluates all IN-IV defense conditions for one student.

    Assembles the fact base from credit, milestone, and production inputs,
    then resolves the defense_eligible clause through the engine. The verdict
    is inferred, not stored; it coexists with any AcademicSituation.

    Args:
        student_id (str): Enrollment identifier for the student being evaluated.
        credit_facts (list[tuple]): Facts about credit totals from the credit
            assembler (Slice B).
        milestone_facts (list[tuple]): Facts about academic milestones from the
            milestone assembler (Slice C).
        has_qualis_a4_or_patent (bool): True when a qualifying production exists.

    Returns:
        result (dict[str, object]): {"verdict": bool, "conditions": {name: bool}}
            where each key in conditions corresponds to one IN-IV requirement.
    """
    facts = assemble_defense_facts(
        student_id=student_id,
        credit_facts=credit_facts,
        milestone_facts=milestone_facts,
        has_qualis_a4_or_patent=has_qualis_a4_or_patent,
    )
    result = query(goal="defense_eligible", facts=facts, rules=DEFENSE_RULES, params={"?student": student_id})
    return result
