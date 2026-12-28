"""Declarative clauses for academic summary inference (sprint 05)."""

SUMMARY_RULES: list[tuple] = [
    ("marker_at_risk_deadline", ("at_risk", "?student"), [("deadline_near", "?student")]),
    ("marker_at_risk_checklist", ("at_risk", "?student"), [("checklist_pending", "?student")]),
    ("marker_at_risk_task", ("at_risk", "?student"), [("task_delayed", "?student")]),
    ("marker_at_risk_exam", ("at_risk", "?student"), [("exam_pending", "?student")]),
    ("marker_qualified", ("qualified", "?student"), [("has_qualified", "?student")]),
    ("marker_defense_eligible", ("defense_eligible", "?student"), [("is_defense_eligible", "?student")]),
    ("marker_in_defense_phase", ("in_defense_phase", "?student"), [("is_in_defense_phase", "?student")]),
]
