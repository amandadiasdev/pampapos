"""Seeds demo data for local PampaPós usage.

Writes deterministic Firestore documents covering the main UI flows: students,
advisors, study plans, milestones, credits, productions, requests, defense
records, final version, and program configuration.
"""

from copy import deepcopy
import sys
from pathlib import Path

# Add the backend directory to sys.path so we can import internal modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data.firebase import get_db
from data.program_config import DEFAULT_PROGRAM_CONFIG

DEMO_REGULAR_ENROLLMENT = "2026000001"
DEMO_SPECIAL_ENROLLMENT = "2026000002"
DEMO_RAFAELA_ADVISEE_ENROLLMENT = "2026000003"
DEMO_ON_TRACK_ENROLLMENT = "2026000004"


def set_document(collection: str, document_id: str, payload: dict) -> None:
    """Writes one deterministic document to Firestore.

    Args:
        collection (str): Firestore collection name.
        document_id (str): Firestore document identifier.
        payload (dict): Document payload.

    Returns:
        None.
    """
    db = get_db()
    db.collection(collection).document(document_id).set(payload)
    print(f"Seeded {collection}/{document_id}")


def seed_program_config() -> None:
    """Writes the current program configuration defaults.

    Args:
        None.

    Returns:
        None.
    """
    set_document(collection="program_config", document_id="current", payload=deepcopy(DEFAULT_PROGRAM_CONFIG))


def seed_advisors() -> None:
    """Writes demo advisors.

    Args:
        None.

    Returns:
        None.
    """
    set_document(
        collection="advisors",
        document_id="advisor-amanda",
        payload={"advisor_id": "advisor-amanda", "name": "Helena Prado", "email": "helena@example.com"},
    )
    set_document(
        collection="advisors",
        document_id="advisor-rafaela",
        payload={"advisor_id": "advisor-rafaela", "name": "Marcos Vidal", "email": "marcos@example.com"},
    )


def seed_students() -> None:
    """Writes demo regular and special students.

    Args:
        None.

    Returns:
        None.
    """
    set_document(
        collection="students",
        document_id=DEMO_REGULAR_ENROLLMENT,
        payload={
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "name": "Marina Costa",
            "regime": "regular",
            "advisor_id": "advisor-amanda",
            "co_advisor_ids": ["advisor-rafaela"],
            "special_course_names": [],
            "situation": "regular",
        },
    )
    set_document(
        collection="students",
        document_id=DEMO_SPECIAL_ENROLLMENT,
        payload={
            "enrollment": DEMO_SPECIAL_ENROLLMENT,
            "name": "Lucas Pereira",
            "regime": "special",
            "advisor_id": "",
            "co_advisor_ids": [],
            "special_course_names": ["Computação em Nuvem", "Engenharia de Software Seguro"],
            "situation": "regular",
        },
    )
    set_document(
        collection="students",
        document_id=DEMO_RAFAELA_ADVISEE_ENROLLMENT,
        payload={
            "enrollment": DEMO_RAFAELA_ADVISEE_ENROLLMENT,
            "name": "Bianca Martins",
            "regime": "regular",
            "advisor_id": "advisor-rafaela",
            "co_advisor_ids": [],
            "special_course_names": [],
            "situation": "in_extension",
        },
    )
    set_document(
        collection="students",
        document_id=DEMO_ON_TRACK_ENROLLMENT,
        payload={
            "enrollment": DEMO_ON_TRACK_ENROLLMENT,
            "name": "Julia Santos",
            "regime": "regular",
            "advisor_id": "advisor-amanda",
            "co_advisor_ids": [],
            "special_course_names": [],
            "situation": "regular",
        },
    )



def seed_work_plan() -> None:
    """Writes a demo study plan, stages, and tasks.

    Args:
        None.

    Returns:
        None.
    """
    set_document(
        collection="work_plans",
        document_id="demo-work-plan",
        payload={
            "work_plan_id": "demo-work-plan",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "title": "Plano de estudos",
            "study_plan": {
                "course_name": "Mestrado Profissional em Engenharia de Software",
                "research_line": "Engenharia de Software Aplicada",
                "entry_semester": "2026/1",
                "expected_completion_semester": "2028/1",
                "planned_activities": [
                    {
                        "name": "Otimização e Complexidade de Algoritmos",
                        "credits": 4,
                        "expected_semester": "2026/2",
                    },
                    {"name": "Engenharia de Software Experimental", "credits": 4, "expected_semester": "2027/1"},
                    {"name": "Desenvolvimento de Software", "credits": 4, "expected_semester": "2027/1"},
                    {"name": "Exame de Qualificação", "credits": 0, "expected_semester": "2027/2"},
                    {"name": "Defesa de Dissertação", "credits": 0, "expected_semester": "2028/1"},
                ],
                "other_activities": [
                    {"title": "Revisão sistemática", "is_done": False},
                    {"title": "M.V.P. de ferramenta", "is_done": False},
                    {"title": "Avaliação experimental", "is_done": False},
                ],
                "target_venues": ["Simpósio Brasileiro de Engenharia de Software"],
                "research_theme": "Acompanhamento acadêmico em programas de pós-graduação",
            },
        },
    )
    set_document(
        collection="work_plan_stages",
        document_id="demo-stage-literature",
        payload={
            "stage_id": "demo-stage-literature",
            "work_plan_id": "demo-work-plan",
            "title": "Revisão bibliográfica",
        },
    )
    set_document(
        collection="work_plan_stages",
        document_id="demo-stage-experiments",
        payload={"stage_id": "demo-stage-experiments", "work_plan_id": "demo-work-plan", "title": "Experimentos"},
    )
    set_document(
        collection="work_plan_tasks",
        document_id="demo-task-literature",
        payload={
            "task_id": "demo-task-literature",
            "stage_id": "demo-stage-literature",
            "title": "Mapear trabalhos relacionados",
            "status": "closed",
        },
    )
    set_document(
        collection="work_plan_tasks",
        document_id="demo-task-prototype",
        payload={
            "task_id": "demo-task-prototype",
            "stage_id": "demo-stage-experiments",
            "title": "Executar protótipo experimental",
            "status": "pending",
        },
    )
    set_document(
        collection="work_plans",
        document_id="demo-work-plan-rafaela",
        payload={
            "work_plan_id": "demo-work-plan-rafaela",
            "enrollment": DEMO_RAFAELA_ADVISEE_ENROLLMENT,
            "title": "Plano de estudos",
            "study_plan": {
                "course_name": "Mestrado Profissional em Engenharia de Software",
                "research_line": "Metodologias e Tecnologias para Engenharia de Software",
                "entry_semester": "2026/1",
                "expected_completion_semester": "2028/1",
                "planned_activities": [
                    {
                        "name": "Otimização e Complexidade de Algoritmos",
                        "credits": 4,
                        "expected_semester": "2026/2",
                    },
                    {"name": "Engenharia de Software Experimental", "credits": 4, "expected_semester": "2027/1"},
                    {"name": "Exame de Qualificação", "credits": 0, "expected_semester": "2027/2"},
                    {"name": "Defesa de Dissertação", "credits": 0, "expected_semester": "2028/1"},
                ],
                "other_activities": [
                    {"title": "Escrita da dissertação", "is_done": False},
                    {"title": "Escrita de artigo", "is_done": False},
                ],
                "target_venues": ["IEEE Software"],
                "research_theme": "Ferramentas de apoio à qualificação em engenharia de software",
            },
        },
    )
    set_document(
        collection="work_plan_stages",
        document_id="demo-stage-rafaela-writing",
        payload={
            "stage_id": "demo-stage-rafaela-writing",
            "work_plan_id": "demo-work-plan-rafaela",
            "title": "Escrita da qualificação",
        },
    )
    set_document(
        collection="work_plan_tasks",
        document_id="demo-task-rafaela-qualification",
        payload={
            "task_id": "demo-task-rafaela-qualification",
            "stage_id": "demo-stage-rafaela-writing",
            "title": "Consolidar texto para banca de qualificação",
            "status": "reported_done",
        },
    )


def seed_credits_and_milestones() -> None:
    """Writes demo credits and academic milestones.

    Args:
        None.

    Returns:
        None.
    """
    credits = [
        ("demo-credit-g1", {"enrollment": DEMO_REGULAR_ENROLLMENT, "source": "course", "group": "I", "amount": 6.0}),
        ("demo-credit-g2", {"enrollment": DEMO_REGULAR_ENROLLMENT, "source": "course", "group": "II", "amount": 6.0}),
        ("demo-credit-g3", {"enrollment": DEMO_REGULAR_ENROLLMENT, "source": "course", "group": "III", "amount": 4.0}),
        (
            "demo-credit-production",
            {"enrollment": DEMO_REGULAR_ENROLLMENT, "source": "production", "group": None, "amount": 8.0},
        ),
        (
            "demo-credit-rafaela-g1",
            {"enrollment": DEMO_RAFAELA_ADVISEE_ENROLLMENT, "source": "course", "group": "I", "amount": 6.0},
        ),
    ]
    for document_id, payload in credits:
        set_document(collection="credits", document_id=document_id, payload=payload)

    milestones = [
        ("qualification", "approved"),
        ("progress_seminar", "approved"),
        ("teaching_internship", "approved"),
        ("proficiency", "approved"),
    ]
    for kind, status in milestones:
        set_document(
            collection="milestones",
            document_id=f"{DEMO_REGULAR_ENROLLMENT}:{kind}",
            payload={"enrollment": DEMO_REGULAR_ENROLLMENT, "kind": kind, "status": status},
        )
    set_document(
        collection="milestones",
        document_id=f"{DEMO_RAFAELA_ADVISEE_ENROLLMENT}:qualification",
        payload={"enrollment": DEMO_RAFAELA_ADVISEE_ENROLLMENT, "kind": "qualification", "status": "pending"},
    )


def seed_productions() -> None:
    """Writes demo venues, metrics, and productions.

    Args:
        None.

    Returns:
        None.
    """
    set_document(
        collection="venues",
        document_id="demo-venue-sbes",
        payload={
            "name": "Simpósio Brasileiro de Engenharia de Software",
            "kind": "event",
            "issn": "0100-0000",
            "observation": "",
            "assessments": {"qualis": "A4"},
        },
    )
    set_document(
        collection="venues",
        document_id="demo-venue-jss",
        payload={
            "name": "Journal of Software Systems",
            "kind": "journal",
            "issn": "1234-5678",
            "observation": "",
            "assessments": {"qualis": "A2"},
        },
    )
    metrics = {
        "qualis": {"name": "Qualis", "anchor": "venue", "value_kind": "level"},
        "fwci": {"name": "FWCI", "anchor": "production", "value_kind": "numeric"},
        "cited_by_count": {"name": "Citações", "anchor": "production", "value_kind": "numeric"},
        "percentile": {"name": "Percentil de citações", "anchor": "production", "value_kind": "numeric"},
    }
    for metric_id, payload in metrics.items():
        set_document(collection="relevance_metrics", document_id=metric_id, payload=payload)

    set_document(
        collection="productions",
        document_id="demo-production-accepted",
        payload={
            "student_id": DEMO_REGULAR_ENROLLMENT,
            "title": "Inference Rules for Academic Monitoring",
            "year": 2026,
            "venue_id": "demo-venue-sbes",
            "proof_path": "storage/proofs/demo-accepted.pdf",
            "observation": "Produção aceita para demonstração.",
            "assessments": {"qualis": "A4"},
            "status": "accepted",
            "score": 3.0,
            "justification": "",
        },
    )
    set_document(
        collection="productions",
        document_id="demo-production-pending",
        payload={
            "student_id": DEMO_REGULAR_ENROLLMENT,
            "title": "A Dashboard for Graduate Program Coordination",
            "year": 2026,
            "venue_id": "demo-venue-jss",
            "proof_path": "storage/proofs/demo-pending.pdf",
            "observation": "Produção pendente para validação da coordenação.",
            "assessments": {"qualis": "A2", "fwci": 1.2},
            "status": "pending",
            "justification": "",
        },
    )
    set_document(
        collection="productions",
        document_id="demo-production-rafaela-pending",
        payload={
            "student_id": DEMO_RAFAELA_ADVISEE_ENROLLMENT,
            "title": "Replication Package for Software Engineering Studies",
            "year": 2026,
            "venue_id": "demo-venue-sbes",
            "proof_path": "storage/proofs/demo-rafaela-pending.pdf",
            "observation": "Produção do orientando da Rafaela aguardando validação.",
            "assessments": {"qualis": "A4"},
            "status": "pending",
            "justification": "",
        },
    )


def seed_requests_and_defense() -> None:
    """Writes demo requests, examining board, defense record, and final version.

    Args:
        None.

    Returns:
        None.
    """
    set_document(
        collection="deadline_extensions",
        document_id="demo-deadline-extension",
        payload={
            "deadline_extension_id": "demo-deadline-extension",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "justification": "Experimentos exigiram nova rodada de coleta.",
            "advisor_opinion": "Favorável.",
            "updated_study_plan": "Concluir experimentos e escrita final no próximo semestre.",
            "status": "pending_coordination_decision",
            "decision_reason": "",
            "created_at": "2026-06-01T12:00:00+00:00",
            "decided_at": None,
        },
    )
    set_document(
        collection="deadline_extensions",
        document_id="demo-deadline-extension-rafaela",
        payload={
            "deadline_extension_id": "demo-deadline-extension-rafaela",
            "enrollment": DEMO_RAFAELA_ADVISEE_ENROLLMENT,
            "justification": "Coleta com participantes ainda está em andamento.",
            "advisor_opinion": "",
            "updated_study_plan": "Finalizar coleta, analisar dados e submeter qualificação no próximo período.",
            "status": "pending_advisor_opinion",
            "decision_reason": "",
            "created_at": "2026-06-10T12:00:00+00:00",
            "decided_at": None,
        },
    )
    set_document(
        collection="enrollment_locks",
        document_id="demo-enrollment-lock",
        payload={
            "enrollment_lock_id": "demo-enrollment-lock",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "justification": "Motivo pessoal.",
            "start_date": "2026-08-01",
            "end_date": "2026-12-01",
            "status": "pending_coordination_decision",
            "decision_reason": "",
            "decided_at": None,
        },
    )
    set_document(
        collection="leaves",
        document_id="demo-leave",
        payload={
            "leave_id": "demo-leave",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "justification": "Licença saúde.",
            "start_date": "2026-08-01",
            "end_date": "2026-08-31",
            "status": "granted",
            "counts_against_deadline": False,
            "decision_reason": "Aprovado pelo Conselho.",
            "decided_at": "2026-06-15T12:00:00+00:00",
        },
    )
    members = [
        {"name": "Amanda Dias", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
        {"name": "Rafaela Silva", "institution": "UNIPAMPA", "is_external": False, "has_doctorate": True},
        {"name": "Carlos Mendes", "institution": "UFSM", "is_external": True, "has_doctorate": True},
    ]
    set_document(
        collection="examining_boards",
        document_id="demo-examining-board",
        payload={
            "examining_board_id": "demo-examining-board",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "kind": "defense",
            "chair_advisor_id": "advisor-amanda",
            "members": members,
            "created_at": "2026-06-01T12:00:00+00:00",
        },
    )
    set_document(
        collection="defense_records",
        document_id="demo-defense-record",
        payload={
            "defense_record_id": "demo-defense-record",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "examining_board_id": "demo-examining-board",
            "scheduled_date": "2026-11-10",
            "result": "approved",
            "recorded_at": "2026-11-10T18:00:00+00:00",
        },
    )
    set_document(
        collection="final_versions",
        document_id="demo-final-version",
        payload={
            "final_version_id": "demo-final-version",
            "enrollment": DEMO_REGULAR_ENROLLMENT,
            "proof_path": "storage/proofs/demo-final-version.pdf",
            "status": "delivered",
            "delivered_at": "2026-12-01T12:00:00+00:00",
        },
    )


def seed_demo_data() -> None:
    """Writes all demo data groups.

    Args:
        None.

    Returns:
        None.
    """
    seed_program_config()
    seed_advisors()
    seed_students()
    seed_work_plan()
    seed_credits_and_milestones()
    seed_productions()
    seed_requests_and_defense()


if __name__ == "__main__":
    seed_demo_data()
