"""Tests for configurable NormativeInstructions and Requirements."""

from fastapi.testclient import TestClient

from api.main import app
from api.requirements import get_normative_instruction_store, get_requirement_store

NORMATIVE_PAYLOAD = {
    "code": "IN X",
    "title": "Da Política de Bolsas",
    "summary": "Define critérios para bolsas do programa.",
    "effective_from": "2026-1",
}
REQUIREMENT_PAYLOAD = {
    "normative_instruction_id": "normative-1",
    "requirement_type": "minimum_total_credits",
    "parameters": {"minimum": 24},
    "applies_to_events": ["defense"],
}


class FakeNormativeInstructionStore:
    """Stores NormativeInstruction records in memory for API tests."""

    def __init__(self) -> None:
        """Initializes the fake store."""
        self.records: list[dict] = []

    def list(self, include_inactive: bool = False) -> list[dict]:
        """Lists saved NormativeInstruction records."""
        if include_inactive:
            return self.records
        records = [record for record in self.records if record.get("active")]
        return records

    def save(self, record: dict) -> dict:
        """Saves a NormativeInstruction record."""
        self.records.append(record)
        return record

    def update(self, normative_instruction_id: str, values: dict) -> dict | None:
        """Updates a NormativeInstruction record."""
        return update_record(
            records=self.records,
            id_key="normative_instruction_id",
            record_id=normative_instruction_id,
            values=values,
        )


class FakeRequirementStore:
    """Stores Requirement records in memory for API tests."""

    def __init__(self) -> None:
        """Initializes the fake store."""
        self.records: list[dict] = []

    def list(self, include_inactive: bool = False) -> list[dict]:
        """Lists saved Requirement records."""
        if include_inactive:
            return self.records
        records = [record for record in self.records if record.get("active")]
        return records

    def save(self, record: dict) -> dict:
        """Saves a Requirement record."""
        self.records.append(record)
        return record

    def update(self, requirement_id: str, values: dict) -> dict | None:
        """Updates a Requirement record."""
        return update_record(
            records=self.records,
            id_key="requirement_id",
            record_id=requirement_id,
            values=values,
        )


def update_record(records: list[dict], id_key: str, record_id: str, values: dict) -> dict | None:
    """Updates a record from an in-memory list.

    Args:
        records (list[dict]): Records to search.
        id_key (str): Identifier key.
        record_id (str): Identifier value.
        values (dict): Updated values.

    Returns:
        record (dict | None): Updated record, or None.
    """
    for record in records:
        if record.get(id_key) == record_id:
            record.update(values)
            return record
    return None


def create_client() -> tuple[TestClient, FakeNormativeInstructionStore, FakeRequirementStore]:
    """Creates a TestClient with fake stores.

    Args:
        None.

    Returns:
        context (tuple[TestClient, FakeNormativeInstructionStore, FakeRequirementStore]): Client and fake stores.
    """
    normative_store = FakeNormativeInstructionStore()
    requirement_store = FakeRequirementStore()
    app.dependency_overrides[get_normative_instruction_store] = lambda: normative_store
    app.dependency_overrides[get_requirement_store] = lambda: requirement_store
    context = (TestClient(app), normative_store, requirement_store)
    return context


def create_normative(client: TestClient) -> dict:
    """Creates a NormativeInstruction through the public API."""
    response = client.post("/requirements/normative-instructions", json=NORMATIVE_PAYLOAD)
    normative_instruction = response.json()
    return normative_instruction


def create_requirement(client: TestClient, payload: dict | None = None) -> dict:
    """Creates a Requirement through the public API."""
    response = client.post("/requirements", json=payload or REQUIREMENT_PAYLOAD)
    requirement = response.json()
    return requirement


def test_normatives_are_seeded_when_store_is_empty() -> None:
    client, _, requirement_store = create_client()
    response = client.get("/requirements/normative-instructions")
    assert response.status_code == 200
    assert any(record["code"] == "IN IV" for record in response.json())
    assert len(requirement_store.records) > 0
    app.dependency_overrides.clear()


def test_coordination_creates_normative_instruction() -> None:
    client, normative_store, _ = create_client()
    response = client.post("/requirements/normative-instructions", json=NORMATIVE_PAYLOAD)
    assert response.status_code == 201
    assert response.json()["code"] == "IN X"
    assert response.json()["active"] is True
    assert normative_store.records[0]["title"] == "Da Política de Bolsas"
    app.dependency_overrides.clear()


def test_coordination_updates_normative_instruction() -> None:
    client, normative_store, _ = create_client()
    normative_instruction = create_normative(client=client)
    response = client.patch(
        f"/requirements/normative-instructions/{normative_instruction['normative_instruction_id']}",
        json={**NORMATIVE_PAYLOAD, "title": "Da Política de Bolsas Atualizada"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Da Política de Bolsas Atualizada"
    assert normative_store.records[0]["title"] == "Da Política de Bolsas Atualizada"
    app.dependency_overrides.clear()


def test_coordination_deactivates_normative_instruction_without_deleting() -> None:
    client, normative_store, _ = create_client()
    normative_instruction = create_normative(client=client)
    normative_instruction_id = normative_instruction["normative_instruction_id"]
    response = client.post(f"/requirements/normative-instructions/{normative_instruction_id}/deactivate")
    list_response = client.get("/requirements/normative-instructions")
    assert response.status_code == 200
    assert normative_store.records[0]["active"] is False
    assert all(record["normative_instruction_id"] != normative_instruction_id for record in list_response.json())
    app.dependency_overrides.clear()


def test_coordination_creates_requirement_with_multiple_events() -> None:
    client, _, requirement_store = create_client()
    normative_instruction = create_normative(client=client)
    payload = {
        **REQUIREMENT_PAYLOAD,
        "normative_instruction_id": normative_instruction["normative_instruction_id"],
        "applies_to_events": ["defense", "conclusion"],
    }
    response = client.post("/requirements", json=payload)
    assert response.status_code == 201
    assert response.json()["applies_to_events"] == ["defense", "conclusion"]
    assert requirement_store.records[0]["normative_instruction_id"] == normative_instruction["normative_instruction_id"]
    app.dependency_overrides.clear()


def test_unknown_requirement_type_is_rejected() -> None:
    client, _, requirement_store = create_client()
    response = client.post("/requirements", json={**REQUIREMENT_PAYLOAD, "requirement_type": "free_text_rule"})
    assert response.status_code == 422
    assert requirement_store.records == []
    app.dependency_overrides.clear()


def test_requirement_can_reference_optional_stage_template() -> None:
    client, _, requirement_store = create_client()
    response = client.post("/requirements", json={**REQUIREMENT_PAYLOAD, "stage_template_id": "stage-template-1"})
    assert response.status_code == 201
    assert response.json()["stage_template_id"] == "stage-template-1"
    assert requirement_store.records[0]["stage_template_id"] == "stage-template-1"
    app.dependency_overrides.clear()


def test_coordination_lists_requirements() -> None:
    client, _, _ = create_client()
    create_requirement(client=client)
    response = client.get("/requirements")
    assert response.status_code == 200
    assert response.json()[0]["requirement_type"] == "minimum_total_credits"
    assert response.json()[0]["active"] is True
    app.dependency_overrides.clear()


def test_coordination_updates_requirement() -> None:
    client, _, requirement_store = create_client()
    requirement = create_requirement(client=client)
    response = client.patch(
        f"/requirements/{requirement['requirement_id']}",
        json={**REQUIREMENT_PAYLOAD, "requirement_type": "minimum_course_credits", "parameters": {"minimum": 12}},
    )
    assert response.status_code == 200
    assert response.json()["requirement_type"] == "minimum_course_credits"
    assert requirement_store.records[0]["parameters"] == {"minimum": 12}
    app.dependency_overrides.clear()


def test_coordination_deactivates_requirement_without_deleting() -> None:
    client, _, requirement_store = create_client()
    requirement = create_requirement(client=client)
    response = client.post(f"/requirements/{requirement['requirement_id']}/deactivate")
    list_response = client.get("/requirements")
    assert response.status_code == 200
    assert requirement_store.records[0]["active"] is False
    assert all(record["requirement_id"] != requirement["requirement_id"] for record in list_response.json())
    app.dependency_overrides.clear()
