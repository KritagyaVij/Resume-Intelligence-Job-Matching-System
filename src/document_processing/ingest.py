"""Batch document ingestion pipeline: extract -> normalize/redact -> interim JSONL & DB.

Usage:
    python -m src.document_processing.ingest
"""

import json
from pathlib import Path
from typing import Dict, List, Optional

from sqlalchemy.orm import sessionmaker

from src.config import settings
from src.db.models import Document, JobPosting
from src.db.session import SessionLocal, engine, get_db, init_db
from src.document_processing.extractors import ExtractionResult, extract_document
from src.document_processing.normalizer import NormalizationResult, normalize_text


def _load_jd_manifest_metadata(raw_root: Path) -> Dict[str, Dict]:
    manifest_path = raw_root / "corpus_manifest.json"
    if not manifest_path.exists():
        return {}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {
        entry["filename"]: entry
        for entry in manifest.get("job_descriptions", [])
    }


def _upsert_document(
    db,
    doc_type: str,
    extracted: ExtractionResult,
    normalized: NormalizationResult,
    jd_meta: Optional[Dict],
) -> str:
    """Insert or update a Document (and JobPosting when applicable) by SHA-256 hash."""
    existing = (
        db.query(Document)
        .filter(Document.file_hash_sha256 == extracted.file_hash_sha256)
        .one_or_none()
    )

    if existing is None:
        doc = Document(
            doc_type=doc_type,
            source_label=extracted.source_label,
            source_path=extracted.source_path,
            file_format=extracted.file_format,
            file_hash_sha256=extracted.file_hash_sha256,
            extraction_status=extracted.extraction_status,
            error_category=extracted.error_category,
            raw_char_count=extracted.raw_char_count,
            normalized_text=normalized.normalized_text,
            privacy_redacted=normalized.privacy_redacted,
            is_ephemeral=False,
        )
        db.add(doc)
        db.flush()
    else:
        doc = existing
        doc.source_label = extracted.source_label
        doc.source_path = extracted.source_path
        doc.extraction_status = extracted.extraction_status
        doc.error_category = extracted.error_category
        doc.raw_char_count = extracted.raw_char_count
        doc.normalized_text = normalized.normalized_text
        doc.privacy_redacted = normalized.privacy_redacted
        db.flush()

    if doc_type == "job_description" and jd_meta:
        if doc.job_posting is None:
            db.add(
                JobPosting(
                    doc_id=doc.doc_id,
                    job_title=jd_meta.get("job_title", extracted.source_label),
                    role_family=jd_meta.get("role_family"),
                    experience_level=jd_meta.get("experience_level"),
                    location=jd_meta.get("location"),
                    work_mode=jd_meta.get("work_mode"),
                )
            )
        else:
            doc.job_posting.job_title = jd_meta.get("job_title", extracted.source_label)
            doc.job_posting.role_family = jd_meta.get("role_family")
            doc.job_posting.experience_level = jd_meta.get("experience_level")
            doc.job_posting.location = jd_meta.get("location")
            doc.job_posting.work_mode = jd_meta.get("work_mode")

    return doc.doc_id


def ingest_raw_corpus(
    raw_root: Optional[Path] = None,
    interim_dir: Optional[Path] = None,
    session_factory: Optional[sessionmaker] = None,
    redact_pii: Optional[bool] = None,
) -> Dict:
    """Run extraction, normalization, and PII redaction across data/raw/ and persist results."""
    root = raw_root or settings.data_raw_dir
    out_dir = interim_dir or settings.data_interim_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    factory = session_factory or SessionLocal
    if session_factory is None:
        init_db(engine)

    jd_metadata_map = _load_jd_manifest_metadata(root)
    records: List[Dict] = []

    folders = [
        ("resume", root / "resumes"),
        ("job_description", root / "job_descriptions"),
    ]

    with get_db(factory) as db:
        for doc_type, folder in folders:
            if not folder.exists():
                continue
            for file_path in sorted(folder.iterdir()):
                if file_path.name.startswith(".") or not file_path.is_file():
                    continue

                extracted = extract_document(file_path)
                normalized = normalize_text(
                    extracted.raw_text,
                    headers_detected=extracted.headers_detected,
                    footers_detected=extracted.footers_detected,
                    redact_pii=redact_pii,
                )
                jd_meta = jd_metadata_map.get(file_path.name) if doc_type == "job_description" else None
                doc_id = _upsert_document(db, doc_type, extracted, normalized, jd_meta)

                records.append(
                    {
                        "doc_id": doc_id,
                        "doc_type": doc_type,
                        "source_label": extracted.source_label,
                        "source_path": extracted.source_path,
                        "file_format": extracted.file_format,
                        "file_hash_sha256": extracted.file_hash_sha256,
                        "extraction_status": extracted.extraction_status,
                        "error_category": extracted.error_category,
                        "extractor_used": extracted.extractor_used,
                        "raw_char_count": extracted.raw_char_count,
                        "normalized_char_count": len(normalized.normalized_text),
                        "headers_removed": normalized.headers_removed,
                        "footers_removed": normalized.footers_removed,
                        "pii_redacted_counts": normalized.pii_redacted_counts,
                        "privacy_redacted": normalized.privacy_redacted,
                        "warnings": extracted.warnings,
                        "job_metadata": jd_meta,
                        "normalized_text": normalized.normalized_text,
                    }
                )

    interim_jsonl = out_dir / "normalized_documents.jsonl"
    interim_jsonl.write_text(
        "\n".join(json.dumps(rec, ensure_ascii=False) for rec in records) + ("\n" if records else ""),
        encoding="utf-8",
    )

    summary = {
        "total_documents": len(records),
        "succeeded": sum(1 for r in records if r["extraction_status"] == "success"),
        "failed": sum(1 for r in records if r["extraction_status"] == "failed"),
        "total_emails_redacted": sum(r["pii_redacted_counts"]["emails"] for r in records),
        "total_phones_redacted": sum(r["pii_redacted_counts"]["phones"] for r in records),
        "total_headers_removed": sum(r["headers_removed"] for r in records),
        "total_footers_removed": sum(r["footers_removed"] for r in records),
        "interim_jsonl_path": str(interim_jsonl),
    }
    return summary


if __name__ == "__main__":
    result = ingest_raw_corpus()
    print(json.dumps(result, indent=2))
