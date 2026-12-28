"""Domain logic for requirement-driven checklists."""


def is_requirement_applicable(student: dict, requirement: dict) -> bool:
    """Checks whether a Requirement applies to a Student."""
    if not requirement.get("active", True):
        return False

    if requirement.get("applies_to_regimes") and student.get("regime") not in requirement["applies_to_regimes"]:
        return False

    student_sem = student.get("entry_semester", "")
    req_sem = requirement.get("effective_from_semester", "")
    if req_sem and student_sem:
        if student_sem < req_sem and not requirement.get("applies_retroactively", False):
            return False

    return True


def is_requirement_fulfilled(requirement: dict, facts: list[tuple]) -> bool:
    """Determines if a requirement is fulfilled based on the assembled facts."""
    req_type = requirement.get("requirement_type")
    parameters = requirement.get("parameters") or {}
    
    fact_names = {fact[0] for fact in facts}
    
    if req_type == "minimum_total_credits":
        return "min_credits_met" in fact_names or "total_credits_ok" in fact_names
        
    elif req_type == "minimum_course_credits":
        return "min_credits_from_courses_met" in fact_names or "course_credits_ok" in fact_names
        
    elif req_type == "minimum_group_credits":
        return "credits_per_group_met" in fact_names or "groups_ok" in fact_names
        
    elif req_type == "milestone_approved":
        milestone = parameters.get("milestone", "")
        if milestone == "qualification":
            return "qualified" in fact_names or "qualification_approved" in fact_names
        elif milestone == "proficiency":
            return "proficiency_approved" in fact_names
        elif milestone == "teaching_internship":
            return "teaching_internship_done" in fact_names or "internship_done" in fact_names
        elif milestone == "progress_seminar":
            return "progress_seminar_presented" in fact_names or "seminar_presented" in fact_names
        else:
            return milestone in fact_names or f"{milestone}_approved" in fact_names
            
    elif req_type == "production_with_min_relevance":
        return "has_validated_activity" in fact_names or "qualis_a4_or_patent" in fact_names
        
    elif req_type == "patent_or_production":
        return "has_validated_activity" in fact_names or "qualis_a4_or_patent" in fact_names
        
    elif req_type == "defense_approved":
        return "defense_approved" in fact_names
        
    elif req_type == "final_version_delivered":
        return "final_version_delivered" in fact_names
        
    return req_type in fact_names


def get_requirement_human_details(requirement: dict) -> dict[str, str]:
    """Returns human-readable text, explanation and suggested action for a requirement."""
    req_type = requirement.get("requirement_type")
    parameters = requirement.get("parameters") or {}
    
    if req_type == "minimum_total_credits":
        min_credits = parameters.get("minimum", 24)
        return {
            "title": "Mínimo de Créditos Totais",
            "explanation": f"Exige um total de {min_credits} créditos acumulados.",
            "action": "Cursar disciplinas adicionais ou registrar produções/atividades creditáveis."
        }
    elif req_type == "minimum_course_credits":
        min_credits = parameters.get("minimum", 12)
        return {
            "title": "Mínimo de Créditos em Disciplinas",
            "explanation": f"Exige no mínimo {min_credits} créditos obtidos em disciplinas.",
            "action": "Concluir mais disciplinas regulares do programa."
        }
    elif req_type == "minimum_group_credits":
        group = parameters.get("group", "I")
        min_credits = parameters.get("minimum", 4)
        return {
            "title": f"Mínimo de Créditos no Grupo {group}",
            "explanation": f"Exige no mínimo {min_credits} créditos obtidos em disciplinas do Grupo {group}.",
            "action": f"Cursar disciplinas pertencentes ao Grupo {group}."
        }
    elif req_type == "milestone_approved":
        milestone = parameters.get("milestone", "")
        if milestone == "qualification":
            return {
                "title": "Exame de Qualificação",
                "explanation": "Aprovação obrigatória no exame de qualificação de mestrado.",
                "action": "Agendar e defender o projeto de qualificação com a banca."
            }
        elif milestone == "proficiency":
            return {
                "title": "Proficiência em Língua Estrangeira",
                "explanation": "Comprovação de proficiência em língua estrangeira homologada.",
                "action": "Apresentar certificado de proficiência à secretaria."
            }
        elif milestone == "teaching_internship":
            return {
                "title": "Estágio de Docência",
                "explanation": "Realização obrigatória do estágio de docência supervisionado.",
                "action": "Realizar o estágio de docência ou solicitar dispensa equivalente."
            }
        elif milestone == "progress_seminar":
            return {
                "title": "Seminário de Andamento",
                "explanation": "Apresentação de trabalho em seminário de andamento do PPGES.",
                "action": "Apresentar seu progresso no seminário de andamento anual."
            }
        else:
            milestone_name = milestone.replace("_", " ").title()
            return {
                "title": f"Marco: {milestone_name}",
                "explanation": f"Exige homologação do marco acadêmico: {milestone_name}.",
                "action": "Concluir os requisitos para a aprovação deste marco."
            }
    elif req_type == "production_with_min_relevance":
        min_qualis = parameters.get("min_qualis", "A4")
        return {
            "title": f"Artigo com Relevância Mínima {min_qualis}",
            "explanation": f"Exige publicação de artigo científico em veículo classificado como {min_qualis} ou superior.",
            "action": "Submeter e cadastrar um artigo aceito ou publicado no sistema."
        }
    elif req_type == "patent_or_production":
        return {
            "title": "Patente ou Artigo Qualificado",
            "explanation": "Exige patente registrada ou publicação de artigo em veículo qualificado.",
            "action": "Registrar patente ou cadastrar produção científica qualificada."
        }
    elif req_type == "defense_approved":
        return {
            "title": "Aprovação de Defesa",
            "explanation": "Aprovação oficial da banca na defesa pública da dissertação.",
            "action": "Agendar e realizar a defesa pública da dissertação de mestrado."
        }
    elif req_type == "final_version_delivered":
        return {
            "title": "Entrega da Versão Final",
            "explanation": "Entrega e homologação da versão final corrigida da dissertação.",
            "action": "Submeter a versão final da dissertação corrigida no sistema."
        }
    else:
        title = req_type.replace("_", " ").title()
        return {
            "title": title,
            "explanation": f"Exigência normativa do tipo {title}.",
            "action": "Realizar as ações para satisfazer esta exigência."
        }


def build_event_checklist(
    student: dict, requirements: list[dict], facts: list[tuple], event: str, include_not_applicable: bool = False
) -> list[dict]:
    """Builds a contextual checklist for an academic event."""
    checklist = []

    for req in requirements:
        if event not in req.get("applies_to_events", []):
            continue

        is_applicable = is_requirement_applicable(student, req)
        if not is_applicable and not include_not_applicable:
            continue

        status = "pending"
        if not is_applicable:
            status = "not_applicable"
        else:
            if is_requirement_fulfilled(req, facts):
                status = "fulfilled"

        checklist.append(
            {
                "requirement_id": req["requirement_id"],
                "status": status,
                "normative_instruction_code": req.get("normative_instruction_code", req.get("normative_instruction_id", "")),
                "normative_origin": req.get("normative_instruction_code", req.get("normative_instruction_id", "")),
            }
        )

    return checklist
