"""FastAPI router for adjustable program configuration."""

from fastapi import APIRouter, Depends

from data.program_config import ProgramConfigStore

router = APIRouter(tags=["Program configuration"])


def get_program_config_store() -> ProgramConfigStore:
    """Provides the Firestore-backed program configuration store.

    Args:
        None.

    Returns:
        store (ProgramConfigStore): Program configuration store.
    """
    return ProgramConfigStore(use_firestore=True)


def get_program_config(store: ProgramConfigStore = Depends(get_program_config_store)) -> dict[str, object]:
    """Returns the active program configuration for route dependencies.

    Args:
        store (ProgramConfigStore): Injected configuration store.

    Returns:
        config (dict[str, object]): Active program configuration.
    """
    return store.get()


@router.get("/program-config")
def read_program_config(store: ProgramConfigStore = Depends(get_program_config_store)) -> dict[str, object]:
    """Returns all configurable program policy values.

    Args:
        store (ProgramConfigStore): Injected configuration store.

    Returns:
        config (dict[str, object]): Active program configuration.
    """
    return store.get()


@router.put("/program-config")
def update_program_config(
    config: dict[str, object],
    store: ProgramConfigStore = Depends(get_program_config_store),
) -> dict[str, object]:
    """Replaces configurable program policy values.

    Args:
        config (dict[str, object]): Program configuration payload.
        store (ProgramConfigStore): Injected configuration store.

    Returns:
        saved_config (dict[str, object]): Persisted program configuration.
    """
    return store.save(config=config)
