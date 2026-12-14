# Data Source, Governance & Privacy Notes

## 1. Permitted Data Policy
- **Source restriction**: Only public, synthetic, or explicitly consented sample resumes and job descriptions may be stored in `data/raw/`.
- **Immutable raw storage**: Files placed in `data/raw/` are never modified in place. Cleaned and derived artifacts are written to `data/interim/` and `data/processed/`.
- **Git exclusion**: Private uploads (`data/raw/private/`, `data/raw/uploads/`), environment secrets (`.env`), and local SQLite database files (`*.db`) are excluded via `.gitignore`.

## 2. Day 2 Sample Corpus Provenance & Licensing
- **Authoring & License**: All 8 resumes in `data/raw/resumes/` and 10 job descriptions in `data/raw/job_descriptions/` (indexed in `data/raw/corpus_manifest.json`) are **100% synthetically authored** specifically for Project 2. No third-party copyrighted job boards or real candidate resumes are included.
- **Synthetic Placeholder Contacts (RFC 2606 / 555-01xx)**: Two resumes (`res_001_ds_single_col.pdf` and `res_005_backend_python.pdf`, plus `res_004_nlp_synonym_heavy.docx`) intentionally include fictional placeholder contacts (`@example.invalid`, `@example.com`, `+1-555-01xx`) solely to verify that our Day 4 PII-redaction pipeline removes email and phone patterns before persistence.
- **Intentional Edge-Case Coverage**:
  - `res_002_ml_bullets_headers.docx`: Repeated page headers/footers, bullet lists, and skills table.
  - `res_003_da_multicolumn.pdf`: Two-column sidebar PDF layout (tests reading-order edge cases).
  - `res_004_nlp_synonym_heavy.docx`: Abbreviations/synonyms (`Postgres`, `k8s`, `sklearn`, `JS`).
  - `res_005_backend_python.pdf`: Unicode bullets (`•`, `–`) and smart quotes (`“”`).
  - `res_006_incomplete_sparse.docx`: Sparse/incomplete resume for Week 3 stability testing.
  - `res_007_keyword_trap_pm.pdf`: Stakeholder/coordination buzzword overlap without hands-on coding.
  - `res_008_scanned_image_only.pdf`: Rasterized PNG embedded in PDF with **zero text layer** (`scanned_pdf` test case).
  - `jd_006_short_ml_intern.txt`: Very short job description for Week 3 sensitivity testing.

## 3. Privacy Safeguards & PII Minimization
- **No PII schema columns**: The database (`documents`, `job_postings`, `extracted_skills`, `match_evaluations`) intentionally omits names, email addresses, phone numbers, physical addresses, and protected demographic attributes.
- **Anonymized identifiers**: Documents are tracked via random UUIDs (`doc_id`) and SHA-256 content hashes (`file_hash_sha256`).
- **Automated redaction**: Starting in Week 1 (Day 4), text normalization scrubs email addresses, phone numbers, and street/profile URLs before storing `normalized_text`.
- **Ephemeral uploads**: Resumes uploaded through the UI/API can be processed in memory or marked `is_ephemeral=True` and purged on request / after session completion.

## 4. Responsible-Use Boundary
- Match scores are **advisory decision-support signals** for candidates and reviewers.
- Cosine similarity and skill overlap scores are **not** calibrated probabilities of job suitability and must **never** be used as an automated hiring or rejection decision.
- Protected characteristics are never extracted, stored, or used in ranking.

## 5. Known Data & Extraction Limitations (To Be Expanded in Week 1 Audit)
- Scanned/image-only PDFs without an embedded text layer cannot be parsed by standard text extractors without OCR.
- Complex multi-column layouts or tables may alter reading order during extraction.
