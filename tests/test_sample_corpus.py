"""Tests for Day 2 synthetic sample corpus generation and provenance manifest."""

import hashlib
import json
from pathlib import Path

from src.config import settings
from src.document_processing.generate_sample_corpus import generate_corpus


def test_generate_corpus_in_tmp_dir(tmp_path):
    """Corpus generator should create all synthetic resumes, JDs, and manifest."""
    manifest = generate_corpus(raw_root=tmp_path, force=True)

    assert manifest["counts"]["resumes"] == 8
    assert manifest["counts"]["job_descriptions"] == 10
    assert (tmp_path / "corpus_manifest.json").exists()

    hashes = set()
    for entry in manifest["resumes"] + manifest["job_descriptions"]:
        filename = entry["filename"]
        subdir = "resumes" if entry["doc_type"] == "resume" else "job_descriptions"
        file_path = tmp_path / subdir / filename
        assert file_path.exists()
        assert file_path.stat().st_size > 0
        actual_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()
        assert actual_hash == entry["sha256"]
        hashes.add(actual_hash)

    assert len(hashes) == 18


def test_generate_corpus_preserves_existing_files_without_force(tmp_path):
    """Running without --force must preserve immutable existing raw files."""
    generate_corpus(raw_root=tmp_path, force=True)
    target = tmp_path / "job_descriptions" / "jd_006_short_ml_intern.txt"
    sentinel = "IMMUTABLE SENTINEL"
    target.write_text(sentinel, encoding="utf-8")

    generate_corpus(raw_root=tmp_path, force=False)
    assert target.read_text(encoding="utf-8") == sentinel


def test_committed_raw_corpus_matches_manifest():
    """Checked-in data/raw/ corpus files should match corpus_manifest.json."""
    manifest_path = settings.data_raw_dir / "corpus_manifest.json"
    assert manifest_path.exists(), "Run `python -m src.document_processing.generate_sample_corpus` first."

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["counts"] == {"resumes": 8, "job_descriptions": 10}

    for entry in manifest["resumes"] + manifest["job_descriptions"]:
        subdir = "resumes" if entry["doc_type"] == "resume" else "job_descriptions"
        file_path = settings.data_raw_dir / subdir / entry["filename"]
        assert file_path.exists()
        actual_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()
        assert actual_hash == entry["sha256"]
