"""FastAPI router and schemas for Production and Venue endpoints.

Exposes HTTP endpoints to create productions (with an on-disk proof upload),
list student productions, look up bibliographic data by DOI through OpenAlex,
and retrieve venues and relevance metrics. This layer handles HTTP concerns
only and delegates business logic to the domain layer.
"""

import json
import os

import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from api.program_config import get_program_config
from api.validation import get_validation_store
from domain.production import (
    lookup_production_by_doi,
    register_production,
    register_venue,
    update_venue,
)
from data.productions import ProductionStore
from data.storage import save_proof

router = APIRouter(tags=["Productions"])
store = ProductionStore()

PROOF_STORAGE_DIR = os.getenv("PROOF_STORAGE_DIR", "storage/proofs")
OPENALEX_BASE_URL = "https://api.openalex.org/works"
OPENALEX_MAILTO = os.getenv("OPENALEX_MAILTO", "pampapos@example.org")


class ProductionResponse(BaseModel):
    """Schema for the response returned upon successful production creation."""

    id: str


class VenueResponse(BaseModel):
    """Schema representing a publication venue in API responses."""

    venue_id: str
    name: str
    kind: str
    issn: str
    observation: str
    assessments: dict[str, object]


class ProductionItemResponse(BaseModel):
    """Schema representing a detailed production item in API responses."""

    id: str
    student_id: str
    title: str
    year: int
    venue_id: str
    proof_path: str
    observation: str
    assessments: dict[str, object]
    status: str
    justification: str = ""


class CreateVenueRequest(BaseModel):
    """Schema for a venue registered by Coordination, with its Qualis band."""

    name: str
    kind: str
    issn: str = ""
    qualis: str = ""
    observation: str = ""


class UpdateVenueRequest(BaseModel):
    """Schema for mutable venue fields edited by Coordination."""

    name: str
    kind: str
    issn: str = ""
    qualis: str = ""
    observation: str = ""


class CreateVenueResponse(BaseModel):
    """Schema for the response returned upon successful venue creation."""

    venue_id: str


class RelevanceMetricResponse(BaseModel):
    """Schema representing a registered relevance metric."""

    metric_id: str
    name: str
    anchor: str
    value_kind: str


class QualisLevelsResponse(BaseModel):
    """Schema for configured Qualis levels in venue forms."""

    levels: list[str]


def fetch_openalex_work(doi: str) -> dict:
    """Fetches a single work from OpenAlex by its DOI.

    Args:
        doi (str): DOI of the production, with or without the doi.org prefix.

    Returns:
        work (dict): The OpenAlex work payload.

    Raises:
        HTTPException: A 404 error if the DOI is not found on OpenAlex.
    """
    clean_doi = doi.replace("https://doi.org/", "").strip()
    url = f"{OPENALEX_BASE_URL}/doi:{clean_doi}"
    response = httpx.get(url, params={"mailto": OPENALEX_MAILTO}, timeout=10.0)
    if response.status_code != 200:
        raise HTTPException(status_code=404, detail=f"DOI '{doi}' não encontrado no OpenAlex.")
    return response.json()


@router.post("/productions", response_model=ProductionResponse, status_code=201)
async def create_production(
    student_id: str = Form(...),
    title: str = Form(..., min_length=1),
    year: int = Form(...),
    venue_id: str = Form(""),
    observation: str = Form(""),
    production_assessments: str = Form("{}"),
    activity_type: str = Form("publication"),
    proof: UploadFile = File(...),
):
    """Registers a new production or generic activity, storing its proof file on disk."""
    try:
        content = await proof.read()
        proof_path = save_proof(content=content, filename=proof.filename, base_dir=PROOF_STORAGE_DIR)
        
        if activity_type == "publication":
            if not venue_id:
                raise ValueError("O veículo é obrigatório para produção bibliográfica.")
            production_id = register_production(
                store=store,
                student_id=student_id,
                title=title,
                year=year,
                venue_id=venue_id,
                proof_path=proof_path,
                observation=observation,
                production_assessments=json.loads(production_assessments),
            )
        else:
            from domain.production import register_creditable_activity
            production_id = register_creditable_activity(
                store=store,
                student_id=student_id,
                title=title,
                year=year,
                proof_path=proof_path,
                observation=observation,
                activity_type=activity_type,
            )
        return {"id": production_id}
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/productions/lookup")
def lookup_by_doi(doi: str):
    """Looks up a production's bibliographic data and metrics by DOI.

    Args:
        doi (str): DOI of the production to look up.

    Returns:
        dict: Parsed title, year, issn, venue_name, matched venue_id, and
            production-anchored assessments.
    """
    return lookup_production_by_doi(store=store, doi=doi, fetch=fetch_openalex_work)


@router.get("/productions/{production_id}/proof")
def get_proof(production_id: str):
    """Serves the proof file stored for a production.

    Args:
        production_id (str): Document ID of the production.

    Returns:
        FileResponse: The stored proof file.

    Raises:
        HTTPException: A 404 error if the production or its file is missing.
    """
    try:
        proof_path = store.get_proof_path(production_id=production_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if not proof_path or not os.path.exists(proof_path):
        raise HTTPException(status_code=404, detail="Comprovante não encontrado.")
    return FileResponse(proof_path)


@router.get("/productions", response_model=list[ProductionItemResponse])
def get_productions(student_id: str):
    """Retrieves all registered productions for a specific student.

    Args:
        student_id (str): The enrollment identifier of the student.

    Returns:
        list[ProductionItemResponse]: The student's registered productions.
    """
    return store.list_productions_by_student(student_id)


@router.get("/venues", response_model=list[VenueResponse])
def get_venues():
    """Retrieves the list of all available publication venues.

    Returns:
        list[VenueResponse]: All venues currently registered in the system.
    """
    return store.list_venues()


@router.post("/venues", response_model=CreateVenueResponse, status_code=201)
def create_venue(body: CreateVenueRequest):
    """Registers a venue manually when its journal/event is not yet in the system.

    Args:
        body (CreateVenueRequest): Name, kind (event/journal), optional ISSN, and Qualis.

    Returns:
        dict: A dictionary containing the generated venue 'venue_id'.

    Raises:
        HTTPException: A 422 error if the name is empty, the kind is invalid, or Qualis is missing.
    """
    try:
        venue_id = register_venue(
            store=store,
            name=body.name,
            kind=body.kind,
            issn=body.issn,
            qualis=body.qualis,
            observation=body.observation,
        )
        return {"venue_id": venue_id}
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.patch("/venues/{venue_id}", response_model=VenueResponse)
def patch_venue(venue_id: str, body: UpdateVenueRequest):
    """Updates an existing venue metadata.

    Args:
        venue_id (str): Identifier of the venue to update.
        body (UpdateVenueRequest): New venue metadata.

    Returns:
        VenueResponse: Updated venue representation.
    """
    try:
        venue = update_venue(
            store=store,
            venue_id=venue_id,
            name=body.name,
            kind=body.kind,
            issn=body.issn,
            qualis=body.qualis,
            observation=body.observation,
        )
        return {
            "venue_id": venue.venue_id,
            "name": venue.name,
            "kind": venue.kind,
            "issn": venue.issn,
            "observation": venue.observation,
            "assessments": venue.assessments,
        }
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/relevance-metrics", response_model=list[RelevanceMetricResponse])
def get_relevance_metrics():
    """Retrieves the registered relevance metrics (Qualis, FWCI, ...).

    Returns:
        list[RelevanceMetricResponse]: All registered relevance metrics.
    """
    return store.list_relevance_metrics()


@router.get("/qualis-levels", response_model=QualisLevelsResponse)
def get_qualis_levels(config: dict[str, object] = Depends(get_program_config)) -> QualisLevelsResponse:
    """Returns configured Qualis levels for venue registration.

    Args:
        config (dict[str, object]): Active program configuration.

    Returns:
        response (QualisLevelsResponse): Configured Qualis levels.
    """
    return QualisLevelsResponse(levels=config.get("qualis_levels", []))


class ScorePreviewResponse(BaseModel):
    score: float
    source: str


@router.get("/productions/{production_id}/score-preview", response_model=ScorePreviewResponse)
def get_production_score_preview(
    production_id: str,
    program_config: dict[str, object] = Depends(get_program_config),
    activity_store: object = Depends(get_validation_store),
):
    """Infers the potential score for a production using the engine."""
    try:
        activity = activity_store.get_activity(production_id)
        from domain.validation import compute_score
        score = compute_score(activity=activity, program_config=program_config)
        return {"score": score, "source": "engine"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
