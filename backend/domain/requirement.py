"""Domain operations for configurable Requirements.

Requirement records bind typed academic conditions to a NormativeInstruction. This module validates the closed RequirementType vocabulary while leaving checklist evaluation to the logic engine.
"""

from typing import Any
from uuid import uuid4

REQUIREMENT_TYPES = {
    "minimum_total_credits",
    "minimum_course_credits",
    "minimum_group_credits",
    "milestone_approved",
    "production_with_min_relevance",
    "patent_or_production",
    "defense_approved",
    "final_version_delivered",
}


def create_requirement(
    normative_instruction_id: str,
    requirement_type: str,
    parameters: dict[str, Any],
    applies_to_events: list[str],
    stage_template_id: str | None = None,
) -> dict[str, Any]:
    """Creates an active Requirement configured by Coordination.

    Args:
        normative_instruction_id (str): Parent NormativeInstruction identifier.
        requirement_type (str): Closed RequirementType value.
        parameters (dict[str, Any]): Type-specific parameters.
        applies_to_events (list[str]): Academic events where this Requirement applies.
        stage_template_id (str | None): Optional related StageTemplate identifier.

    Returns:
        requirement (dict[str, Any]): Created Requirement.
    """
    if requirement_type not in REQUIREMENT_TYPES:
        raise ValueError(f"Unknown RequirementType: {requirement_type}")

    requirement = {
        "requirement_id": str(uuid4()),
        "normative_instruction_id": normative_instruction_id,
        "requirement_type": requirement_type,
        "parameters": parameters,
        "applies_to_events": applies_to_events,
        "stage_template_id": stage_template_id,
        "active": True,
    }
    return requirement


def seed_default_ppges_requirements(program_id: str) -> list[object]:
    """Creates editable default PPGES requirements for a program.

    Args:
        program_id (str): Program that receives default requirements.

    Returns:
        requirements (list[object]): Seeded normative requirements.
    """
    from data.normative_instructions import NormativeInstructionStore
    from data.requirements import RequirementStore
    from domain.normative_instruction import create_normative_instruction

    normative_store = NormativeInstructionStore()
    req_store = RequirementStore()

    normatives = normative_store.list(include_inactive=True)
    requirements = req_store.list(include_inactive=True)

    if requirements:
        return requirements

    seeded_requirements = []

    # IN II
    in2 = next((n for n in normatives if n.get("code") == "IN II"), None)
    if not in2:
        in2 = create_normative_instruction(
            code="IN II",
            title="Da Integralização dos Créditos",
            summary="Define créditos mínimos, grupos curriculares e demais condições de integralização.",
            effective_from="2026-1",
        )
        normative_store.save(in2)

    # IN III
    in3 = next((n for n in normatives if n.get("code") == "IN III"), None)
    if not in3:
        in3 = create_normative_instruction(
            code="IN III",
            title="Das Atividades Complementares",
            summary="Dispõe sobre atividades complementares e produções bibliográficas.",
            effective_from="2026-1",
        )
        normative_store.save(in3)

    # IN IV
    in4 = next((n for n in normatives if n.get("code") == "IN IV"), None)
    if not in4:
        in4 = create_normative_instruction(
            code="IN IV",
            title="Da Defesa de Dissertação",
            summary="Define exigências mínimas para defesa e conclusão do mestrado.",
            effective_from="2026-1",
        )
        normative_store.save(in4)

    # 1. Min total credits
    req1 = create_requirement(
        normative_instruction_id=in2["normative_instruction_id"],
        requirement_type="minimum_total_credits",
        parameters={"minimum": 24},
        applies_to_events=["conclusion"],
    )
    req1["normative_instruction_code"] = "IN II"
    req1["applies_to_regimes"] = ["regular"]
    req1["effective_from_semester"] = "2026-1"
    req_store.save(req1)
    seeded_requirements.append(req1)

    # 2. Min course credits
    req2 = create_requirement(
        normative_instruction_id=in2["normative_instruction_id"],
        requirement_type="minimum_course_credits",
        parameters={"minimum": 12},
        applies_to_events=["conclusion"],
    )
    req2["normative_instruction_code"] = "IN II"
    req2["applies_to_regimes"] = ["regular"]
    req2["effective_from_semester"] = "2026-1"
    req_store.save(req2)
    seeded_requirements.append(req2)

    # 3. Min group I credits
    req3 = create_requirement(
        normative_instruction_id=in2["normative_instruction_id"],
        requirement_type="minimum_group_credits",
        parameters={"group": "I", "minimum": 4},
        applies_to_events=["conclusion"],
    )
    req3["normative_instruction_code"] = "IN II"
    req3["applies_to_regimes"] = ["regular"]
    req3["effective_from_semester"] = "2026-1"
    req_store.save(req3)
    seeded_requirements.append(req3)

    # 4. Min group II credits
    req4 = create_requirement(
        normative_instruction_id=in2["normative_instruction_id"],
        requirement_type="minimum_group_credits",
        parameters={"group": "II", "minimum": 4},
        applies_to_events=["conclusion"],
    )
    req4["normative_instruction_code"] = "IN II"
    req4["applies_to_regimes"] = ["regular"]
    req4["effective_from_semester"] = "2026-1"
    req_store.save(req4)
    seeded_requirements.append(req4)

    # 5. Qualification milestone
    req5 = create_requirement(
        normative_instruction_id=in4["normative_instruction_id"],
        requirement_type="milestone_approved",
        parameters={"milestone": "qualification"},
        applies_to_events=["defense"],
    )
    req5["normative_instruction_code"] = "IN IV"
    req5["applies_to_regimes"] = ["regular"]
    req5["effective_from_semester"] = "2026-1"
    req_store.save(req5)
    seeded_requirements.append(req5)

    # 6. Proficiency milestone
    req6 = create_requirement(
        normative_instruction_id=in4["normative_instruction_id"],
        requirement_type="milestone_approved",
        parameters={"milestone": "proficiency"},
        applies_to_events=["defense", "conclusion"],
    )
    req6["normative_instruction_code"] = "IN IV"
    req6["applies_to_regimes"] = ["regular"]
    req6["effective_from_semester"] = "2026-1"
    req_store.save(req6)
    seeded_requirements.append(req6)

    # 7. Teaching internship milestone
    req7 = create_requirement(
        normative_instruction_id=in4["normative_instruction_id"],
        requirement_type="milestone_approved",
        parameters={"milestone": "teaching_internship"},
        applies_to_events=["defense", "conclusion"],
    )
    req7["normative_instruction_code"] = "IN IV"
    req7["applies_to_regimes"] = ["regular"]
    req7["effective_from_semester"] = "2026-1"
    req_store.save(req7)
    seeded_requirements.append(req7)

    # 8. Progress seminar milestone
    req8 = create_requirement(
        normative_instruction_id=in4["normative_instruction_id"],
        requirement_type="milestone_approved",
        parameters={"milestone": "progress_seminar"},
        applies_to_events=["defense"],
    )
    req8["normative_instruction_code"] = "IN IV"
    req8["applies_to_regimes"] = ["regular"]
    req8["effective_from_semester"] = "2026-1"
    req_store.save(req8)
    seeded_requirements.append(req8)

    # 9. Production with min relevance
    req9 = create_requirement(
        normative_instruction_id=in3["normative_instruction_id"],
        requirement_type="production_with_min_relevance",
        parameters={"min_qualis": "A4"},
        applies_to_events=["defense", "conclusion"],
    )
    req9["normative_instruction_code"] = "IN III"
    req9["applies_to_regimes"] = ["regular"]
    req9["effective_from_semester"] = "2026-1"
    req_store.save(req9)
    seeded_requirements.append(req9)

    # 10. Final version delivered
    req10 = create_requirement(
        normative_instruction_id=in4["normative_instruction_id"],
        requirement_type="final_version_delivered",
        parameters={},
        applies_to_events=["conclusion"],
    )
    req10["normative_instruction_code"] = "IN IV"
    req10["applies_to_regimes"] = ["regular"]
    req10["effective_from_semester"] = "2026-1"
    req_store.save(req10)
    seeded_requirements.append(req10)

    return seeded_requirements

