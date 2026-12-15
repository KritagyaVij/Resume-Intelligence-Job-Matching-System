"""Unit and corpus tests for Day 3 PDF, DOCX, and TXT text extraction."""

from pathlib import Path

from src.document_processing.extractors import extract_document, extract_raw_corpus


def test_extract_raw_corpus_counts_and_scanned_pdf_detection():
    """All 17 text-bearing raw files should succeed; res_008 must be flagged as scanned_pdf."""
    results = extract_raw_corpus()
    assert len(results) == 18

    by_name = {r.source_label: r for r in results}
    succeeded = [r for r in results if r.extraction_status == "success"]
    failed = [r for r in results if r.extraction_status == "failed"]

    assert len(succeeded) == 17
    assert len(failed) == 1
    assert failed[0].source_label == "res_008_scanned_image_only.pdf"
    assert failed[0].error_category == "scanned_pdf"
    assert failed[0].raw_text == ""

    for item in succeeded:
        assert len(item.file_hash_sha256) == 64
        assert item.raw_char_count > 0
        assert item.source_path.startswith("data/raw/")

    assert "data/raw/resumes/res_001_ds_single_col.pdf" == by_name["res_001_ds_single_col.pdf"].source_path


def test_docx_extracts_tables_headers_and_footers():
    """DOCX extractor must read table cells and track detected headers and footers."""
    results = {r.source_label: r for r in extract_raw_corpus()}
    res002 = results["res_002_ml_bullets_headers.docx"]

    assert res002.extraction_status == "success"
    assert "PyTorch" in res002.raw_text
    assert "Kubernetes" in res002.raw_text
    assert "MLflow" in res002.raw_text
    assert len(res002.headers_detected) == 1
    assert len(res002.footers_detected) == 1


def test_two_column_pdf_extracts_both_sidebar_and_main_text():
    """Two-column PDF should retain skills from sidebar and experience from main column."""
    results = {r.source_label: r for r in extract_raw_corpus()}
    res003 = results["res_003_da_multicolumn.pdf"]

    assert res003.extraction_status == "success"
    assert "Power BI" in res003.raw_text
    assert "Tableau" in res003.raw_text
    assert "PostgreSQL queries" in res003.raw_text


def test_failure_categories_for_corrupt_empty_unsupported_and_missing(tmp_path):
    """Extractor should deterministically classify all non-success edge cases."""
    missing = extract_document(tmp_path / "does_not_exist.pdf")
    assert missing.extraction_status == "failed"
    assert missing.error_category == "file_not_found"

    unsupported = tmp_path / "notes.csv"
    unsupported.write_text("a,b\n1,2\n", encoding="utf-8")
    res_unsup = extract_document(unsupported, base_dir=tmp_path)
    assert res_unsup.extraction_status == "failed"
    assert res_unsup.error_category == "unsupported_format"

    empty_txt = tmp_path / "empty.txt"
    empty_txt.write_text("   \n\t ", encoding="utf-8")
    res_empty = extract_document(empty_txt, base_dir=tmp_path)
    assert res_empty.extraction_status == "failed"
    assert res_empty.error_category == "empty_text"

    zero_pdf = tmp_path / "zero.pdf"
    zero_pdf.write_bytes(b"")
    res_zero = extract_document(zero_pdf, base_dir=tmp_path)
    assert res_zero.extraction_status == "failed"
    assert res_zero.error_category == "empty_text"

    corrupt_pdf = tmp_path / "broken.pdf"
    corrupt_pdf.write_bytes(b"%PDF-1.4\nnot a valid pdf body")
    res_corrupt_pdf = extract_document(corrupt_pdf, base_dir=tmp_path)
    assert res_corrupt_pdf.extraction_status == "failed"
    assert res_corrupt_pdf.error_category == "corrupt_file"

    corrupt_docx = tmp_path / "broken.docx"
    corrupt_docx.write_bytes(b"PK\x03\x04corrupt zip bytes")
    res_corrupt_docx = extract_document(corrupt_docx, base_dir=tmp_path)
    assert res_corrupt_docx.extraction_status == "failed"
    assert res_corrupt_docx.error_category == "corrupt_file"


def test_txt_cp1252_fallback_decoding(tmp_path):
    """Plain text extractor should gracefully decode legacy cp1252 bytes with a warning."""
    legacy_txt = tmp_path / "legacy.txt"
    legacy_txt.write_bytes("Data Analyst \u2013 SQL & Python".encode("cp1252"))

    res = extract_document(legacy_txt, base_dir=tmp_path)
    assert res.extraction_status == "success"
    assert "Data Analyst \u2013 SQL & Python" == res.raw_text
    assert "fallback_encoding_cp1252" in res.warnings
