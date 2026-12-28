"""Declarative clauses and facts assembly for creditable-activity policies (ADR 0013, 0015).

ACTIVITY_RULES holds two named clauses: activity_eligibility (within course
period, has proof, type active, within per-category limit) and output_scoring
(score from CreditableActivityType plus relevance bonus). Clauses are data;
the resolution mechanism lives in the engine.
"""

ACTIVITY_RULES: list[tuple] = [
    (
        "activity_eligibility",
        ("eligible", "?activity"),
        [
            ("within_course_period", "?activity"),
            ("has_proof", "?activity"),
            ("type_of", "?activity", "?type"),
            ("type_active", "?type"),
            ("within_category_limit", "?activity"),
        ],
    ),
    (
        "output_scoring",
        ("scorable", "?activity"),
        [
            ("type_of", "?activity", "?type"),
            ("type_score", "?type", "?score"),
        ],
    ),
]


def assemble_activity_facts(activity: dict, program_config: dict) -> list[tuple]:
    """Builds the ephemeral fact base for one activity plus program configuration.

    Args:
        activity (dict): Registered activity data (id, type, year, proof_path,
            assessments, count_in_category).
        program_config (dict): Program policy facts (active types, scores, bonuses).

    Returns:
        facts (list[tuple]): Fact tuples ready for the engine query.
    """
    activity_id = activity.get("activity_id")
    activity_type = activity.get("type")

    facts = [("type_of", activity_id, activity_type)]

    # Emitting condition facts only when the registered data backs them up:
    # a missing fact is how the engine sees a failed condition (ADR 0013).
    if activity.get("year"):
        facts.append(("within_course_period", activity_id))
    if activity.get("proof_path"):
        facts.append(("has_proof", activity_id))
    if activity.get("count_in_category"):
        facts.append(("within_category_limit", activity_id))

    # Translating program configuration into facts the clauses can match.
    for active_type in program_config.get("active_types"):
        facts.append(("type_active", active_type))
    for type_name, type_score in program_config.get("scores_by_type").items():
        facts.append(("type_score", type_name, type_score))
    for qualis_level, bonus in program_config.get("score_bonus_by_qualis").items():
        facts.append(("qualis_bonus", qualis_level, bonus))

    return facts
