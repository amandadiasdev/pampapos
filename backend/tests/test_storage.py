"""Tests for the on-disk proof storage helper at its public boundary."""

from pathlib import Path

import pytest

from data.storage import save_proof


def test_save_proof_writes_file_and_returns_readable_path(tmp_path):
    stored_path = save_proof(content=b"%PDF-1.4 sample", filename="comprovante.pdf", base_dir=str(tmp_path))
    assert Path(stored_path).read_bytes() == b"%PDF-1.4 sample"
    assert stored_path.endswith(".pdf")


def test_save_proof_gives_each_file_a_unique_name(tmp_path):
    first_path = save_proof(content=b"a", filename="comprovante.pdf", base_dir=str(tmp_path))
    second_path = save_proof(content=b"b", filename="comprovante.pdf", base_dir=str(tmp_path))
    assert first_path != second_path


def test_save_proof_rejects_disallowed_extension(tmp_path):
    with pytest.raises(ValueError):
        save_proof(content=b"x", filename="malware.exe", base_dir=str(tmp_path))
