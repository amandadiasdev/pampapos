"""Program configuration persistence with current master's defaults."""

from copy import deepcopy

DEFAULT_PROGRAM_CONFIG: dict[str, object] = {
    "active_types": ["publication"],
    "enrollment_digits": 10,
    "scores_by_type": {"publication": 2.0},
    "score_bonus_by_qualis": {"A1": 2.0, "A2": 1.5, "A4": 1.0},
    "production_credit_limits": {
        "max_total": 12,
        "max_unrestricted_qualis": 4,
        "max_technological_by_category": 1,
    },
    "min_total": 24,
    "min_from_courses": 12,
    "min_per_group": {"I": 4, "II": 4},
    "teaching_internship_credits": {"min": 1, "max": 4},
    "remaining_credits": 12,
    "course_catalog_by_group": {
        "I": [
            {"name": "Computação em Nuvem", "credits": 4},
            {"name": "Otimização e Complexidade de Algoritmos", "credits": 4},
            {"name": "Programabilidade de Infraestruturas de Rede", "credits": 4},
            {"name": "Projeto e Desenvolvimento de Programas Paralelos", "credits": 4},
            {"name": "Segurança de Sistemas", "credits": 4},
        ],
        "II": [
            {"name": "Desenvolvimento de Software", "credits": 4},
            {"name": "Engenharia de Software Aplicada a Sistemas Embarcados", "credits": 4},
            {"name": "Engenharia de Software Seguro", "credits": 4},
            {"name": "Interação Humano-Computador no Desenvolvimento de Software", "credits": 4},
            {"name": "Laboratório de Projetos de Engenharia de Software Inteligente", "credits": 4},
            {"name": "Modelagem de Software", "credits": 4},
            {"name": "Técnicas de Leitura de Artefatos de Software", "credits": 2},
            {"name": "Tópicos em Engenharia de Requisitos", "credits": 4},
            {"name": "Verificação e Validação de Software", "credits": 4},
            {"name": "Laboratório de Engenharia de Artefatos de Software", "credits": 4},
        ],
        "III": [
            {"name": "Engenharia de Software Experimental", "credits": 4},
            {"name": "Escrita e Revisão de Artigos", "credits": 4},
            {"name": "Laboratório de Análise Crítica", "credits": 4},
        ],
        "IV": [
            {"name": "Aprendizagem de Máquina Aplicada à Engenharia de Software", "credits": 4},
            {"name": "Engenharia de Sistemas de Detecção de Intrusões", "credits": 4},
            {"name": "Engenharia de Software Orientada a Agentes", "credits": 4},
            {"name": "Laboratório de Engenharia de Software Aplicada em Negócios I", "credits": 4},
            {"name": "Laboratório de Engenharia de Software Aplicada em Negócios II", "credits": 4},
            {"name": "Laboratório de Inteligência Artificial Aplicada", "credits": 4},
            {"name": "Laboratório de Avaliação de Desempenho", "credits": 4},
            {"name": "Processamento de Linguagem Natural Aplicado à Engenharia de Software", "credits": 4},
            {"name": "Tópicos em Aprendizado Profundo", "credits": 2},
        ],
    },
    "qualis_levels": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"],
    "qualifying_qualis": ["A1", "A2", "A3", "A4"],
    "research_lines": [
        "Engenharia de Software Aplicada",
        "Metodologias e Tecnologias para Engenharia de Software",
    ],
    "defense_requirements": {
        "min_total_credits": 24,
        "min_course_credits": 12,
        "requires_progress_seminar": True,
        "requires_teaching_internship": True,
        "requires_proficiency": True,
        "requires_qualification": True,
        "accepts_patent": True,
        "min_doctors": 3,
        "min_external_members": 1,
        "requires_coadvisor_extra_member": True,
    },
    "progress_seminar": {
        "required": True,
        "min_presentations": 1,
        "min_credits": 1,
        "max_credits": 4,
        "hours_per_credit": 15,
        "effective_from_semester": "2025-2",
    },
    "situations_by_regime": {
        "regular": ["regular", "in_extension", "concluded", "dismissed"],
        "special": ["regular", "concluded", "dismissed"],
    },
    "student_regimes": {
        "regular": {
            "label": "Regular",
            "requires_advisor": True,
            "allows_work_plan": True,
            "allows_deadline_extension": True,
            "allows_enrollment_lock": True,
            "allows_leave": True,
            "allows_course_credit_reuse": True,
        },
        "special": {
            "label": "Especial",
            "requires_advisor": False,
            "allows_work_plan": False,
            "allows_deadline_extension": False,
            "allows_enrollment_lock": False,
            "allows_leave": False,
            "allows_course_credit_reuse": False,
        },
    },
    "faculty_accreditation": {
        "doctoral_degree_required": True,
        "evaluation_years": 4,
        "best_outputs_count": 4,
        "collaborator_min_score": 1.0,
        "permanent_min_score": 1.5,
        "qualifying_qualis": ["A1", "A2", "A3"],
        "score_by_qualis": {"A1": 1.0, "A2": 0.75, "A3": 0.5, "A4": 0.25},
        "patent_score": 1.0,
    },
    "scholarship_committee": {
        "min_members": 3,
        "requires_coordinator": True,
        "requires_faculty_representative": True,
        "requires_student_representative": True,
        "student_min_regular_years": 1,
    },
    "normative_instructions": [
        {
            "code": "IN II",
            "title": "Da Integralização dos Créditos",
            "summary": "Define créditos mínimos, grupos curriculares e demais condições de integralização.",
            "active": True,
        },
        {
            "code": "IN VI",
            "title": "Do Corpo Discente e do Processo Seletivo",
            "summary": "Define discente regular, discente especial e suas prerrogativas.",
            "active": True,
        },
    ],
}


class ProgramConfigStore:
    """Stores adjustable program policy parameters."""

    def __init__(self, use_firestore: bool = False) -> None:
        """Initializes the configuration store.

        Args:
            use_firestore (bool): Whether to read and write Firestore.

        Returns:
            None.
        """
        if use_firestore:
            from data.firebase import get_db

            self._db = get_db()
            self._memory_config: dict[str, object] | None = None
        else:
            self._db = None
            self._memory_config = deepcopy(DEFAULT_PROGRAM_CONFIG)

    def get(self) -> dict[str, object]:
        """Returns the active program configuration.

        Args:
            None.

        Returns:
            config (dict[str, object]): Program configuration merged over defaults.
        """
        config = deepcopy(DEFAULT_PROGRAM_CONFIG)
        if self._db is None:
            config.update(deepcopy(self._memory_config or {}))
            return config

        document = self._db.collection("program_config").document("current").get()
        if document.exists:
            config.update(document.to_dict() or {})
        return config

    def save(self, config: dict[str, object]) -> dict[str, object]:
        """Persists the active program configuration.

        Args:
            config (dict[str, object]): Program configuration values.

        Returns:
            saved_config (dict[str, object]): Configuration merged over defaults.
        """
        saved_config = deepcopy(DEFAULT_PROGRAM_CONFIG)
        saved_config.update(config)
        if self._db is None:
            self._memory_config = saved_config
            return saved_config

        self._db.collection("program_config").document("current").set(saved_config)
        return saved_config
