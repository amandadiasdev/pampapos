"""Tests for the Production/Venue registration slice at its external boundaries."""

import pytest

from domain.production import (
    Production,
    Venue,
    lookup_production_by_doi,
    parse_openalex_work,
    register_production,
    register_venue,
)

OPENALEX_WORK = {
    "title": "A study on inference engines",
    "publication_year": 2024,
    "fwci": 1.34,
    "cited_by_count": 12,
    "citation_normalized_percentile": {"value": 0.89},
    "primary_location": {
        "source": {
            "display_name": "Journal of Logic Programming",
            "issn_l": "1234-5678",
            "issn": ["1234-5678", "8765-4321"],
            "type": "journal",
        }
    },
}


class FakeProductionStore:
    """In-memory stand-in for the data layer (mocks live in tests only)."""

    def __init__(self):
        self.saved = []
        self.saved_venues = []

    def save_production(self, production: Production) -> str:
        self.saved.append(production)
        return f"prod-{len(self.saved)}"

    def save_venue(self, venue: Venue) -> str:
        self.saved_venues.append(venue)
        return f"venue-{len(self.saved_venues)}"

    def get_venue(self, venue_id: str) -> Venue:
        return Venue(venue_id=venue_id, name="SBES", kind="event", assessments={"qualis": "A4"})

    def get_venue_by_issn(self, issn: str) -> Venue | None:
        if issn == "1234-5678":
            return Venue(venue_id="venue-1", name="Journal of Logic Programming", kind="journal")
        return None


def test_register_production_starts_pending():
    store = FakeProductionStore()
    production_id = register_production(
        store=store,
        student_id="2026001",
        title="A study on inference engines",
        year=2026,
        venue_id="venue-1",
        proof_path="storage/proofs/paper.pdf",
        observation="",
    )
    assert production_id == "prod-1"
    saved = store.saved[0]
    assert saved.status == "pending"
    assert saved.proof_path == "storage/proofs/paper.pdf"


def test_registered_production_inherits_venue_anchored_assessments():
    store = FakeProductionStore()
    register_production(
        store=store,
        student_id="2026001",
        title="A study on inference engines",
        year=2026,
        venue_id="venue-1",
        proof_path="storage/proofs/paper.pdf",
        observation="",
    )
    saved = store.saved[0]
    assert saved.assessments.get("qualis") == "A4"


def test_registered_production_merges_production_and_venue_anchored_assessments():
    store = FakeProductionStore()
    register_production(
        store=store,
        student_id="2026001",
        title="A study on inference engines",
        year=2026,
        venue_id="venue-1",
        proof_path="storage/proofs/paper.pdf",
        observation="",
        production_assessments={"fwci": 1.34},
    )
    saved = store.saved[0]
    assert saved.assessments.get("qualis") == "A4"
    assert saved.assessments.get("fwci") == 1.34


def test_register_production_rejects_year_outside_course_period():
    store = FakeProductionStore()
    with pytest.raises(ValueError):
        register_production(
            store=store,
            student_id="2026001",
            title="Old paper",
            year=1999,
            venue_id="venue-1",
            proof_path="storage/proofs/paper.pdf",
            observation="",
        )


def test_register_production_requires_a_title():
    store = FakeProductionStore()
    with pytest.raises(ValueError):
        register_production(
            store=store,
            student_id="2026001",
            title="",
            year=2026,
            venue_id="venue-1",
            proof_path="storage/proofs/paper.pdf",
            observation="",
        )


def test_register_production_requires_proof_path():
    store = FakeProductionStore()
    with pytest.raises(ValueError):
        register_production(
            store=store,
            student_id="2026001",
            title="A study on inference engines",
            year=2026,
            venue_id="venue-1",
            proof_path="",
            observation="",
        )


def test_register_venue_returns_id_and_persists_fields():
    store = FakeProductionStore()
    venue_id = register_venue(
        store=store, name="Journal of Logic Programming", kind="journal", issn="1234-5678", qualis="A2"
    )
    assert venue_id == "venue-1"
    saved = store.saved_venues[0]
    assert saved.kind == "journal"
    assert saved.issn == "1234-5678"
    assert saved.assessments.get("qualis") == "A2"


def test_register_venue_requires_a_name():
    store = FakeProductionStore()
    with pytest.raises(ValueError):
        register_venue(store=store, name="", kind="journal", issn="", qualis="A2")


def test_register_venue_rejects_unknown_kind():
    store = FakeProductionStore()
    with pytest.raises(ValueError):
        register_venue(store=store, name="Some venue", kind="magazine", issn="", qualis="A2")


def test_register_venue_allows_missing_qualis():
    store = FakeProductionStore()
    venue_id = register_venue(store=store, name="Unclassified Journal", kind="journal", issn="", qualis="")
    assert venue_id == "venue-1"
    saved = store.saved_venues[0]
    assert "qualis" not in saved.assessments


def test_register_venue_keeps_observation_when_no_qualis():
    store = FakeProductionStore()
    register_venue(
        store=store,
        name="Unclassified Journal",
        kind="journal",
        qualis="",
        observation="Periódico novo, ainda sem classificação Qualis.",
    )
    saved = store.saved_venues[0]
    assert saved.observation == "Periódico novo, ainda sem classificação Qualis."


def test_parse_openalex_work_extracts_bibliographic_and_production_metrics():
    parsed = parse_openalex_work(OPENALEX_WORK)
    assert parsed["title"] == "A study on inference engines"
    assert parsed["year"] == 2024
    assert parsed["issn"] == "1234-5678"
    assert parsed["venue_name"] == "Journal of Logic Programming"
    assert parsed["production_assessments"]["fwci"] == 1.34
    assert parsed["production_assessments"]["cited_by_count"] == 12
    assert parsed["production_assessments"]["percentile"] == 0.89


def test_parse_openalex_work_handles_missing_metrics_and_source():
    parsed = parse_openalex_work({"title": "Recent paper", "publication_year": 2026})
    assert parsed["issn"] is None
    assert parsed["venue_name"] is None
    assert parsed["production_assessments"] == {}


def test_lookup_by_doi_matches_registered_venue_by_issn():
    store = FakeProductionStore()
    parsed = lookup_production_by_doi(store=store, doi="10.1145/123", fetch=lambda doi: OPENALEX_WORK)
    assert parsed["venue_id"] == "venue-1"
    assert parsed["production_assessments"]["fwci"] == 1.34


def test_lookup_by_doi_returns_no_venue_when_issn_unmatched():
    store = FakeProductionStore()
    work_unknown_venue = {**OPENALEX_WORK, "primary_location": {"source": {"issn_l": "0000-0000"}}}
    parsed = lookup_production_by_doi(store=store, doi="10.1145/123", fetch=lambda doi: work_unknown_venue)
    assert parsed["venue_id"] is None
