"""Helper utilities for the AI Text Summariser application."""

import re

import fitz

WORDS_PER_MINUTE = 200


def word_count(text: str) -> int:
    """Return the number of words in the given text."""
    if not text or not text.strip():
        return 0
    return len(text.split())


def reading_time_minutes(text: str) -> float:
    """Estimate reading time in minutes at 200 words per minute."""
    words = word_count(text)
    if words == 0:
        return 0.0
    return words / WORDS_PER_MINUTE


def reading_time_seconds(text: str) -> float:
    """Estimate reading time in seconds at 200 words per minute."""
    return reading_time_minutes(text) * 60


def extract_text_from_pdf(file) -> str:
    """Extract plain text from an uploaded PDF file using PyMuPDF."""
    file_bytes = file.read()
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()
    return "\n".join(pages)


def clean_text(text: str) -> str:
    """Strip extra whitespace and remove null bytes from text."""
    if not text:
        return ""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def truncate_for_api(text: str, max_chars: int = 15000) -> tuple[str, bool]:
    """
    Truncate text to max_chars for API submission.

    Returns:
        Tuple of (possibly truncated text, was_truncated flag).
    """
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars], True
