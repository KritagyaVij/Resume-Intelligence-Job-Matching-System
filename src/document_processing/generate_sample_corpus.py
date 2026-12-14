"""Generate the privacy-safe synthetic sample corpus in data/raw/.

Creates varied PDF, DOCX, and TXT resumes and job descriptions covering:
- Single-column PDF with synthetic RFC-2606 PII placeholders
- DOCX with repeated headers/footers, bullet lists, and tables
- Two-column sidebar PDF layout
- Synonym- and abbreviation-heavy resume
- Unicode bullets/smart quotes PDF
- Sparse/incomplete resume
- Misleading keyword-overlap resume
- Scanned image-only PDF (no embedded text layer)

Usage:
    python -m src.document_processing.generate_sample_corpus
"""

import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from docx import Document as DocxDocument
from fpdf import FPDF
from PIL import Image, ImageDraw

from src.config import settings
from src.document_processing.sample_corpus_data import (
    SYNTHETIC_JOB_DESCRIPTIONS,
    SYNTHETIC_RESUMES,
)


UNICODE_FONT_CANDIDATES = [
    Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]


def _find_unicode_font() -> Optional[Path]:
    for candidate in UNICODE_FONT_CANDIDATES:
        if candidate.exists():
            return candidate
    return None


def _setup_pdf_font(pdf: FPDF) -> Tuple[str, bool]:
    """Configure a Unicode-capable TTF font if available, else fall back to Helvetica."""
    font_path = _find_unicode_font()
    if font_path is not None:
        pdf.add_font("BodyUnicode", "", str(font_path))
        pdf.add_font("BodyUnicode", "B", str(font_path))
        return "BodyUnicode", True
    return "Helvetica", False


def _safe_text(text: str, unicode_enabled: bool) -> str:
    if unicode_enabled:
        return text
    replacements = {
        "\u2022": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u201c": '"',
        "\u201d": '"',
        "\u2019": "'",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _render_single_column_pdf(spec: Dict, output_path: Path) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    family, unicode_ok = _setup_pdf_font(pdf)

    if spec.get("header_line"):
        pdf.set_x(pdf.l_margin)
        pdf.set_font(family, "B", 11)
        pdf.multi_cell(pdf.epw, 7, _safe_text(spec["header_line"], unicode_ok))
        pdf.ln(2)

    for title, lines in spec["sections"]:
        pdf.set_x(pdf.l_margin)
        pdf.set_font(family, "B", 12)
        pdf.cell(pdf.epw, 8, _safe_text(title, unicode_ok), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(family, "", 10)
        for line in lines:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 6, _safe_text(line, unicode_ok))
        pdf.ln(3)

    if spec.get("footer_line"):
        pdf.set_y(-20)
        pdf.set_x(pdf.l_margin)
        pdf.set_font(family, "", 8)
        pdf.cell(pdf.epw, 6, _safe_text(spec["footer_line"], unicode_ok), align="C")

    pdf.output(str(output_path))


def _render_two_column_pdf(spec: Dict, output_path: Path) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    family, unicode_ok = _setup_pdf_font(pdf)

    # Top header banner
    pdf.set_font(family, "B", 13)
    pdf.cell(0, 9, _safe_text(spec["header_line"], unicode_ok), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    top_y = pdf.get_y()

    # Left sidebar (x=10..68)
    pdf.set_xy(10, top_y)
    for title, items in spec.get("sidebar_sections", []):
        pdf.set_x(10)
        pdf.set_font(family, "B", 11)
        pdf.cell(55, 7, _safe_text(title, unicode_ok), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(family, "", 9.5)
        for item in items:
            pdf.set_x(12)
            pdf.multi_cell(53, 5.5, _safe_text(f"• {item}", unicode_ok))
        pdf.ln(3)

    # Divider line
    pdf.line(70, top_y, 70, 260)

    # Right main column (x=76..200)
    pdf.set_xy(76, top_y)
    for title, lines in spec["sections"]:
        pdf.set_x(76)
        pdf.set_font(family, "B", 11)
        pdf.cell(122, 7, _safe_text(title, unicode_ok), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(family, "", 10)
        for line in lines:
            pdf.set_x(76)
            pdf.multi_cell(122, 6, _safe_text(line, unicode_ok))
        pdf.ln(3)

    if spec.get("footer_line"):
        pdf.set_xy(10, 275)
        pdf.set_font(family, "", 8)
        pdf.cell(0, 6, _safe_text(spec["footer_line"], unicode_ok), align="C")

    pdf.output(str(output_path))


def _render_scanned_image_pdf(spec: Dict, output_path: Path) -> None:
    """Create a rasterized image-only PDF with zero embedded text objects."""
    img = Image.new("RGB", (1200, 900), color="white")
    draw = ImageDraw.Draw(img)
    y = 80
    for idx, line in enumerate(spec["image_text_lines"]):
        draw.text((80, y), line, fill="black")
        y += 60 if idx == 0 else 45

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    pdf = FPDF()
    pdf.add_page()
    pdf.image(buf, x=10, y=15, w=190)
    pdf.output(str(output_path))


def _render_docx_resume(spec: Dict, output_path: Path) -> None:
    doc = DocxDocument()

    section = doc.sections[0]
    if spec.get("header_line"):
        header_para = section.header.paragraphs[0]
        header_para.text = spec["header_line"]
    if spec.get("footer_line"):
        footer_para = section.footer.paragraphs[0]
        footer_para.text = spec["footer_line"]

    for title, content in spec["sections"]:
        if title == "SKILLS_TABLE":
            doc.add_heading("TECHNICAL SKILLS", level=2)
            rows = content
            table = doc.add_table(rows=len(rows), cols=2)
            table.style = "Table Grid"
            for r_idx, (col_a, col_b) in enumerate(rows):
                table.cell(r_idx, 0).text = col_a
                table.cell(r_idx, 1).text = col_b
            continue

        doc.add_heading(title, level=2)
        for line in content:
            if title in {"EXPERIENCE", "EXPERIENCE & STACK"} and not line.endswith(")"):
                doc.add_paragraph(line.lstrip("• ").strip(), style="List Bullet")
            else:
                doc.add_paragraph(line)

    doc.save(str(output_path))


def _render_job_description(spec: Dict, output_path: Path) -> None:
    fmt = spec["file_format"]
    header = (
        f"Job Title: {spec['job_title']}\n"
        f"Role Family: {spec['role_family']} | Level: {spec['experience_level']} | "
        f"Location: {spec['location']} ({spec['work_mode']})"
    )
    body_lines = [header, ""] + spec["paragraphs"]

    if fmt == "txt":
        output_path.write_text("\n".join(body_lines) + "\n", encoding="utf-8")
    elif fmt == "docx":
        doc = DocxDocument()
        doc.add_heading(spec["job_title"], level=1)
        doc.add_paragraph(
            f"Role Family: {spec['role_family']} | Level: {spec['experience_level']} | "
            f"Location: {spec['location']} ({spec['work_mode']})"
        )
        for para in spec["paragraphs"]:
            if para.startswith("• "):
                doc.add_paragraph(para[2:].strip(), style="List Bullet")
            else:
                doc.add_paragraph(para)
        doc.save(str(output_path))
    elif fmt == "pdf":
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        family, unicode_ok = _setup_pdf_font(pdf)
        pdf.set_x(pdf.l_margin)
        pdf.set_font(family, "B", 13)
        pdf.multi_cell(pdf.epw, 8, _safe_text(spec["job_title"], unicode_ok))
        pdf.set_font(family, "", 10)
        for line in body_lines[1:]:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 6, _safe_text(line, unicode_ok))
        pdf.output(str(output_path))
    else:
        raise ValueError(f"Unsupported job description format: {fmt}")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate_corpus(raw_root: Optional[Path] = None, force: bool = False) -> Dict:
    """Generate all synthetic sample files and write corpus_manifest.json."""
    root = raw_root or settings.data_raw_dir
    resumes_dir = root / "resumes"
    jds_dir = root / "job_descriptions"
    resumes_dir.mkdir(parents=True, exist_ok=True)
    jds_dir.mkdir(parents=True, exist_ok=True)

    resume_entries: List[Dict] = []
    for spec in SYNTHETIC_RESUMES:
        out_path = resumes_dir / spec["filename"]
        if force or not out_path.exists():
            layout = spec["layout_type"]
            if spec["file_format"] == "docx":
                _render_docx_resume(spec, out_path)
            elif layout == "two_column_sidebar":
                _render_two_column_pdf(spec, out_path)
            elif layout == "scanned_image_only_no_text_layer":
                _render_scanned_image_pdf(spec, out_path)
            else:
                _render_single_column_pdf(spec, out_path)

        resume_entries.append(
            {
                "doc_label": spec["doc_label"],
                "doc_type": "resume",
                "filename": spec["filename"],
                "relative_path": f"data/raw/resumes/{spec['filename']}",
                "file_format": spec["file_format"],
                "layout_type": spec["layout_type"],
                "target_role_family": spec["target_role_family"],
                "sha256": _sha256_file(out_path),
                "size_bytes": out_path.stat().st_size,
                "notes": spec["notes"],
            }
        )

    jd_entries: List[Dict] = []
    for spec in SYNTHETIC_JOB_DESCRIPTIONS:
        out_path = jds_dir / spec["filename"]
        if force or not out_path.exists():
            _render_job_description(spec, out_path)

        jd_entries.append(
            {
                "doc_label": spec["doc_label"],
                "doc_type": "job_description",
                "filename": spec["filename"],
                "relative_path": f"data/raw/job_descriptions/{spec['filename']}",
                "file_format": spec["file_format"],
                "job_title": spec["job_title"],
                "role_family": spec["role_family"],
                "experience_level": spec["experience_level"],
                "location": spec["location"],
                "work_mode": spec["work_mode"],
                "sha256": _sha256_file(out_path),
                "size_bytes": out_path.stat().st_size,
            }
        )

    manifest = {
        "corpus_version": "1.0.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "provenance": "100% synthetic corpus authored for Project 2 (no real PII or third-party text).",
        "counts": {
            "resumes": len(resume_entries),
            "job_descriptions": len(jd_entries),
        },
        "resumes": resume_entries,
        "job_descriptions": jd_entries,
    }
    manifest_path = root / "corpus_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic Project 2 sample corpus.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate files even if they already exist in data/raw/.",
    )
    args = parser.parse_args()
    manifest = generate_corpus(force=args.force)
    print(
        f"Generated/verified corpus: {manifest['counts']['resumes']} resumes, "
        f"{manifest['counts']['job_descriptions']} job descriptions."
    )


if __name__ == "__main__":
    main()
