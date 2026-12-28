INTEGRALIZATION_RULES: list[tuple] = [
    (
        "integralization_complete",
        ("integralization_complete", "?student"),
        [
            ("min_credits_met", "?student"),
            ("min_credits_from_courses_met", "?student"),
            ("credits_per_group_met", "?student"),
            ("proficiency_approved", "?student"),
            ("qualified", "?student"),
            ("teaching_internship_done", "?student"),
            ("progress_seminar_presented", "?student"),
            ("has_validated_activity", "?student"),
            ("defense_approved", "?student"),
            ("final_version_delivered", "?student"),
        ],
    )
]


def assemble_integralization_facts(student_id: str, checklist: object) -> list[tuple]:
    """Builds the ephemeral fact base for one student's integralization checklist.

    Emits a condition fact for each ChecklistItem whose status is 'fulfilled'.
    A missing fact means the condition failed (same convention as activity rules).
    The item 'min_credits_met' emits two engine facts: 'min_credits_met' and
    'min_credits_from_courses_met', because the rule separates total and course credits.

    Args:
        student_id (str): The student's enrollment identifier.
        checklist (IntegralizationChecklist): Checklist built from registered data.

    Returns:
        facts (list[tuple]): Fact tuples ready for the engine query.
    """
    facts = []
    for item in checklist.items:
        if item.status == "fulfilled":
            facts.append((item.name, student_id))
            if item.name == "min_credits_met":
                facts.append(("min_credits_from_courses_met", student_id))
    return facts