"""Text normalization, header/footer cleanup, and regex PII redaction.

Normalizes Unicode quirks, bullets, dashes, smart quotes, and whitespace while
removing detected headers/footers and scrubbing contact PII before storage.
"""

from dataclasses import asdict, dataclass, field
import re
from typing import Dict, Iterable, List, Optional
import unicodedata

from src.config import settings


EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# Matches 10-digit US/intl numbers (e.g. +1 (555) 014-8821, 555-010-0101)
# and 7-digit numbers with explicit country code (e.g. +1-555-0101),
# while intentionally NOT matching 4-digit year ranges like 2022-2026.
PHONE_REGEX = re.compile(
    r"(?<!\d)"
    r"(?:"
    r"\+\d{1,3}[\s.-](?:\(\d{3}\)[\s.-]?|\d{3}[\s.-])?\d{3}[\s.-]\d{4}"
    r"|"
    r"(?:\(\d{3}\)[\s.-]?|\d{3}[\s.-])\d{3}[\s.-]\d{4}"
    r")"
    r"(?!\d)"
)

PROFILE_URL_REGEX = re.compile(
    r"https?://(?:www\.)?(?:linkedin\.com|github\.com)/[^\s|]+",
    re.IGNORECASE,
)

PAGE_MARKER_REGEX = re.compile(
    r"^page\s+\d+(?:\s+of\s+\d+)?(?:\s*[-|].*)?$",
    re.IGNORECASE,
)

BULLET_LINE_REGEX = re.compile(r"^\s*[•●▪◦‣\*]\s*")
DASH_BULLET_REGEX = re.compile(r"^\s*-\s+")

_UNICODE_REPLACEMENTS = {
    "\u201c": '"',
    "\u201d": '"',
    "\u2018": "'",
    "\u2019": "'",
    "\u2013": "-",
    "\u2014": "-",
    "\u2212": "-",
    "\u00a0": " ",
    "\u200b": "",
    "\ufeff": "",
    "\u00ad": "",
}


@dataclass
class NormalizationResult:
    """Output of text normalization, header/footer removal, and PII scrubbing."""

    normalized_text: str
    headers_removed: int = 0
    footers_removed: int = 0
    pii_redacted_counts: Dict[str, int] = field(
        default_factory=lambda: {"emails": 0, "phones": 0, "urls": 0}
    )
    privacy_redacted: bool = True

    def to_dict(self) -> Dict:
        return asdict(self)


def _normalize_unicode_basic(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = unicodedata.normalize("NFKC", text)
    for src, dst in _UNICODE_REPLACEMENTS.items():
        text = text.replace(src, dst)
    return text


def _normalize_for_match(line: str) -> str:
    cleaned = _normalize_unicode_basic(line)
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def _strip_headers_and_footers(
    lines: List[str],
    headers_detected: Iterable[str],
    footers_detected: Iterable[str],
) -> tuple:
    header_set = {_normalize_for_match(h) for h in headers_detected if h and h.strip()}
    footer_set = {_normalize_for_match(f) for f in footers_detected if f and f.strip()}

    cleaned_lines: List[str] = []
    headers_removed = 0
    footers_removed = 0

    for line in lines:
        norm_line = _normalize_for_match(line)
        if norm_line and norm_line in header_set:
            headers_removed += 1
            continue
        if norm_line and (norm_line in footer_set or PAGE_MARKER_REGEX.match(norm_line)):
            footers_removed += 1
            continue
        cleaned_lines.append(line)

    return cleaned_lines, headers_removed, footers_removed


def _scrub_pii(text: str) -> tuple:
    text, email_count = EMAIL_REGEX.subn("[REDACTED_EMAIL]", text)
    text, phone_count = PHONE_REGEX.subn("[REDACTED_PHONE]", text)
    text, url_count = PROFILE_URL_REGEX.subn("[REDACTED_URL]", text)
    return text, {"emails": email_count, "phones": phone_count, "urls": url_count}


def normalize_text(
    raw_text: str,
    headers_detected: Optional[List[str]] = None,
    footers_detected: Optional[List[str]] = None,
    redact_pii: Optional[bool] = None,
) -> NormalizationResult:
    """Normalize extracted document text and scrub contact PII if enabled."""
    should_redact = settings.privacy_redact_pii if redact_pii is None else redact_pii

    if not raw_text or not raw_text.strip():
        return NormalizationResult(
            normalized_text="",
            privacy_redacted=should_redact,
        )

    text = _normalize_unicode_basic(raw_text)
    raw_lines = text.split("\n")

    lines_no_hf, headers_removed, footers_removed = _strip_headers_and_footers(
        raw_lines,
        headers_detected or [],
        footers_detected or [],
    )

    normalized_lines: List[str] = []
    for line in lines_no_hf:
        line = re.sub(r"[ \t]+", " ", line).strip()
        if not line:
            normalized_lines.append("")
            continue
        if BULLET_LINE_REGEX.match(line):
            line = BULLET_LINE_REGEX.sub("- ", line)
        elif DASH_BULLET_REGEX.match(line):
            line = DASH_BULLET_REGEX.sub("- ", line)
        normalized_lines.append(line)

    joined = "\n".join(normalized_lines)
    joined = re.sub(r"\n{3,}", "\n\n", joined).strip()

    pii_counts = {"emails": 0, "phones": 0, "urls": 0}
    if should_redact:
        joined, pii_counts = _scrub_pii(joined)

    return NormalizationResult(
        normalized_text=joined,
        headers_removed=headers_removed,
        footers_removed=footers_removed,
        pii_redacted_counts=pii_counts,
        privacy_redacted=should_redact,
    )
