"""HTTP interface for Coordination data transfer."""

import csv
import io
import json
from typing import Literal
import zipfile

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel

from aspects.authorization import AuthorizationError
from aspects.context import set_current_actor
from data.data_transfer import DataTransferStore
from domain.data_transfer import DataTransferCommands

router = APIRouter(prefix="/data-transfer", tags=["Data transfer"])
MAX_IMPORT_BYTES = 10 * 1024 * 1024


class ExportRequest(BaseModel):
    """Selected format, topics, and optional Student filter."""

    format: Literal["json", "csv"]
    topics: list[str]
    enrollments: list[str] | None = None


def get_data_transfer_store() -> DataTransferStore:
    """Provides the Firestore data-transfer boundary.

    Returns:
        store (DataTransferStore): Firestore-backed transfer store.
    """
    return DataTransferStore()


async def set_transfer_actor(
    x_actor_id: str = Header(..., alias="X-Actor-Id"),
    x_actor_role: str = Header(..., alias="X-Actor-Role"),
) -> None:
    """Publishes the request actor for woven authorization and audit.

    Args:
        x_actor_id (str): Acting person's identifier.
        x_actor_role (str): Acting Role.
    """
    set_current_actor(actor_id=x_actor_id, roles=[x_actor_role])


def build_csv_archive(package: dict[str, object]) -> bytes:
    """Serializes a transfer package as one CSV file per collection.

    Args:
        package (dict[str, object]): Authorized and filtered transfer package.

    Returns:
        archive_bytes (bytes): ZIP archive containing UTF-8 CSV files.
    """
    archive_buffer = io.BytesIO()
    with zipfile.ZipFile(archive_buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for topic, collections in package["topics"].items():
            for collection_name, records in collections.items():
                field_names = sorted({field for record in records for field in record["data"]})
                output = io.StringIO(newline="")
                writer = csv.DictWriter(output, fieldnames=["document_id", *field_names])
                writer.writeheader()
                for record in records:
                    row = {"document_id": record["document_id"]}
                    row.update(
                        {
                            field: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value
                            for field, value in record["data"].items()
                        }
                    )
                    writer.writerow(row)
                archive.writestr(f"{topic}/{collection_name}.csv", output.getvalue())
    return archive_buffer.getvalue()


async def read_import_request(file: UploadFile, topics: str) -> tuple[dict[str, object], list[str]]:
    """Parses and bounds one JSON import request.

    Args:
        file (UploadFile): JSON package uploaded by Coordination.
        topics (str): JSON-encoded list of selected topic names.

    Returns:
        parsed_request (tuple[dict[str, object], list[str]]): Package and selected topics.

    Raises:
        HTTPException: If the file is too large or either JSON value is invalid.
    """
    content = await file.read(MAX_IMPORT_BYTES + 1)
    if len(content) > MAX_IMPORT_BYTES:
        raise HTTPException(status_code=413, detail="O arquivo excede o limite de 10 MiB.")
    try:
        package = json.loads(content)
        selected_topics = json.loads(topics)
    except (json.JSONDecodeError, UnicodeDecodeError) as invalid:
        raise HTTPException(status_code=422, detail="Arquivo ou seleção de tópicos contém JSON inválido.") from invalid
    if (
        not isinstance(package, dict)
        or not isinstance(selected_topics, list)
        or not all(isinstance(topic, str) for topic in selected_topics)
    ):
        raise HTTPException(status_code=422, detail="Estrutura de importação inválida.")
    return package, selected_topics


@router.post("/export", response_model=None)
def export_data(
    request: ExportRequest,
    store: DataTransferStore = Depends(get_data_transfer_store),
    _actor: None = Depends(set_transfer_actor),
) -> dict[str, object] | Response:
    """Exports selected program data in a portable JSON package.

    Args:
        request (ExportRequest): Format, topics, and Student filter.
        store (DataTransferStore): Injected Firestore boundary.
        _actor (None): Request-scoped actor binding.

    Returns:
        package (dict[str, object]): Selected versioned data package.
    """
    commands = DataTransferCommands(store=store)
    try:
        package = commands.export_json(topics=request.topics, enrollments=request.enrollments)
        if request.format == "csv":
            return Response(
                content=build_csv_archive(package),
                media_type="application/zip",
                headers={"Content-Disposition": 'attachment; filename="pampapos-data.zip"'},
            )
        return package
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied)) from denied
    except ValueError as invalid:
        raise HTTPException(status_code=422, detail=str(invalid)) from invalid


@router.post("/import/preview")
async def preview_import(
    file: UploadFile = File(...),
    topics: str = Form(...),
    store: DataTransferStore = Depends(get_data_transfer_store),
    _actor: None = Depends(set_transfer_actor),
) -> dict[str, object]:
    """Previews a selective JSON merge without writing data.

    Args:
        file (UploadFile): Versioned JSON package.
        topics (str): JSON-encoded selected topic names.
        store (DataTransferStore): Injected Firestore boundary.
        _actor (None): Request-scoped actor binding.

    Returns:
        preview (dict[str, object]): Change counts and import eligibility.
    """
    package, selected_topics = await read_import_request(file=file, topics=topics)
    try:
        return DataTransferCommands(store=store).preview_import(topics=selected_topics, package=package)
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied)) from denied
    except ValueError as invalid:
        raise HTTPException(status_code=422, detail=str(invalid)) from invalid


@router.post("/import")
async def import_data(
    file: UploadFile = File(...),
    topics: str = Form(...),
    store: DataTransferStore = Depends(get_data_transfer_store),
    _actor: None = Depends(set_transfer_actor),
) -> dict[str, object]:
    """Revalidates and confirms a selective JSON merge.

    Args:
        file (UploadFile): Versioned JSON package.
        topics (str): JSON-encoded selected topic names.
        store (DataTransferStore): Injected Firestore boundary.
        _actor (None): Request-scoped actor binding.

    Returns:
        result (dict[str, object]): Imported record count and topics.
    """
    package, selected_topics = await read_import_request(file=file, topics=topics)
    try:
        return DataTransferCommands(store=store).import_package(topics=selected_topics, package=package)
    except AuthorizationError as denied:
        raise HTTPException(status_code=403, detail=str(denied)) from denied
    except ValueError as invalid:
        raise HTTPException(status_code=422, detail=str(invalid)) from invalid
