"""Consolidated rule base for the logic engine (integration seam, issue #8).

Each program policy is a named, documented clause resolved by the engine, never
an if/else chain in ``domain``. The activity policies (activity_eligibility,
output_scoring) live as declarative data in ``activity_rules`` (issue #7); this
module re-exports them as the single rule base the system queries, so consumers
import one stable name regardless of where a clause was authored.
"""

from knowledge.activity_rules import ACTIVITY_RULES
from knowledge.credit_rules import CREDIT_RULES
from knowledge.defense_rules import DEFENSE_RULES
from knowledge.integralization_rules import INTEGRALIZATION_RULES
from knowledge.situation_rules import SITUATION_RULES
from knowledge.milestone_rules import MILESTONE_RULES
from knowledge.academic_summary_rules import SUMMARY_RULES

RULE_BASE: list[tuple] = (
    list(ACTIVITY_RULES)
    + list(SITUATION_RULES)
    + list(CREDIT_RULES)
    + list(MILESTONE_RULES)
    + list(DEFENSE_RULES)
    + list(INTEGRALIZATION_RULES)
    + list(SUMMARY_RULES)
)
