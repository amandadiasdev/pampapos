"""Validation operations for creditable activities: eligibility, scoring, decision.

Academic decisions are queries to the engine; this module assembles facts,
queries, and records outcomes. No policy if/else lives here. The accept/reject
command is woven by aspects (authorization + audit) through AspectWovenBase
(ADR 0009): only ``coordination`` may validate, and every attempt is audited.
Eligibility and scoring are reads (queries), not commands, so they stay free of
aspects (ADR 0008): a Student may see why an activity is ineligible.
"""

from dataclasses import dataclass

from aspects.authorization import requires_role
from aspects.weaving import AspectWovenBase
from engine.query import query
from knowledge.activity_rules import ACTIVITY_RULES, assemble_activity_facts


def check_eligibility(activity: dict, program_config: dict) -> dict[str, object]:
    """Infers activity eligibility through the engine, with per-condition detail.

    Args:
        activity (dict): Registered activity data.
        program_config (dict): Program policy facts.

    Returns:
        eligibility (dict[str, object]): {"verdict": bool, "conditions": {name: bool}}.
    """
    facts = assemble_activity_facts(activity=activity, program_config=program_config)
    eligibility = query(
        goal="activity_eligibility",
        facts=facts,
        rules=ACTIVITY_RULES,
        params={"?activity": activity.get("activity_id")},
    )
    return eligibility


def compute_score(activity: dict, program_config: dict) -> float:
    """Derives the Score from the activity type and its relevance assessments via the engine.

    Args:
        activity (dict): Registered activity data.
        program_config (dict): Program policy facts.

    Returns:
        score (float): Credits the activity yields.
    """
    facts = assemble_activity_facts(activity=activity, program_config=program_config)
    scoring = query(
        goal="output_scoring",
        facts=facts,
        rules=ACTIVITY_RULES,
        params={"?activity": activity.get("activity_id")},
    )
    if not scoring.get("verdict"):
        return 0.0
    # Summing the configured values is arithmetic, not policy: the engine has
    # already decided the activity is scorable.
    type_score = program_config.get("scores_by_type").get(activity.get("type"), 0.0)
    qualis_level = activity.get("assessments", {}).get("qualis")
    relevance_bonus = program_config.get("score_bonus_by_qualis").get(qualis_level, 0.0)
    score = type_score + relevance_bonus
    return score


class ValidationCommands(AspectWovenBase):
    """Coordination's accept/reject command for creditable activities.

    Woven aspects (auto-applied by AspectWovenBase, ADR 0009): authorization
    (@requires_role("coordination") denies any other Role, ADR 0011 outermost)
    and audit (records actor, operation, target, outcome). The data layer and
    seeded program policy are held as state so the command keeps a small,
    aspect-friendly signature.
    """

    def __init__(self, store: object, program_config: dict):
        self.store = store  # data-layer interface (get_activity, update_activity_status)
        self.program_config = program_config  # seeded program policy facts

    @requires_role("coordination")
    def validate(self, activity_id: str, decision: str, justification: str = "") -> dict[str, object]:
        """Records coordination's decision, refusing to accept ineligible activities.

        Args:
            activity_id (str): Activity under validation.
            decision (str): "accepted" or "rejected".
            justification (str): Reason for a rejection, shown to the Student. Required when rejecting.

        Returns:
            validation_result (dict[str, object]): {"activity_id", "status", "score"}.
        """
        activity = self.store.get_activity(activity_id=activity_id)

        if decision == "rejected":
            has_justification = bool(justification and justification.strip())
            if not has_justification:
                raise ValueError(f"Cannot reject activity {activity_id} without a justification.")
            self.store.update_activity_status(
                activity_id=activity_id, status="rejected", score=0.0, justification=justification
            )
            return {"activity_id": activity_id, "status": "rejected", "score": 0.0}

        eligibility = check_eligibility(activity=activity, program_config=self.program_config)
        if not eligibility.get("verdict"):
            failing_conditions = [name for name, holds in eligibility.get("conditions").items() if not holds]
            raise ValueError(
                f"Cannot accept ineligible activity {activity_id}: failing conditions {failing_conditions}"
            )

        score = compute_score(activity=activity, program_config=self.program_config)
        self.store.update_activity_status(activity_id=activity_id, status="accepted", score=score)
        return {"activity_id": activity_id, "status": "accepted", "score": score}


@dataclass
class EligibilityCondition:
    """Explains one condition used to decide creditable activity eligibility."""

    code: str
    is_met: bool
    message: str


@dataclass
class EligibilityPreview:
    """Summarizes whether a creditable activity can generate credits."""

    activity_id: str
    is_eligible: bool
    conditions: list[EligibilityCondition]


def preview_creditable_activity_eligibility(
    activity_id: str, store: object = None, program_config: dict = None
) -> EligibilityPreview:
    """Infers eligibility conditions for a creditable activity.

    Args:
        activity_id (str): Creditable activity identifier.
        store (object): Optional store.
        program_config (dict): Optional config.

    Returns:
        eligibility_preview (EligibilityPreview): Eligibility result with condition details.
    """
    if store is None:
        from data.validation import ActivityStore
        store = ActivityStore()
    if program_config is None:
        from data.program_config import ProgramConfigStore
        program_config = ProgramConfigStore(use_firestore=True).get()

    activity = store.get_activity(activity_id)
    eligibility = check_eligibility(activity=activity, program_config=program_config)
    
    conditions_map = eligibility.get("conditions", {})
    conditions_list = []

    # 1. within_course_period
    within_period = conditions_map.get("within_course_period", False)
    conditions_list.append(
        EligibilityCondition(
            code="within_course_period" if within_period else "outside_course_period",
            is_met=within_period,
            message="Atividade realizada dentro do período de curso." if within_period else "Atividade fora do período de curso."
        )
    )

    # 2. has_proof
    has_proof = conditions_map.get("has_proof", False)
    conditions_list.append(
        EligibilityCondition(
            code="has_proof" if has_proof else "missing_proof",
            is_met=has_proof,
            message="Comprovante de atividade anexado." if has_proof else "Comprovante da atividade ausente."
        )
    )

    # 3. type_active
    type_active = conditions_map.get("type_active", False)
    conditions_list.append(
        EligibilityCondition(
            code="type_active" if type_active else "inactive_type",
            is_met=type_active,
            message="Tipo de atividade ativo no programa." if type_active else "Tipo de atividade inativo ou não cadastrado no programa."
        )
    )

    # 4. within_category_limit
    within_limit = conditions_map.get("within_category_limit", False)
    conditions_list.append(
        EligibilityCondition(
            code="within_limit" if within_limit else "limit_exceeded",
            is_met=within_limit,
            message="Atividade dentro dos limites de créditos da categoria." if within_limit else "Limite de créditos para a categoria excedido."
        )
    )

    return EligibilityPreview(
        activity_id=activity_id,
        is_eligible=eligibility.get("verdict", False),
        conditions=conditions_list
    )
