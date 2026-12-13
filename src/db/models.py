"""SQLAlchemy ORM models for resumes, job postings, extracted skills, and match evaluations.

Privacy Note:
    This schema intentionally excludes personal identifiers (names, emails, phone numbers,
    addresses, or protected demographic attributes). Documents are referenced solely by
    anonymized UUIDs and SHA-256 content hashes.
"""

from datetime import datetime, timezone
import uuid
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, relationship


def _utcnow() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def _new_uuid() -> str:
    """Generate a compact anonymized string UUID."""
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    """Base declarative class for all database models."""


class Document(Base):
    """Stores ingested resume or job description metadata and normalized text."""

    __tablename__ = "documents"

    doc_id = Column(String(36), primary_key=True, default=_new_uuid)
    doc_type = Column(String(32), nullable=False, index=True)  # 'resume' | 'job_description'
    source_label = Column(String(255), nullable=False)  # Anonymized source or synthetic filename
    source_path = Column(String(512), nullable=True)  # Relative link back to source for review
    file_format = Column(String(16), nullable=False)  # 'pdf' | 'docx' | 'txt'
    file_hash_sha256 = Column(String(64), nullable=False, unique=True, index=True)

    # Extraction audit fields
    extraction_status = Column(String(32), nullable=False, default="pending")  # 'success' | 'partial' | 'failed'
    error_category = Column(String(64), nullable=True)  # e.g., 'scanned_pdf', 'corrupt_file', 'empty_text'
    raw_char_count = Column(Integer, nullable=False, default=0)
    normalized_text = Column(Text, nullable=True)
    privacy_redacted = Column(Boolean, nullable=False, default=True)
    is_ephemeral = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    job_posting = relationship(
        "JobPosting",
        back_populates="document",
        uselist=False,
        cascade="all, delete-orphan",
    )
    extracted_skills = relationship(
        "ExtractedSkill",
        back_populates="document",
        cascade="all, delete-orphan",
    )


class JobPosting(Base):
    """Structured metadata for job descriptions linked to a Document record."""

    __tablename__ = "job_postings"

    job_id = Column(String(36), primary_key=True, default=_new_uuid)
    doc_id = Column(
        String(36),
        ForeignKey("documents.doc_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    job_title = Column(String(200), nullable=False, index=True)
    role_family = Column(String(100), nullable=True, index=True)
    experience_level = Column(String(64), nullable=True)
    location = Column(String(128), nullable=True)
    work_mode = Column(String(32), nullable=True)  # 'remote' | 'hybrid' | 'onsite'

    document = relationship("Document", back_populates="job_posting")


class ExtractedSkill(Base):
    """Extracted canonical skills and supporting text evidence for a document."""

    __tablename__ = "extracted_skills"
    __table_args__ = (
        UniqueConstraint(
            "doc_id",
            "canonical_skill",
            "taxonomy_version",
            name="uq_doc_skill_taxonomy",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    doc_id = Column(
        String(36),
        ForeignKey("documents.doc_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    canonical_skill = Column(String(128), nullable=False, index=True)
    raw_mention = Column(String(128), nullable=False)
    category = Column(String(64), nullable=False)
    evidence_snippet = Column(Text, nullable=True)
    extraction_method = Column(String(64), nullable=False, default="spacy_phrase_matcher")
    taxonomy_version = Column(String(32), nullable=False, default="v1.0.0")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    document = relationship("Document", back_populates="extracted_skills")


class MatchEvaluation(Base):
    """Advisory resume-to-job match signals and explainability payload.

    Note:
        combined_score is an advisory ranking signal combining semantic similarity and
        explicit skill overlap. It is NOT a calibrated probability of job suitability.
    """

    __tablename__ = "match_evaluations"

    match_id = Column(String(36), primary_key=True, default=_new_uuid)
    resume_doc_id = Column(
        String(36),
        ForeignKey("documents.doc_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_doc_id = Column(
        String(36),
        ForeignKey("documents.doc_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    semantic_similarity = Column(Float, nullable=False)
    skill_overlap_score = Column(Float, nullable=False)
    combined_score = Column(Float, nullable=False)
    matched_skills_json = Column(JSON, nullable=False, default=list)
    missing_skills_json = Column(JSON, nullable=False, default=list)
    evidence_json = Column(JSON, nullable=False, default=dict)
    scoring_weights_json = Column(JSON, nullable=False, default=dict)
    embedding_model = Column(String(128), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
