"""Declarative clauses and facts assembly for credit policies."""

from domain.credits import Credit, credits_by_group, credits_from_courses, total_credits

CREDIT_RULES: list[tuple] = [
    (
        "credits_satisfied",
        ("credits_satisfied", "?student"),
        [
            ("total_credits_ok", "?student"),
            ("course_credits_ok", "?student"),
            ("groups_ok", "?student"),
        ],
    ),
]


def assemble_credit_facts(
    student_id: str,
    credits: list[Credit],
    program_config: dict,
) -> list[tuple]:
    """Builds the ephemeral fact base for one student's credit situation.

    Args:
        student_id (str): Student enrollment identifier.
        credits (list[Credit]): All credits registered for the student.
        program_config (dict): Program policy thresholds (min_total,
            min_from_courses, min_per_group).

    Returns:
        facts (list[tuple]): Fact tuples ready for the engine query.
    """
    facts = []

    min_total = program_config.get("min_total", 0)
    if total_credits(credits) >= min_total:
        facts.append(("total_credits_ok", student_id))

    min_from_courses = program_config.get("min_from_courses", 0)
    if credits_from_courses(credits) >= min_from_courses:
        facts.append(("course_credits_ok", student_id))

    min_per_group = program_config.get("min_per_group", {})
    student_credits_by_group = credits_by_group(credits)

    groups_are_ok = True

    for group, minimum_amount in min_per_group.items():
        student_amount = student_credits_by_group.get(group, 0)

        if student_amount < minimum_amount:
            groups_are_ok = False
            break

    if groups_are_ok:
        facts.append(("groups_ok", student_id))

    return facts