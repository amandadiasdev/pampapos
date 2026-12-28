from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from api.program_config import get_program_config
from data.credits import CreditStore
from domain.credits import Credit, CourseGroup, credits_by_group, credits_from_courses, total_credits

router = APIRouter()


class CreditIn(BaseModel):
    source: str
    group: str | None
    amount: float


class CreditOut(BaseModel):
    source: str
    group: str | None
    amount: float


class CreditSummaryOut(BaseModel):
    total: float
    from_courses: float
    by_group: dict[str, float]
    policy: dict[str, object]


def get_credit_store() -> CreditStore:
    """Dependency that returns the active CreditStore instance."""
    return CreditStore(use_firestore=True)


@router.post(
    "/students/{enrollment}/credits",
    response_model=CreditOut,
    status_code=status.HTTP_201_CREATED,
)
def add_credit(
    enrollment: str,
    body: CreditIn,
    store: CreditStore = Depends(get_credit_store),
) -> CreditOut:
    """Registers a new credit for the given student."""
    credit_data = {
        "source": body.source,
        "group": body.group,
        "amount": body.amount,
    }

    store.add(enrollment, credit_data)

    return CreditOut(
        source=body.source,
        group=body.group,
        amount=body.amount,
    )


@router.get("/students/{enrollment}/credits", response_model=CreditSummaryOut)
def get_credits(
    enrollment: str,
    store: CreditStore = Depends(get_credit_store),
    program_config: dict[str, object] = Depends(get_program_config),
) -> CreditSummaryOut:
    """Returns the total and per-group credit summary for a student."""
    stored_credits = store.list_for(enrollment)

    credits = [
        Credit(
            source=credit["source"],
            group=CourseGroup(credit["group"]) if credit.get("group") else None,
            amount=credit["amount"],
        )
        for credit in stored_credits
    ]

    return CreditSummaryOut(
        total=total_credits(credits),
        from_courses=credits_from_courses(credits),
        by_group=credits_by_group(credits),
        policy={
            "min_total": program_config.get("min_total", 0),
            "min_from_courses": program_config.get("min_from_courses", 0),
            "min_per_group": program_config.get("min_per_group", {}),
        },
    )
