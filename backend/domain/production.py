"""Domain entities and operations for Production and Venue registration.

A Production is the bibliographic/technical subtype of CreditableActivity; a
Venue carries venue-anchored relevance assessments inherited by its Productions.
Persistence goes only through the data-layer interface received as a parameter.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

VENUE_KINDS = {"event", "journal"}


@dataclass
class Venue:
    """Event or journal where a Production appears, with venue-anchored assessments."""

    venue_id: str
    name: str
    kind: str
    issn: str = ""
    observation: str = ""
    assessments: dict[str, object] = field(default_factory=dict)


@dataclass
class CreditableActivity:
    """Umbrella class representing any activity that can generate credits."""

    student_id: str
    title: str
    year: int
    proof_path: str
    observation: str
    type: str
    status: str = "pending"
    score: float = 0.0
    justification: str = ""


@dataclass
class Production(CreditableActivity):
    """A student's bibliographic or technical output, registered for credit."""

    venue_id: str = ""
    assessments: dict[str, object] = field(default_factory=dict)


def register_production(
    store: object,
    student_id: str,
    title: str,
    year: int,
    venue_id: str,
    proof_path: str,
    observation: str,
    production_assessments: dict[str, object] | None = None,
) -> str:
    """Validates and persists a new Production, merging venue- and production-anchored assessments.

    Args:
        store (object): Data-layer interface with save_production and get_venue.
        student_id (str): Enrollment of the owning Student.
        title (str): Production title (must be non-empty).
        year (int): Publication/submission year (must be within the course period).
        venue_id (str): Identifier of the registered Venue.
        proof_path (str): Disk path to the stored proof file.
        observation (str): Free-text qualitative nuance no metric captures.
        production_assessments (dict[str, object] | None): Production-anchored
            metrics keyed by metric_id (e.g. fwci), merged over the venue's.

    Returns:
        production_id (str): Identifier assigned by the data layer.
    """
    if not title:
        raise ValueError("O título da produção não pode estar vazio.")

    if not proof_path:
        raise ValueError("O comprovante da produção é obrigatório.")

    if year < 2000:
        raise ValueError("O ano informado está fora do período de curso do discente.")

    venue = store.get_venue(venue_id)

    # Venue-anchored assessments (e.g. Qualis) are inherited; production-anchored
    # ones (e.g. FWCI) are merged on top, keyed by their own metric_id.
    merged_assessments = {**venue.assessments, **(production_assessments or {})}

    production = Production(
        student_id=student_id,
        title=title,
        year=year,
        proof_path=proof_path,
        observation=observation,
        type="publication",
        venue_id=venue_id,
        assessments=merged_assessments,
        status="pending",
    )

    return store.save_production(production)


def register_creditable_activity(
    store: object,
    student_id: str,
    title: str,
    year: int,
    proof_path: str,
    observation: str,
    activity_type: str,
) -> str:
    """Validates and persists a new generic CreditableActivity.

    Args:
        store (object): Data-layer interface with save_production.
        student_id (str): Enrollment of the owning Student.
        title (str): Activity title (must be non-empty).
        year (int): Year of activity (must be within the course period).
        proof_path (str): Disk path to the stored proof file.
        observation (str): Free-text observation.
        activity_type (str): The type of the activity (must be active and not publication).

    Returns:
        activity_id (str): Identifier assigned by the data layer.
    """
    if not title:
        raise ValueError("O título da atividade não pode estar vazio.")

    if not proof_path:
        raise ValueError("O comprovante da atividade é obrigatório.")

    if year < 2000:
        raise ValueError("O ano informado está fora do período de curso do discente.")

    if not activity_type or activity_type == "publication":
        raise ValueError("Tipo de atividade inválido para registro genérico.")

    activity = CreditableActivity(
        student_id=student_id,
        title=title,
        year=year,
        proof_path=proof_path,
        observation=observation,
        type=activity_type,
        status="pending",
    )

    return store.save_production(activity)



def register_venue(store: object, name: str, kind: str, issn: str = "", qualis: str = "", observation: str = "") -> str:
    """Validates and persists a Venue registered by Coordination, anchored with its Qualis.

    Args:
        store (object): Data-layer interface with save_venue.
        name (str): Venue name (must be non-empty).
        kind (str): Venue kind, one of "event" or "journal".
        issn (str): Optional ISSN, enabling later DOI matching by ISSN.
        qualis (str): The venue's Qualis band (a venue-anchored assessment). Optional:
            empty when the venue is not classified, so the production scores by its
            type alone, with no Qualis bonus.
        observation (str): Coordination's free-text note about the venue, used to
            explain the context when no Qualis applies.

    Returns:
        venue_id (str): Identifier assigned by the data layer.
    """
    if not name:
        raise ValueError("O nome do veículo não pode estar vazio.")

    if kind not in VENUE_KINDS:
        raise ValueError(f"Tipo de veículo inválido: '{kind}'. Use 'event' ou 'journal'.")

    assessments = {"qualis": qualis} if qualis else {}
    venue = Venue(venue_id="", name=name, kind=kind, issn=issn, observation=observation, assessments=assessments)
    return store.save_venue(venue)


def update_venue(
    store: object,
    venue_id: str,
    name: str,
    kind: str,
    issn: str = "",
    qualis: str = "",
    observation: str = "",
) -> Venue:
    """Validates and updates an existing Venue in persistence.

    Args:
        store (object): Data-layer interface with get_venue and update_venue.
        venue_id (str): Identifier of the venue being edited.
        name (str): Venue name.
        kind (str): Venue kind, one of "event" or "journal".
        issn (str): Optional ISSN.
        qualis (str): Venue Qualis band; empty means no Qualis assigned.
        observation (str): Optional coordination note used when qualis is absent.

    Returns:
        venue (Venue): The persisted Venue with updated fields.
    """
    if not name:
        raise ValueError("O nome do veículo não pode estar vazio.")

    if kind not in VENUE_KINDS:
        raise ValueError(f"Tipo de veículo inválido: '{kind}'. Use 'event' ou 'journal'.")

    assessments = {"qualis": qualis} if qualis else {}
    venue = Venue(
        venue_id=venue_id,
        name=name,
        kind=kind,
        issn=issn,
        observation=observation,
        assessments=assessments,
    )
    store.update_venue(venue)
    return venue


def parse_openalex_work(work: dict) -> dict[str, object]:
    """Normalizes an OpenAlex work payload into our bibliographic + metric shape.

    Args:
        work (dict): A single work object returned by the OpenAlex API.

    Returns:
        parsed (dict[str, object]): {"title", "year", "issn", "venue_name",
            "production_assessments"}. Production-anchored metrics (fwci,
            cited_by_count, percentile) are included only when present.
    """
    source = work.get("primary_location", {}).get("source") or {}

    production_assessments: dict[str, object] = {}
    fwci = work.get("fwci")
    if fwci is not None:
        production_assessments["fwci"] = fwci
    cited_by_count = work.get("cited_by_count")
    if cited_by_count is not None:
        production_assessments["cited_by_count"] = cited_by_count
    percentile = (work.get("citation_normalized_percentile") or {}).get("value")
    if percentile is not None:
        production_assessments["percentile"] = percentile

    parsed = {
        "title": work.get("title"),
        "year": work.get("publication_year"),
        "issn": source.get("issn_l"),
        "venue_name": source.get("display_name"),
        "production_assessments": production_assessments,
    }
    return parsed


def lookup_production_by_doi(store: object, doi: str, fetch: Callable[[str], dict]) -> dict[str, object]:
    """Fetches a work by DOI, parses it, and matches a registered Venue by ISSN.

    Args:
        store (object): Data-layer interface with get_venue_by_issn.
        doi (str): DOI of the production to look up.
        fetch (Callable[[str], dict]): Function that returns the OpenAlex work for a DOI.

    Returns:
        parsed (dict[str, object]): The parsed work plus "venue_id", set to the
            matched Venue's id or None when no registered Venue shares the ISSN.
    """
    work = fetch(doi)
    parsed = parse_openalex_work(work)

    matched_venue = store.get_venue_by_issn(parsed.get("issn")) if parsed.get("issn") else None
    parsed["venue_id"] = matched_venue.venue_id if matched_venue else None
    return parsed
