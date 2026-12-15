"""PDF, DOCX, and TXT text extraction with explicit failure categorization.

Preserves traceable source paths and SHA-256 content hashes without exposing
personal identifiers. Categorizes failures into deterministic error categories
such as 'scanned_pdf', 'corrupt_file', 'empty_text', and 'unsupported_format'.
"""

from dataclasses import asdict, dataclass, field
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
import zipfile

from docx import Document as DocxDocument
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import pdfplumber
from pypdf import PdfReader

from src.config import PROJECT_ROOT, settings


SUPPORTED_FORMATS = {"pdf", "docx", "txt"}


@dataclass
class ExtractionResult:
    """Structured output of extracting text from a single source document."""

    source_label: str
    source_path: str
    file_format: str
    file_hash_sha256: str
    extraction_status: str  # 'success' | 'partial' | 'failed'
    error_category: Optional[str] = None
    extractor_used: str = "none"
    page_count: int = 0
    raw_char_count: int = 0
    raw_text: str = ""
    headers_detected: List[str] = field(default_factory=list)
    footers_detected: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """Return a JSON-serializable dictionary representation."""
        return asdict(self)


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest for an immutable source file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _relative_source_path(path: Path, base_dir: Optional[Path] = None) -> str:
    root = base_dir or PROJECT_ROOT
    try:
        return str(path.resolve().relative_to(root.resolve()))
    except ValueError:
        return str(path)


def _extract_pdf(path: Path, source_label: str, source_path: str, file_hash: str) -> ExtractionResult:
    """Extract text from a PDF using pdfplumber with pypdf fallback and scanned-PDF detection."""
    warnings: List[str] = []
    page_texts: List[str] = []
    images_found = False
    page_count = 0
    extractor_used = "pdfplumber"

    try:
        with pdfplumber.open(str(path)) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                if page.images:
                    images_found = True
                text = (page.extract_text(layout=False) or "").strip()
                page_texts.append(text)
    except Exception as exc:
        # Try pypdf as fallback before classifying file as corrupt
        warnings.append(f"pdfplumber_error:{type(exc).__name__}")
        page_texts = []

    if not any(page_texts):
        try:
            reader = PdfReader(str(path))
            page_count = len(reader.pages)
            pypdf_texts: List[str] = []
            for page in reader.pages:
                if getattr(page, "images", None):
                    if len(page.images) > 0:
                        images_found = True
                pypdf_texts.append((page.extract_text() or "").strip())
            if any(pypdf_texts):
                page_texts = pypdf_texts
                extractor_used = "pypdf_fallback"
                warnings.append("fallback_to_pypdf_used")
        except Exception as exc:
            return ExtractionResult(
                source_label=source_label,
                source_path=source_path,
                file_format="pdf",
                file_hash_sha256=file_hash,
                extraction_status="failed",
                error_category="corrupt_file",
                extractor_used="none",
                page_count=page_count,
                warnings=warnings + [f"pypdf_error:{type(exc).__name__}"],
            )

    combined = "\n\n".join(t for t in page_texts if t).strip()
    if not combined:
        error_category = "scanned_pdf" if images_found else "empty_text"
        if images_found:
            warnings.append("pdf_contains_images_without_text_layer")
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format="pdf",
            file_hash_sha256=file_hash,
            extraction_status="failed",
            error_category=error_category,
            extractor_used=extractor_used,
            page_count=page_count,
            raw_char_count=0,
            raw_text="",
            warnings=warnings,
        )

    empty_pages = sum(1 for t in page_texts if not t)
    status = "partial" if (page_count > 1 and empty_pages > 0) else "success"
    if status == "partial":
        warnings.append(f"empty_pages_count:{empty_pages}")

    return ExtractionResult(
        source_label=source_label,
        source_path=source_path,
        file_format="pdf",
        file_hash_sha256=file_hash,
        extraction_status=status,
        error_category=None,
        extractor_used=extractor_used,
        page_count=page_count,
        raw_char_count=len(combined),
        raw_text=combined,
        warnings=warnings,
    )


def _iter_docx_body_blocks(doc: DocxDocument) -> List[str]:
    """Extract DOCX paragraphs and table rows in their true document order."""
    blocks: List[str] = []
    body = doc.element.body
    for child in body.iterchildren():
        if isinstance(child, CT_P):
            para = Paragraph(child, doc)
            txt = para.text.strip()
            if txt:
                blocks.append(txt)
        elif isinstance(child, CT_Tbl):
            table = Table(child, doc)
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    blocks.append(" | ".join(cells))
    return blocks


def _extract_docx(path: Path, source_label: str, source_path: str, file_hash: str) -> ExtractionResult:
    """Extract text from DOCX paragraphs, tables, headers, and footers."""
    try:
        doc = DocxDocument(str(path))
    except (zipfile.BadZipFile, Exception) as exc:
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format="docx",
            file_hash_sha256=file_hash,
            extraction_status="failed",
            error_category="corrupt_file",
            extractor_used="python_docx",
            warnings=[f"docx_error:{type(exc).__name__}"],
        )

    headers_detected: List[str] = []
    footers_detected: List[str] = []
    for section in doc.sections:
        for para in section.header.paragraphs:
            txt = para.text.strip()
            if txt and txt not in headers_detected:
                headers_detected.append(txt)
        for para in section.footer.paragraphs:
            txt = para.text.strip()
            if txt and txt not in footers_detected:
                footers_detected.append(txt)

    body_blocks = _iter_docx_body_blocks(doc)
    all_parts = headers_detected + body_blocks + footers_detected
    combined = "\n".join(all_parts).strip()

    if not combined:
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format="docx",
            file_hash_sha256=file_hash,
            extraction_status="failed",
            error_category="empty_text",
            extractor_used="python_docx",
            page_count=len(doc.sections),
        )

    return ExtractionResult(
        source_label=source_label,
        source_path=source_path,
        file_format="docx",
        file_hash_sha256=file_hash,
        extraction_status="success",
        error_category=None,
        extractor_used="python_docx",
        page_count=len(doc.sections),
        raw_char_count=len(combined),
        raw_text=combined,
        headers_detected=headers_detected,
        footers_detected=footers_detected,
    )


def _extract_txt(path: Path, source_label: str, source_path: str, file_hash: str) -> ExtractionResult:
    """Extract plain text with UTF-8 primary decode and cp1252/latin-1 fallback."""
    warnings: List[str] = []
    raw_bytes = path.read_bytes()
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = raw_bytes.decode("cp1252", errors="replace")
        warnings.append("fallback_encoding_cp1252")

    cleaned = text.strip()
    if not cleaned:
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format="txt",
            file_hash_sha256=file_hash,
            extraction_status="failed",
            error_category="empty_text",
            extractor_used="utf8_text",
            page_count=1,
            warnings=warnings,
        )

    return ExtractionResult(
        source_label=source_label,
        source_path=source_path,
        file_format="txt",
        file_hash_sha256=file_hash,
        extraction_status="success",
        error_category=None,
        extractor_used="utf8_text",
        page_count=1,
        raw_char_count=len(cleaned),
        raw_text=cleaned,
        warnings=warnings,
    )


def extract_document(path: Path, base_dir: Optional[Path] = None) -> ExtractionResult:
    """Extract text from a PDF, DOCX, or TXT file with full status and error categorization."""
    file_path = Path(path)
    source_label = file_path.name
    source_path = _relative_source_path(file_path, base_dir=base_dir)
    ext = file_path.suffix.lower().lstrip(".") or "unknown"

    if not file_path.exists() or not file_path.is_file():
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format=ext,
            file_hash_sha256="",
            extraction_status="failed",
            error_category="file_not_found",
        )

    file_hash = compute_sha256(file_path)

    if ext not in SUPPORTED_FORMATS:
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format=ext,
            file_hash_sha256=file_hash,
            extraction_status="failed",
            error_category="unsupported_format",
        )

    if file_path.stat().st_size == 0:
        return ExtractionResult(
            source_label=source_label,
            source_path=source_path,
            file_format=ext,
            file_hash_sha256=file_hash,
            extraction_status="failed",
            error_category="empty_text",
        )

    if ext == "pdf":
        return _extract_pdf(file_path, source_label, source_path, file_hash)
    if ext == "docx":
        return _extract_docx(file_path, source_label, source_path, file_hash)
    return _extract_txt(file_path, source_label, source_path, file_hash)


def extract_raw_corpus(raw_root: Optional[Path] = None) -> List[ExtractionResult]:
    """Run extraction across all resumes and job descriptions in data/raw/."""
    root = raw_root or settings.data_raw_dir
    results: List[ExtractionResult] = []
    for subdir in ("resumes", "job_descriptions"):
        folder = root / subdir
        if not folder.exists():
            continue
        for file_path in sorted(folder.iterdir()):
            if file_path.name.startswith(".") or not file_path.is_file():
                continue
            results.append(extract_document(file_path))
    return results


if __name__ == "__main__":
    extracted = extract_raw_corpus()
    succeeded = sum(1 for r in extracted if r.extraction_status == "success")
    print(f"Extracted {len(extracted)} documents ({succeeded} success):")
    for item in extracted:
        err = f" [{item.error_category}]" if item.error_category else ""
        print(
            f"  - {item.source_label}: status={item.extraction_status}{err}, "
            f"chars={item.raw_char_count}, engine={item.extractor_used}"
        )
