"""Domain entity and logic for the advisor dashboard."""


def build_advisor_dashboard(advisor_id: str, advisee_summaries: list[dict]) -> dict:
    """Builds the advisor homepage data from advisee summaries.

    Args:
        advisor_id (str): Advisor identifier.
        advisee_summaries (list[dict]): List of academic summaries for the advisor's students.

    Returns:
        advisor_dashboard (dict): Aggregated advisor dashboard data.
    """

    # Order by severity: risk, deadline_near, task_delayed, checklist_pending, exam_pending
    def get_priority(summary):
        if summary.get("inferred_situation") == "at_risk":
            return 100
        return 0

    for summary in advisee_summaries:
        priority = 0
        reasons = summary.get("reasons", [])
        if any(r["code"] == "deadline_near" for r in reasons):
            priority += 50
        if any(r["code"] == "task_delayed" for r in reasons):
            priority += 40
        if any(r["code"] == "checklist_pending" for r in reasons):
            priority += 30
        if any(r["code"] == "exam_pending" for r in reasons):
            priority += 20

        summary["priority"] = priority
        summary["next_action_url"] = reasons[0]["target_url"] if reasons else f"/students/{summary['student_id']}"

    ordered = sorted(advisee_summaries, key=lambda s: s["priority"], reverse=True)
    return {"advisor_id": advisor_id, "advisees": ordered}
