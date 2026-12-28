"""On-disk storage for proof files.

Proof documents are kept on the local filesystem rather than in Firebase
Storage (a paid product). The data layer owns this I/O so the domain stays
free of file handling; only a relative path is persisted alongside the
Production, never the file bytes.
"""

import os
from pathlib import Path
from uuid import uuid4

ALLOWED_PROOF_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


def save_proof(content: bytes, filename: str, base_dir: str) -> str:
    """Saves proof bytes to disk under a unique name and returns the stored path.

    Args:
        content (bytes): Raw file content uploaded by the Student.
        filename (str): Original file name, used only to keep the extension.
        base_dir (str): Directory where proof files are stored.

    Returns:
        stored_path (str): Path of the written file, persisted with the Production.

    Raises:
        ValueError: If the file extension is not an accepted proof format.
    """
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_PROOF_EXTENSIONS:
        raise ValueError(f"Extensão de comprovante não permitida: '{extension}'.")

    # Generating a random name so two students never overwrite the same file.
    unique_name = f"{uuid4().hex}{extension}"
    os.makedirs(base_dir, exist_ok=True)
    stored_path = os.path.join(base_dir, unique_name)
    Path(stored_path).write_bytes(content)
    return stored_path
