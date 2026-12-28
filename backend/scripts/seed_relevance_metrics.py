"""Seeds the relevance_metrics reference collection for the current program.

Each metric is anchored either at the Venue (its value is shared by every
Production in that venue, e.g. Qualis) or at the Production (its value is
specific to the single paper, e.g. FWCI). value_kind tells whether the value
is a level from a set or a raw number. Run once against the configured
Firestore project: ``uv run python -B scripts/seed_relevance_metrics.py``.
"""

from data.firebase import get_db

RELEVANCE_METRICS = {
    "qualis": {"name": "Qualis", "anchor": "venue", "value_kind": "level"},
    "fwci": {"name": "FWCI", "anchor": "production", "value_kind": "numeric"},
    "cited_by_count": {"name": "Citações", "anchor": "production", "value_kind": "numeric"},
    "percentile": {"name": "Percentil de citações", "anchor": "production", "value_kind": "numeric"},
}


def seed_relevance_metrics() -> None:
    """Writes each relevance metric as a document keyed by its metric_id."""
    db = get_db()
    for metric_id, fields in RELEVANCE_METRICS.items():
        db.collection("relevance_metrics").document(metric_id).set(fields)
        print(f"Seeded relevance metric '{metric_id}'.")


if __name__ == "__main__":
    seed_relevance_metrics()
