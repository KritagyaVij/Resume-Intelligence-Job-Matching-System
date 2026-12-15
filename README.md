# Project 2: Resume Intelligence & Job Matching System

> **Advisory Signal Notice:** This NLP-powered decision-support application extracts skills and compares resumes against job descriptions to surface skill overlap, missing listed skills, and supporting text evidence. Match scores are **advisory signals** and must **never** be treated as calibrated probabilities of suitability or used for automated hiring decisions.

## Project Status
- **Current Milestone:** Week 1, Day 3 — PDF (`pdfplumber` + `pypdf`), DOCX (`python-docx`), and TXT Text Extraction with Failure Categorization.
- See [docs/4_week_roadmap.md](docs/4_week_roadmap.md) for the full 20-day implementation plan and [docs/data_privacy_notes.md](docs/data_privacy_notes.md) for corpus provenance.

## Repository Structure
```text
├── data/
│   ├── raw/                  # Immutable permitted/synthetic source files (PDF, DOCX, JD text)
│   ├── interim/              # Normalized extracted text & local SQLite fallback DB
│   └── processed/            # Evaluation sets, extracted skills, and match outputs
├── docs/                     # 4-week roadmap, privacy notes, and final reports
├── notebooks/                # Numbered exploratory & evaluation notebooks
├── reports/figures/          # Generated evaluation charts and audit visuals
├── src/
│   ├── config.py             # Environment settings & path management
│   ├── db/                   # PostgreSQL/SQLite SQLAlchemy models and session management
│   ├── document_processing/  # PDF/DOCX extraction, text normalization, PII redaction
│   ├── skills/               # Versioned taxonomy & spaCy skill extraction
│   └── matching/             # Sentence-transformer embeddings, scoring, & ranking evaluation
├── tests/                    # Automated unit & integration tests
├── docker-compose.yml        # Local PostgreSQL 16 service
├── .env.example              # Environment template
└── requirements.txt          # Pinned Python dependencies
```

## Setup Instructions

### 1. Create and activate virtual environment (Python 3.9+)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Database Configuration (PostgreSQL or Automatic SQLite Fallback)
- **Option A — Automatic SQLite Fallback (zero setup):**  
  Leave `DATABASE_URL` unset. The application automatically stores data in `data/interim/resume_intelligence.db`.
- **Option B — PostgreSQL via Docker Compose:**  
  ```bash
  cp .env.example .env
  # Uncomment DATABASE_URL in .env, then start Postgres:
  docker compose up -d
  ```

### 3. Run Tests
```bash
pytest -v
```

## Recorded Environment & Models (Updated Incrementally)
- **Python:** 3.9+
- **Database:** PostgreSQL 16 (via SQLAlchemy 2.x + `psycopg2-binary`) with SQLite fallback
- **NLP / Embeddings / UI / API:** Added in Weeks 2–4 as each module is built.
