"""Structured synthetic dataset definitions for Project 2 sample corpus.

Provenance & Licensing:
    100% synthetically authored for the Resume Intelligence & Job Matching System
    internship project. Contains no real candidate information, no real company names,
    and no third-party copyrighted text. Placeholder contact strings (used strictly to
    verify PII redaction in Week 1) follow RFC 2606 (.invalid domain) and fictional
    555-01xx numbering conventions.
"""

from typing import Dict, List


SYNTHETIC_RESUMES: List[Dict] = [
    {
        "doc_label": "res_001_ds_single_col",
        "filename": "res_001_ds_single_col.pdf",
        "file_format": "pdf",
        "layout_type": "single_column_with_pii_placeholders",
        "target_role_family": "Data Science",
        "notes": "Clean single-column PDF with RFC-2606 email and 555-01xx phone to test PII redaction.",
        "header_line": "Candidate ID: SYN-001 | candidate.01@example.invalid | +1-555-0101",
        "footer_line": "",
        "sections": [
            (
                "SUMMARY",
                [
                    "Data Scientist with 3 years of experience building NLP and predictive analytics pipelines.",
                    "Focused on interpretable model evaluation, feature engineering, and production APIs.",
                ],
            ),
            (
                "TECHNICAL SKILLS",
                [
                    "Languages & Querying: Python, SQL, PostgreSQL",
                    "Data & ML: pandas, NumPy, scikit-learn, XGBoost, statsmodels",
                    "NLP & APIs: spaCy, sentence-transformers, FastAPI, Streamlit, Git",
                ],
            ),
            (
                "EXPERIENCE",
                [
                    "Data Scientist — Example Analytics Lab (2024–2026)",
                    "• Built an NLP text classification and semantic search workflow using spaCy and sentence-transformers.",
                    "• Designed PostgreSQL schemas and FastAPI endpoints serving batch and real-time predictions.",
                    "• Evaluated ranking models using Precision@K and nDCG@K on manually reviewed benchmarks.",
                    "Junior Data Analyst — Sample Retail Group (2023–2024)",
                    "• Automated weekly reporting pipelines in Python and pandas, reducing manual effort by 40%.",
                ],
            ),
            (
                "EDUCATION",
                [
                    "B.Tech in Computer Science & Data Engineering (2023)",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_002_ml_bullets_headers",
        "filename": "res_002_ml_bullets_headers.docx",
        "file_format": "docx",
        "layout_type": "docx_bullets_table_headers_footers",
        "target_role_family": "ML Engineering",
        "notes": "DOCX with repeated page header/footer, bullet lists, and a structured skills table.",
        "header_line": "CONFIDENTIAL SYNTHETIC RESUME — CANDIDATE SYN-002 — PAGE HEADER",
        "footer_line": "SYN-002 | Generated Synthetic Portfolio | Page Footer",
        "sections": [
            (
                "PROFILE",
                [
                    "Machine Learning Engineer specializing in deep learning embeddings, containerization, and MLOps.",
                ],
            ),
            (
                "SKILLS_TABLE",
                [
                    ("Category", "Skills"),
                    ("Programming", "Python, Bash, SQL"),
                    ("ML / Deep Learning", "PyTorch, scikit-learn, sentence-transformers, Hugging Face"),
                    ("MLOps & Cloud", "Docker, Kubernetes, AWS, MLflow, FastAPI, GitHub Actions"),
                ],
            ),
            (
                "EXPERIENCE",
                [
                    "ML Engineer — CloudScale Synthetic Systems (2023–2026)",
                    "Trained and quantized dense retrieval models with PyTorch and sentence-transformers.",
                    "Deployed containerized inference services on Kubernetes and AWS using Docker and FastAPI.",
                    "Tracked experiments and model registries with MLflow and automated CI/CD checks.",
                ],
            ),
            (
                "QUALIFICATIONS",
                [
                    "M.S. in Machine Learning (2023)",
                    "AWS Certified Machine Learning – Specialty",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_003_da_multicolumn",
        "filename": "res_003_da_multicolumn.pdf",
        "file_format": "pdf",
        "layout_type": "two_column_sidebar",
        "target_role_family": "Data Analytics",
        "notes": "Two-column PDF with left sidebar skills and right main experience to test reading-order behavior.",
        "header_line": "Candidate SYN-003 | Data & BI Analyst",
        "footer_line": "Synthetic Resume Corpus — Two-Column Layout",
        "sidebar_sections": [
            (
                "CORE SKILLS",
                [
                    "SQL",
                    "PostgreSQL",
                    "Tableau",
                    "Power BI",
                    "Microsoft Excel",
                    "Python",
                    "pandas",
                    "A/B Testing",
                    "DAX",
                ],
            ),
            (
                "EDUCATION",
                [
                    "B.Sc. in Statistics",
                    "Google Data Analytics Certificate",
                ],
            ),
        ],
        "sections": [
            (
                "SUMMARY",
                [
                    "Analytical Data Analyst experienced in SQL data modeling, KPI dashboards, and experimentation.",
                ],
            ),
            (
                "PROFESSIONAL EXPERIENCE",
                [
                    "Data Analyst — Metro Commerce Sandbox (2024–2026)",
                    "• Wrote complex PostgreSQL queries and CTEs to audit retention and funnel conversion.",
                    "• Built interactive Power BI and Tableau executive dashboards tracking weekly cohorts.",
                    "• Conducted A/B testing analysis in Python and Excel to measure campaign lift.",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_004_nlp_synonym_heavy",
        "filename": "res_004_nlp_synonym_heavy.docx",
        "file_format": "docx",
        "layout_type": "synonym_and_abbreviation_heavy",
        "target_role_family": "ML Engineering",
        "notes": "Uses common abbreviations/synonyms (Postgres, k8s, sklearn, JS, Py) to test skill normalization.",
        "header_line": "Candidate SYN-004 | Applied NLP Developer | syn04@example.com",
        "footer_line": "",
        "sections": [
            (
                "SUMMARY",
                [
                    "Applied AI developer building semantic search pipelines and REST APIs with modern NLP tooling.",
                ],
            ),
            (
                "EXPERIENCE & STACK",
                [
                    "• Built semantic similarity services using Hugging Face Transformers, sentence-transformers, and sklearn.",
                    "• Managed relational storage in Postgres and vectorized document chunks for RAG search.",
                    "• Containerized microservices with Docker and deployed workloads to k8s clusters on GCP.",
                    "• Developed lightweight frontend demos in JS and React alongside Python backend services.",
                ],
            ),
            (
                "QUALIFICATIONS",
                [
                    "B.E. in Computer Engineering (2024)",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_005_backend_python",
        "filename": "res_005_backend_python.pdf",
        "file_format": "pdf",
        "layout_type": "unicode_bullets_and_smart_quotes",
        "target_role_family": "Backend Engineering",
        "notes": "Contains Unicode punctuation (smart quotes, em-dashes, bullets) to test text normalization.",
        "header_line": "Candidate SYN-005 — Backend Software Engineer | +1 (555) 014-8821",
        "footer_line": "Page 1 of 1 — Synthetic Corpus",
        "sections": [
            (
                "SUMMARY",
                [
                    "Backend Engineer focused on “high-reliability” REST APIs, relational databases, and automated testing.",
                ],
            ),
            (
                "TECHNICAL TOOLKIT",
                [
                    "• Languages: Python, SQL, JavaScript",
                    "• Frameworks: FastAPI, Django, Pydantic, SQLAlchemy",
                    "• Infrastructure: PostgreSQL, Redis, Docker, Git, pytest, CI/CD",
                ],
            ),
            (
                "EXPERIENCE",
                [
                    "Backend Developer — FinSandbox Services (2023–2026)",
                    "– Designed modular FastAPI microservices backed by PostgreSQL and Redis caching.",
                    "– Implemented schema migrations, input validation, and 90%+ pytest coverage.",
                    "– Reduced p95 API latency by 35% through query indexing and connection pooling.",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_006_incomplete_sparse",
        "filename": "res_006_incomplete_sparse.docx",
        "file_format": "docx",
        "layout_type": "sparse_incomplete_resume",
        "target_role_family": "Data Analytics",
        "notes": "Intentionally brief/incomplete resume to test Week 3 ranking stability on sparse inputs.",
        "header_line": "Candidate SYN-006",
        "footer_line": "",
        "sections": [
            (
                "OBJECTIVE",
                [
                    "Seeking entry-level data internship.",
                ],
            ),
            (
                "SKILLS",
                [
                    "Python, SQL, Excel, Git",
                ],
            ),
            (
                "PROJECTS",
                [
                    "Analyzed public sales spreadsheet using pandas and created basic bar charts.",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_007_keyword_trap_pm",
        "filename": "res_007_keyword_trap_pm.pdf",
        "file_format": "pdf",
        "layout_type": "misleading_keyword_overlap",
        "target_role_family": "Product Management",
        "notes": "Mentions engineering buzzwords in stakeholder/coordination context to test misleading keyword overlap.",
        "header_line": "Candidate SYN-007 | Technical Product Manager",
        "footer_line": "",
        "sections": [
            (
                "SUMMARY",
                [
                    "Product Manager leading cross-functional software and analytics roadmaps using Agile and Jira.",
                ],
            ),
            (
                "EXPERIENCE",
                [
                    "Technical Product Manager — Horizon Digital Mock (2022–2026)",
                    "• Partnered with Python, FastAPI, and Kubernetes engineering teams to prioritize quarterly backlogs.",
                    "• Defined user stories and acceptance criteria for machine learning and NLP search initiatives.",
                    "• Reviewed SQL dashboard metrics with stakeholders to guide product strategy and pricing.",
                    "• Facilitated sprint planning, stakeholder alignment, and go-to-market launches.",
                ],
            ),
            (
                "SKILLS & TOOLS",
                [
                    "Product Strategy, Agile, Scrum, Jira, Roadmapping, Stakeholder Management, SQL (basic literacy)",
                ],
            ),
        ],
    },
    {
        "doc_label": "res_008_scanned_image_only",
        "filename": "res_008_scanned_image_only.pdf",
        "file_format": "pdf",
        "layout_type": "scanned_image_only_no_text_layer",
        "target_role_family": "Data Science",
        "notes": "Rasterized PNG embedded inside PDF with zero selectable text layer to test scanned_pdf detection.",
        "image_text_lines": [
            "CANDIDATE SYN-008 (SCANNED IMAGE RESUME)",
            "Skills: Python, SQL, scikit-learn, Docker",
            "Experience: Built churn prediction notebooks.",
            "Note: This PDF contains only a raster image and no text layer.",
        ],
    },
]


SYNTHETIC_JOB_DESCRIPTIONS: List[Dict] = [
    {
        "doc_label": "jd_001_data_scientist_nlp",
        "filename": "jd_001_data_scientist_nlp.pdf",
        "file_format": "pdf",
        "job_title": "Data Scientist (NLP & Search)",
        "role_family": "Data Science",
        "experience_level": "Mid",
        "location": "Remote",
        "work_mode": "remote",
        "paragraphs": [
            "Role Overview: We are looking for a Data Scientist to build explainable NLP and semantic search workflows.",
            "Responsibilities:",
            "• Extract structured entities and domain skills from unstructured documents using spaCy and Python.",
            "• Generate dense embeddings with sentence-transformers and evaluate retrieval quality using Precision@K and nDCG@K.",
            "• Collaborate with engineering to expose validated outputs through FastAPI and PostgreSQL.",
            "Required Skills: Python, spaCy, sentence-transformers, scikit-learn, pandas, SQL, PostgreSQL, FastAPI, Git.",
            "Preferred: Streamlit, Docker, experience with model evaluation and error analysis.",
        ],
    },
    {
        "doc_label": "jd_002_ml_engineer_platform",
        "filename": "jd_002_ml_engineer_platform.docx",
        "file_format": "docx",
        "job_title": "Machine Learning Engineer (MLOps & Inference)",
        "role_family": "ML Engineering",
        "experience_level": "Mid-Senior",
        "location": "Bengaluru, IN",
        "work_mode": "hybrid",
        "paragraphs": [
            "Role Overview: Join our ML platform team to train, containerize, and scale embedding and ranking models.",
            "Key Qualifications:",
            "• 3+ years building production ML services in Python and PyTorch.",
            "• Hands-on experience with Docker, Kubernetes, AWS, and CI/CD pipelines.",
            "• Familiarity with MLflow experiment tracking, FastAPI model serving, and scikit-learn.",
            "• Strong software engineering habits including automated testing and version control with Git.",
        ],
    },
    {
        "doc_label": "jd_003_data_analyst_bi",
        "filename": "jd_003_data_analyst_bi.txt",
        "file_format": "txt",
        "job_title": "Junior Data Analyst",
        "role_family": "Data Analytics",
        "experience_level": "Entry",
        "location": "Mumbai, IN",
        "work_mode": "onsite",
        "paragraphs": [
            "Role Overview: Entry-level Data Analyst supporting commercial reporting, funnel tracking, and experiment analysis.",
            "Requirements:",
            "- Proficiency in SQL and PostgreSQL for querying transactional tables.",
            "- Experience building dashboards in Tableau or Power BI and analyzing data in Microsoft Excel.",
            "- Working knowledge of Python and pandas for data cleaning and A/B testing analysis.",
            "- Bachelor's degree in Statistics, Computer Science, Economics, or related quantitative field.",
        ],
    },
    {
        "doc_label": "jd_004_backend_fastapi",
        "filename": "jd_004_backend_fastapi.docx",
        "file_format": "docx",
        "job_title": "Backend Python Engineer (FastAPI & PostgreSQL)",
        "role_family": "Backend Engineering",
        "experience_level": "Mid",
        "location": "Remote",
        "work_mode": "remote",
        "paragraphs": [
            "Role Overview: Build reliable, low-latency REST APIs and data ingestion pipelines for our document platform.",
            "Requirements:",
            "• Strong Python 3.9+ skills with FastAPI, Pydantic, and SQLAlchemy.",
            "• Deep experience designing PostgreSQL schemas, indexing queries, and integrating Redis caching.",
            "• Experience with Docker, pytest unit/integration testing, and Git-based CI/CD workflows.",
        ],
    },
    {
        "doc_label": "jd_005_analytics_engineer",
        "filename": "jd_005_analytics_engineer.txt",
        "file_format": "txt",
        "job_title": "Analytics Engineer",
        "role_family": "Data Engineering",
        "experience_level": "Mid",
        "location": "Hyderabad, IN",
        "work_mode": "hybrid",
        "paragraphs": [
            "Role Overview: Own modular data transformations between raw warehouse tables and BI dashboards.",
            "Required Skills: SQL, dbt, Snowflake, Airflow, Python, PostgreSQL, Git.",
            "Responsibilities: Build tested dbt models, orchestrate DAGs in Airflow, and partner with Data Analysts.",
        ],
    },
    {
        "doc_label": "jd_006_short_ml_intern",
        "filename": "jd_006_short_ml_intern.txt",
        "file_format": "txt",
        "job_title": "Machine Learning Intern",
        "role_family": "Data Science",
        "experience_level": "Entry",
        "location": "Remote",
        "work_mode": "remote",
        "paragraphs": [
            "Short Role Summary: ML Intern working on tabular classification and data cleaning.",
            "Must-have: Python, pandas, scikit-learn, SQL, Git.",
        ],
    },
    {
        "doc_label": "jd_007_fullstack_java_js",
        "filename": "jd_007_fullstack_java_js.pdf",
        "file_format": "pdf",
        "job_title": "Full-Stack Software Engineer (Java & React)",
        "role_family": "Backend Engineering",
        "experience_level": "Mid",
        "location": "Pune, IN",
        "work_mode": "hybrid",
        "paragraphs": [
            "Role Overview: Develop customer-facing web applications backed by Java Spring Boot microservices.",
            "Requirements:",
            "• 2+ years building backend services in Java and Spring Boot.",
            "• Strong frontend skills in JavaScript, TypeScript, and React.",
            "• Database experience with PostgreSQL and containerization using Docker and Git.",
        ],
    },
    {
        "doc_label": "jd_008_technical_pm",
        "filename": "jd_008_technical_pm.docx",
        "file_format": "docx",
        "job_title": "Technical Product Manager (AI Platform)",
        "role_family": "Product Management",
        "experience_level": "Mid-Senior",
        "location": "Remote",
        "work_mode": "remote",
        "paragraphs": [
            "Role Overview: Lead product discovery, roadmap prioritization, and cross-functional delivery for ML tools.",
            "Requirements:",
            "• 3+ years in Technical Product Management using Agile, Scrum, and Jira.",
            "• Strong stakeholder management, product strategy, and user research experience.",
            "• Ability to interpret SQL metrics and partner closely with data science and backend teams.",
        ],
    },
    {
        "doc_label": "jd_009_genai_engineer",
        "filename": "jd_009_genai_engineer.txt",
        "file_format": "txt",
        "job_title": "Applied AI / Semantic Search Engineer",
        "role_family": "ML Engineering",
        "experience_level": "Mid",
        "location": "Remote",
        "work_mode": "remote",
        "paragraphs": [
            "Role Overview: Design semantic matching, embedding retrieval, and explainable ranking systems.",
            "Required Stack: Python, Hugging Face Transformers, sentence-transformers, scikit-learn, FastAPI, Docker.",
            "Bonus: PostgreSQL, Streamlit, Kubernetes, and evaluation benchmark design.",
        ],
    },
    {
        "doc_label": "jd_010_bi_developer",
        "filename": "jd_010_bi_developer.pdf",
        "file_format": "pdf",
        "job_title": "Business Intelligence Developer",
        "role_family": "Data Analytics",
        "experience_level": "Mid",
        "location": "Chennai, IN",
        "work_mode": "onsite",
        "paragraphs": [
            "Role Overview: Build enterprise financial and operational dashboards with clean semantic data models.",
            "Requirements:",
            "• Expert-level Power BI, DAX, SQL, and relational ETL pipelines.",
            "• Strong Microsoft Excel modeling and stakeholder reporting skills.",
            "• Familiarity with Tableau or Python for ad-hoc data validation is a plus.",
        ],
    },
]
