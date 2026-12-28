"""Declarative clause and facts assembly for defense eligibility (IN IV).

DEFENSE_RULES holds the defense_eligible clause. assemble_defense_facts
combines credit facts (from Slice B), milestone facts (from Slice C), and the
qualis_a4_or_patent flag into a single fact base for the engine. In
integration/sprint-02, credit_facts and milestone_facts will come from
assemble_credit_facts and assemble_milestone_facts respectively; in this
slice, tests supply them directly.
"""

DEFENSE_RULES: list[tuple] = [
    (
        "defense_eligible",
        ("defense_eligible", "?student"),
        [
            ("total_credits_ok", "?student"),
            ("course_credits_ok", "?student"),
            ("seminar_presented", "?student"),
            ("internship_done", "?student"),
            ("proficiency_approved", "?student"),
            ("qualification_approved", "?student"),
            ("qualis_a4_or_patent", "?student"),
        ],
    )
]


def assemble_defense_facts(
    student_id: str,
    credit_facts: list[tuple],
    milestone_facts: list[tuple],
    has_qualis_a4_or_patent: bool,
) -> list[tuple]:
    """Combines credit, milestone, and production facts into one fact base.

    In integration/sprint-02, credit_facts comes from assemble_credit_facts
    (Slice B) and milestone_facts from assemble_milestone_facts (Slice C).
    The qualis_a4_or_patent fact is emitted only when has_qualis_a4_or_patent
    is True, because a missing fact is how the engine sees a failed condition.

    Args:
        student_id (str): Enrollment identifier for the student being evaluated.
        credit_facts (list[tuple]): Facts about credit totals (total_credits_ok,
            course_credits_ok), as emitted by the credit assembler.
        milestone_facts (list[tuple]): Facts about academic milestones
            (seminar_presented, internship_done, proficiency_approved,
            qualification_approved), as emitted by the milestone assembler.
        has_qualis_a4_or_patent (bool): True when the student has a published or
            accepted Qualis A4-or-higher paper, or a registered patent.

    Returns:
        facts (list[tuple]): Merged fact base ready for query().
    """
    facts = list(credit_facts) + list(milestone_facts)
    if has_qualis_a4_or_patent:
        facts.append(("qualis_a4_or_patent", student_id))
    return facts
