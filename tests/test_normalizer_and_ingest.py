"""Unit and integration tests for Day 4 text normalization, PII redaction, and ingestion."""

import json
from sqlalchemy.orm import sessionmaker

from src.db.models import Document, JobPosting
from src.db.session import build_engine, get_db, init_db
from src.document_processing.ingest import ingest_raw_corpus
from src.document_processing.normalizer import normalize_text


def test_normalize_unicode_bullets_and_whitespace():
    """Unicode punctuation, bullets, and extra whitespace should normalize cleanly."""
    raw = (
        "SUMMARY\r\n"
        "Built \u201chigh-reliability\u201d\u00a0APIs \u2014 2022\u20132026.\n\n\n\n"
        "\u2022   Python & FastAPI\n"
        "\u25aa  PostgreSQL\u200b indexing\n"
    )
    res = normalize_text(raw, redact_pii=True)

    assert '"high-reliability" APIs - 2022-2026.' in res.normalized_text
    assert "- Python & FastAPI" in res.normalized_text
    assert "- PostgreSQL indexing" in res.normalized_text
    assert "\n\n\n" not in res.normalized_text
    # Ensure year ranges are never treated as phone numbers
    assert "2022-2026" in res.normalized_text
    assert res.pii_redacted_counts == {"emails": 0, "phones": 0, "urls": 0}


def test_strip_headers_footers_and_page_markers():
    """Detected DOCX headers/footers and PDF page markers should be removed."""
    raw = (
        "CONFIDENTIAL HEADER\n"
        "SKILLS\n"
        "- Python\n"
        "Page 1 of 2 - Synthetic Footer\n"
        "CUSTOM FOOTER\n"
    )
    res = normalize_text(
        raw,
        headers_detected=["CONFIDENTIAL HEADER"],
        footers_detected=["CUSTOM FOOTER"],
    )

    assert "CONFIDENTIAL HEADER" not in res.normalized_text
    assert "CUSTOM FOOTER" not in res.normalized_text
    assert "Page 1 of 2" not in res.normalized_text
    assert res.headers_removed == 1
    assert res.footers_removed == 2


def test_pii_redaction_scrubs_contacts_and_respects_flag():
    """Emails, phone numbers, and LinkedIn/GitHub URLs should be redacted when enabled."""
    raw = (
        "Contact: dev.user@example.invalid | +1 (555) 014-8821 | +1-555-0101\n"
        "Profile: https://www.linkedin.com/in/example-candidate\n"
        "Experience: Data Scientist (2023-2026)\n"
    )

    redacted = normalize_text(raw, redact_pii=True)
    assert "dev.user@example.invalid" not in redacted.normalized_text
    assert "014-8821" not in redacted.normalized_text
    assert "555-0101" not in redacted.normalized_text
    assert "linkedin.com" not in redacted.normalized_text
    assert "[REDACTED_EMAIL]" in redacted.normalized_text
    assert "[REDACTED_PHONE]" in redacted.normalized_text
    assert "[REDACTED_URL]" in redacted.normalized_text
    assert "2023-2026" in redacted.normalized_text
    assert redacted.pii_redacted_counts == {"emails": 1, "phones": 2, "urls": 1}

    unredacted = normalize_text(raw, redact_pii=False)
    assert "dev.user@example.invalid" in unredacted.normalized_text
    assert unredacted.privacy_redacted is False


def test_ingest_raw_corpus_is_idempotent_and_writes_interim_jsonl(tmp_path):
    """Ingesting the raw corpus twice should upsert cleanly and produce interim JSONL."""
    db_file = tmp_path / "ingest_test.db"
    test_engine = build_engine(f"sqlite:///{db_file}")
    init_db(test_engine)
    factory = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, expire_on_commit=False)

    summary_first = ingest_raw_corpus(interim_dir=tmp_path, session_factory=factory)
    summary_second = ingest_raw_corpus(interim_dir=tmp_path, session_factory=factory)

    assert summary_first["total_documents"] == 18
    assert summary_first["succeeded"] == 17
    assert summary_first["failed"] == 1
    assert summary_first["total_emails_redacted"] >= 1
    assert summary_first["total_phones_redacted"] >= 2
    assert summary_second["total_documents"] == 18

    with get_db(factory) as db:
        assert db.query(Document).count() == 18
        assert db.query(JobPosting).count() == 10
        res001 = db.query(Document).filter_by(source_label="res_001_ds_single_col.pdf").one()
        assert "[REDACTED_EMAIL]" in res001.normalized_text
        assert "[REDACTED_PHONE]" in res001.normalized_text

    jsonl_path = tmp_path / "normalized_documents.jsonl"
    assert jsonl_path.exists()
    lines = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) == 18
