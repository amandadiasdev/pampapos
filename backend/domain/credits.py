"""Domain entities and operations for credit counting.

Credits accumulate from two sources: courses (disciplinas) and productions.
Persistence goes only through the data-layer interface; this module is pure logic.
"""

from dataclasses import dataclass
from enum import Enum


class CourseGroup(str, Enum):
    I = "I"
    II = "II"
    III = "III"
    IV = "IV"


@dataclass
class Credit:
    source: str
    group: CourseGroup | None
    amount: float


def total_credits(credits: list[Credit]) -> float:
    """Sums the amount of all credits regardless of source.

    Args:
        credits (list[Credit]): All credits registered for a student.

    Returns:
        total (float): Sum of every credit amount.
    """
    total = 0.0
    for credit in credits:
        total += credit.amount
    return total


def credits_from_courses(credits: list[Credit]) -> float:
    """Sums only credits whose source is 'course'.

    Args:
        credits (list[Credit]): All credits registered for a student.

    Returns:
        course_total (float): Sum of amounts where source == 'course'.
    """
    total = 0.0
    for credit in credits:
        if credit.source == "course":
            total += credit.amount
    return total


def credits_by_group(credits: list[Credit]) -> dict[str, float]:
    """Groups course credits by their CourseGroup and sums each group's amount.

    Production credits (group is None) are excluded.

    Args:
        credits (list[Credit]): All credits registered for a student.

    Returns:
        by_group (dict[str, float]): Mapping of group name to total amount.
    """
    grouped_credits: dict[str, float] = {}
    for credit in credits:
        if credit.source == "course":
            group_name = credit.group.value
            if group_name not in grouped_credits:
                grouped_credits[group_name] = 0.0
            grouped_credits[group_name] += credit.amount
    return grouped_credits
