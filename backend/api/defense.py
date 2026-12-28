"""FastAPI router for the defense-eligibility endpoint."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from api.program_config import get_program_config
from data.credits import CreditStore
from data.milestones import MilestoneStore
from data.productions import ProductionStore
from domain.credits import Credit, CourseGroup
from domain.defense_eligibility import check_defense_eligibility
from knowledge.credit_rules import assemble_credit_facts
from knowledge.milestone_rules import assemble_milestone_facts


class DefenseService:
    """Resolves defense eligibility for one enrollment through the domain layer.

    Uses the sprint-02 credit and milestone stores plus accepted sprint-01
    productions to build the fact base consumed by the inference engine.
    """

    def __init__(
        self, config: dict[str, object], credit_store: object, milestone_store: object, production_store: object
    ):
        self.credit_store = credit_store
        self.milestone_store = milestone_store
        self.production_store = production_store
        self.config = config

    def check(self, enrollment: str) -> dict:
        """Evaluates the IN-IV conditions for the given enrollment.

        Args:
            enrollment (str): The student's enrollment identifier.

        Returns:
            result (dict): {"verdict": bool, "conditions": {name: bool}}.
        """
        credit_facts = assemble_credit_facts(
            student_id=enrollment,
            credits=_load_credits(store=self.credit_store, enrollment=enrollment),
            program_config=self.config,
        )
        milestone_facts = assemble_milestone_facts(
            student_id=enrollment,
            milestones=self.milestone_store.list_by_enrollment(enrollment=enrollment),
        )
        result = check_defense_eligibility(
            student_id=enrollment,
            credit_facts=credit_facts,
            milestone_facts=milestone_facts,
            has_qualis_a4_or_patent=_has_qualifying_production(
                store=self.production_store,
                enrollment=enrollment,
                config=self.config,
            ),
        )
        return result


def _load_credits(store: object, enrollment: str) -> list[Credit]:
    """Loads persisted credits as domain Credit objects.

    Args:
        store (object): Store exposing list_for(enrollment).
        enrollment (str): Student enrollment identifier.

    Returns:
        credits (list[Credit]): Credits ready for fact assembly.
    """
    credits = [
        Credit(
            source=credit.get("source"),
            group=CourseGroup(credit.get("group")) if credit.get("group") else None,
            amount=credit.get("amount", 0.0),
        )
        for credit in store.list_for(enrollment=enrollment)
    ]
    return credits


def _has_qualifying_production(store: object, enrollment: str, config: dict[str, object]) -> bool:
    """Checks whether the student has an accepted Qualis A4-or-higher production.

    Args:
        store (object): Store exposing list_productions_by_student(student_id).
        enrollment (str): Student enrollment identifier.

    Returns:
        has_qualifying_production (bool): True when a qualifying production exists.
    """
    qualifying_qualis = set(config.get("qualifying_qualis", []))
    productions = store.list_productions_by_student(student_id=enrollment)
    has_qualifying_production = any(
        production.get("status") == "accepted" and production.get("assessments", {}).get("qualis") in qualifying_qualis
        for production in productions
    )
    return has_qualifying_production


class DefenseEligibilityResponse(BaseModel):
    """Response body for GET /students/{enrollment}/defense-eligibility."""

    eligible: bool
    conditions: dict[str, bool]


router = APIRouter()


def get_defense_service(config: dict[str, object] = Depends(get_program_config)):
    """FastAPI dependency that provides the defense eligibility service.

    Overridden in tests via app.dependency_overrides.

    Returns:
        service (DefenseService): Object with a check(enrollment: str) -> dict method.
    """
    return DefenseService(
        config=config,
        credit_store=CreditStore(use_firestore=True),
        milestone_store=MilestoneStore(use_firestore=True),
        production_store=ProductionStore(),
    )


@router.get(
    "/students/{enrollment}/defense-eligibility",
    response_model=DefenseEligibilityResponse,
)
def defense_eligibility(
    enrollment: str,
    service=Depends(get_defense_service),
) -> DefenseEligibilityResponse:
    """Returns the defense eligibility verdict and per-condition breakdown.

    Args:
        enrollment (str): The student's enrollment identifier.
        service: Injected defense service (real or stub in tests).

    Returns:
        DefenseEligibilityResponse: eligible flag and per-condition dict.
    """
    result = service.check(enrollment=enrollment)
    return DefenseEligibilityResponse(eligible=result.get("verdict"), conditions=result.get("conditions"))
