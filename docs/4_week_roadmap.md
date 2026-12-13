# Four-Week Daily Implementation Plan — Project 2: Resume Intelligence & Job Matching System

This roadmap maps every requirement in Project 2 (`Data Science.pdf`, pages 6–10) across 4 weeks (20 working days). Each day has a focused engineering objective, concrete deliverables, and a dedicated Git commit.

---

## Week 1: Document Ingestion, Text Extraction & Data Preparation
**Engineering Focus:** Build a reliable and privacy-conscious input pipeline.

- **Day 1 — Repository, Environment & Database Foundation**
  - Initialize Git repository, `.gitignore` (excluding `.env`, raw private resumes, local DB artifacts), and PDF-mandated directory layout (`data/raw`, `data/interim`, `data/processed`, `notebooks`, `src/document_processing`, `src/skills`, `src/matching`, `tests`, `reports/figures`).
  - Configure `requirements.txt`, `docker-compose.yml` (PostgreSQL 16), `src/config.py`, and SQLAlchemy ORM models (`Document`, `JobPosting`, `ExtractedSkill`, `MatchEvaluation`) with automatic SQLite fallback.
  - Draft initial `README.md`, `docs/data_privacy_notes.md`, and `docs/4_week_roadmap.md`.
- **Day 2 — Synthetic & Public Sample Corpus Generation (Privacy-Safe)**
  - Create a diverse, realistic, synthetic/publicly-sourced sample corpus in `data/raw/resumes/` (PDF + DOCX, including multi-column, bulleted, header/footer, and edge-case layouts) and `data/raw/job_descriptions/` (covering Data Science, ML Engineering, Backend, Data Analyst, and Analytics Engineer roles).
  - Document exact provenance and licensing in `docs/data_privacy_notes.md`.
- **Day 3 — PDF & DOCX Text Extraction + Failure Categorization**
  - Implement `src/document_processing/extractors.py` supporting PDF (`pypdf` / `pdfplumber`) and DOCX (`python-docx`) with explicit failure categorization (`scanned_pdf`, `corrupt_file`, `unsupported_format`, `empty_text`).
  - Preserve traceable links (`source_path`, `file_hash_sha256`, `doc_id`) without exposing PII.
- **Day 4 — Text Normalization, Header/Footer Cleanup & PII Redaction**
  - Implement `src/document_processing/normalizer.py` to normalize Unicode/encoding issues, whitespace, line breaks, bullet characters, and repeated headers/footers, plus regex-based PII scrubbing (emails, phone numbers, URLs/addresses) before storage.
  - Build ingestion script `src/document_processing/ingest.py` storing normalized output to `data/interim/` and database.
- **Day 5 — Extraction Quality Audit, Evaluation Set & Notebook 01**
  - Create a manually reviewed evaluation sample (`data/processed/eval_sample_labels.json`) and run extraction-success audit (`Text extraction success` KPI).
  - Create `notebooks/01_ingestion_and_extraction_audit.ipynb` and save audit figures to `reports/figures/`. Document limitations of scanned PDFs and complex multi-column layouts.

---

## Week 2: Skills Taxonomy & NLP Extraction
**Engineering Focus:** Represent skills consistently and evaluate extraction behavior.

- **Day 6 — Versioned Skills Taxonomy (`v1.0.0`)**
  - Design `src/skills/taxonomy_v1.json` covering programming languages, ML/data frameworks, tools, cloud/platforms, qualifications, and experience-related terms, with canonical names, categories, and controlled synonyms/variants (ensuring distinct skills like `Java` vs `JavaScript` or `SQL` vs `NoSQL` never merge).
- **Day 7 — spaCy NLP Pipeline & PhraseMatcher Extractor**
  - Implement `src/skills/extractor.py` using `spaCy` + `PhraseMatcher` / boundary-aware rules to extract canonical skills from resumes and job descriptions while retaining character offsets and surrounding evidence snippets.
- **Day 8 — Skill Normalization Quality & Batch Extraction**
  - Implement normalization verification (`src/skills/normalizer.py`) and batch-process all interim resumes and job descriptions into `data/processed/extracted_skills.parquet` (or CSV/JSONL) and the `extracted_skills` DB table.
- **Day 9 — Precision & Recall Evaluation Against Manual Labels**
  - Implement `src/skills/evaluate_extraction.py` computing precision, recall, F1, false positives, and missed skills against `eval_sample_labels.json`.
  - Document error analysis in `notebooks/02_skills_extraction_evaluation.ipynb`.
- **Day 10 — Taxonomy Refinement (`v1.1.0`) & Regression Tests**
  - Refine taxonomy and rules based on Day 9 error analysis, re-run evaluation to verify measurable improvement, save error/comparison charts to `reports/figures/`, and lock unit tests in `tests/test_skills_extraction.py`.

---

## Week 3: Embeddings, Matching Logic & Ranking Evaluation
**Engineering Focus:** Combine semantic similarity with explicit requirements and test relevance.

- **Day 11 — Sentence-Transformer Embedding Pipeline**
  - Implement `src/matching/embedder.py` using `sentence-transformers` (recording exact model name & version, e.g., `all-MiniLM-L6-v2`) with caching and cosine similarity computation (`scikit-learn`).
- **Day 12 — Hybrid Scoring & Explainability Engine**
  - Implement `src/matching/scorer.py` combining semantic cosine similarity and explicit skill overlap with configurable, documented weights (`alpha * semantic + (1 - alpha) * skill_overlap`).
  - Explicitly enforce advisory-signal semantics (never claim a calibrated probability). Return matched skills, missing listed skills, evidence snippets, and score breakdown.
- **Day 13 — Manually Reviewed Relevance Benchmark Set**
  - Curate relevance judgments (relevant / partial / not relevant) across resume–job pairs in `data/processed/ranking_eval_set.json`, including edge cases: short JDs, incomplete resumes, synonym-heavy wording, and misleading keyword overlap.
- **Day 14 — Ranking Metrics (`Precision@K`, `nDCG@K`) & Ablation**
  - Implement `src/matching/evaluate_ranking.py` comparing semantic-only vs skill-only vs hybrid scoring using `Precision@K` and `nDCG@K`.
  - Document results and edge-case behavior in `notebooks/03_matching_and_ranking_evaluation.ipynb` and save plots to `reports/figures/`.
- **Day 15 — Matching Unit Tests & Advisory Reporting**
  - Write comprehensive test cases (`tests/test_matching.py`) covering short descriptions, incomplete resumes, synonym resolution, misleading keyword overlap, and determinism. Persist sample match explanations.

---

## Week 4: Search Interface, API & Responsible Use
**Engineering Focus:** Deliver an explainable application with clear limits and privacy safeguards.

- **Day 16 — FastAPI Backend Service & Input Validation**
  - Build `src/api/main.py` with endpoints for health check, job search/filtering, resume upload & ephemeral matching, and match explanation retrieval. Enforce strict file-type/size validation, clean error schemas, and no PII retention.
- **Day 17 — Streamlit Pages 1 & 2: Job Search & Match Results**
  - Build `app/streamlit_app.py` with multipage navigation:
    - Page 1 (`Job Search`): Filter jobs by role family, work mode, experience level, and required skills.
    - Page 2 (`Match Results`): Upload or pick a sample resume, view advisory match score breakdown (semantic vs explicit skill overlap), and inspect supporting text evidence.
- **Day 18 — Streamlit Pages 3 & 4: Skill Gap Summary & Evaluation**
  - Add Page 3 (`Skill Gap Summary`): Matched skills vs skills listed by the job but not detected in the resume, grouped by taxonomy category.
  - Add Page 4 (`Evaluation`): Extraction precision/recall, `Precision@K` / `nDCG@K`, common errors, and explicit model limitations.
- **Day 19 — Privacy, Deletion/Retention Controls & End-to-End Testing**
  - Implement ephemeral upload deletion / data retention controls, test varied PDF/DOCX formats, verify displayed explanations strictly match extracted source text, and write API/privacy integration tests (`tests/test_api_and_privacy.py`).
- **Day 20 — Final Report, Presentation & Repository Polish**
  - Finalize `docs/final_report.md` (methodology, evaluation, fairness/privacy, limitations, human-in-the-loop recommendations), `docs/presentation_outline.md`, and complete `README.md` with exact model versions, dependency lock (`requirements.txt`), and setup verification.
