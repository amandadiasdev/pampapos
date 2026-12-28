from aspects.alerts import emits_alerts


@emits_alerts
def record_milestone(
    enrollment: str,
    kind: str,
    status: str,
    store,
) -> dict:
    """Persists a milestone record for the given student enrollment."""
    milestone = {"enrollment": enrollment, "kind": kind, "status": status}
    store.save(milestone)
    return milestone
