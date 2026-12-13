"""Unit tests for Day 1 database schema, session management, and privacy constraints."""

import hashlib
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from src.config import Settings
from src.db.models import Document, ExtractedSkill, JobPosting, MatchEvaluation
from src.db.session import build_engine, get_db, init_db


@pytest.fixture()
def test_session_factory(tmp_path):
    """Provide an isolated SQLite database engine & session factory per test."""
    db_file = tmp_path / "test_resume_intel.db"
    test_engine = build_engine(f"sqlite:///{db_file}")
    init_db(test_engine)
    return sessionmaker(bind=test_engine, autoflush=False, autocommit=False, expire_on_commit=False)


def test_settings_sqlite_fallback_when_database_url_unset(tmp_path):
    """Settings should default to local SQLite in data/interim when DATABASE_URL is unset."""
    cfg = Settings(database_url=None, data_interim_dir=tmp_path)
    assert cfg.effective_database_url == f"sqlite:///{tmp_path / 'resume_intelligence.db'}"


def test_create_document_and_job_posting_roundtrip(test_session_factory):
    """Creating a job Document and linked JobPosting should persist cleanly without PII fields."""
    sample_text = "Seeking a Data Scientist with Python, SQL, and NLP experience."
    digest = hashlib.sha256(sample_text.encode("utf-8")).hexdigest()

    with get_db(test_session_factory) as db:
        doc = Document(
            doc_type="job_description",
            source_label="synthetic_jd_001.txt",
            source_path="data/raw/job_descriptions/synthetic_jd_001.txt",
            file_format="txt",
            file_hash_sha256=digest,
            extraction_status="success",
            raw_char_count=len(sample_text),
            normalized_text=sample_text,
            privacy_redacted=True,
        )
        db.add(doc)
        db.flush()

        jd = JobPosting(
            doc_id=doc.doc_id,
            job_title="Data Scientist",
            role_family="Data Science",
            experience_level="Entry-Mid",
            location="Remote",
            work_mode="remote",
        )
        db.add(jd)

    with get_db(test_session_factory) as db:
        stored_doc = db.query(Document).filter_by(file_hash_sha256=digest).one()
        assert stored_doc.doc_type == "job_description"
        assert stored_doc.job_posting.job_title == "Data Scientist"
        assert stored_doc.privacy_redacted is True


def test_duplicate_file_hash_raises_integrity_error(test_session_factory):
    """SHA-256 deduplication constraint should reject duplicate documents."""
    digest = hashlib.sha256(b"duplicate content").hexdigest()

    with get_db(test_session_factory) as db:
        db.add(
            Document(
                doc_type="resume",
                source_label="resume_a.pdf",
                file_format="pdf",
                file_hash_sha256=digest,
                extraction_status="success",
            )
        )

    with pytest.raises(IntegrityError):
        with get_db(test_session_factory) as db:
            db.add(
                Document(
                    doc_type="resume",
                    source_label="resume_b.pdf",
                    file_format="pdf",
                    file_hash_sha256=digest,
                    extraction_status="success",
                )
            )


def test_extracted_skill_and_match_evaluation_cascade_delete(test_session_factory):
    """Deleting a Document should cascade-delete its ExtractedSkill records."""
    r_hash = hashlib.sha256(b"resume").hexdigest()
    j_hash = hashlib.sha256(b"job").hexdigest()

    with get_db(test_session_factory) as db:
        resume = Document(
            doc_type="resume",
            source_label="syn_resume_1.pdf",
            file_format="pdf",
            file_hash_sha256=r_hash,
            extraction_status="success",
        )
        job = Document(
            doc_type="job_description",
            source_label="syn_jd_1.txt",
            file_format="txt",
            file_hash_sha256=j_hash,
            extraction_status="success",
        )
        db.add_all([resume, job])
        db.flush()

        db.add(
            ExtractedSkill(
                doc_id=resume.doc_id,
                canonical_skill="Python",
                raw_mention="python",
                category="programming_language",
                evidence_snippet="Built pipelines in python and pandas.",
            )
        )
        db.add(
            MatchEvaluation(
                resume_doc_id=resume.doc_id,
                job_doc_id=job.doc_id,
                semantic_similarity=0.78,
                skill_overlap_score=0.80,
                combined_score=0.79,
                matched_skills_json=["Python"],
                missing_skills_json=["Docker"],
                evidence_json={"Python": "Built pipelines in python and pandas."},
                scoring_weights_json={"semantic": 0.5, "skill_overlap": 0.5},
                embedding_model="all-MiniLM-L6-v2",
            )
        )
        resume_id = resume.doc_id

    with get_db(test_session_factory) as db:
        resume_row = db.query(Document).filter_by(doc_id=resume_id).one()
        db.delete(resume_row)

    with get_db(test_session_factory) as db:
        assert db.query(ExtractedSkill).count() == 0
        assert db.query(MatchEvaluation).count() == 0
