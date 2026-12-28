MILESTONE_RULES = [
    (
        "milestones_met",
        ("milestones_met", "?student"),
        [
            ("qualification_approved", "?student"),
            ("seminar_presented", "?student"),
            ("internship_done", "?student"),
            ("proficiency_approved", "?student"),
        ],
    ),
]


def assemble_milestone_facts(student_id: str, milestones: list[dict]) -> list[tuple]:
    """Builds the ephemeral fact base for one student's milestones."""
    facts = []

    for m in milestones:
        kind = m.get("kind")
        status = m.get("status")

        if kind == "qualification" and status == "approved":
            facts.append(("qualification_approved", student_id))
        elif kind == "progress_seminar" and status == "approved":
            facts.append(("seminar_presented", student_id))
        elif kind == "teaching_internship" and status in ("approved", "waived"):
            facts.append(("internship_done", student_id))
        elif kind == "proficiency" and status == "approved":
            facts.append(("proficiency_approved", student_id))

    return facts
