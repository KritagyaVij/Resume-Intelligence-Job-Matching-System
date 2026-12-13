# Data Source, Governance & Privacy Notes

## 1. Permitted Data Policy
- **Source restriction**: Only public, synthetic, or explicitly consented sample resumes and job descriptions may be stored in `data/raw/`.
- **Immutable raw storage**: Files placed in `data/raw/` are never modified in place. Cleaned and derived artifacts are written to `data/interim/` and `data/processed/`.
- **Git exclusion**: Private uploads (`data/raw/private/`, `data/raw/uploads/`), environment secrets (`.env`), and local SQLite database files (`*.db`) are excluded via `.gitignore`.

## 2. Privacy Safeguards & PII Minimization
- **No PII schema columns**: The database (`documents`, `job_postings`, `extracted_skills`, `match_evaluations`) intentionally omits names, email addresses, phone numbers, physical addresses, and protected demographic attributes.
- **Anonymized identifiers**: Documents are tracked via random UUIDs (`doc_id`) and SHA-256 content hashes (`file_hash_sha256`).
- **Automated redaction**: Starting in Week 1 (Day 4), text normalization scrubs email addresses, phone numbers, and street/profile URLs before storing `normalized_text`.
- **Ephemeral uploads**: Resumes uploaded through the UI/API can be processed in memory or marked `is_ephemeral=True` and purged on request / after session completion.

## 3. Responsible-Use Boundary
- Match scores are **advisory decision-support signals** for candidates and reviewers.
- Cosine similarity and skill overlap scores are **not** calibrated probabilities of job suitability and must **never** be used as an automated hiring or rejection decision.
- Protected characteristics are never extracted, stored, or used in ranking.

## 4. Known Data & Extraction Limitations (To Be Expanded in Week 1 Audit)
- Scanned/image-only PDFs without an embedded text layer cannot be parsed by standard text extractors without OCR.
- Complex multi-column layouts or tables may alter reading order during extraction.
