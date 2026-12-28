"""Compatibility exports for activity fact assembly and default program policy."""

from data.program_config import DEFAULT_PROGRAM_CONFIG
from knowledge.activity_rules import assemble_activity_facts

PROGRAM_CONFIG: dict[str, object] = DEFAULT_PROGRAM_CONFIG

__all__ = ["assemble_activity_facts", "PROGRAM_CONFIG"]
