"""Domain operations for configurable NormativeInstructions.

NormativeInstruction records represent formal program norms maintained by Coordination. This module creates active records and keeps persistence in the data layer.
"""

from uuid import uuid4


def create_normative_instruction(code: str, title: str, summary: str, effective_from: str | None = None) -> dict:
    """Creates an active NormativeInstruction.

    Args:
        code (str): Normative code, such as IN IV.
        title (str): Normative title.
        summary (str): Human-readable summary.
        effective_from (str | None): Optional effective date or semester.

    Returns:
        normative_instruction (dict): Created normative instruction.
    """
    normative_instruction = {
        "normative_instruction_id": str(uuid4()),
        "code": code,
        "title": title,
        "summary": summary,
        "effective_from": effective_from,
        "active": True,
    }
    return normative_instruction
