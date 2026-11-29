"""Centralized safety limits for document processing."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Limits:
    """Resource limits applied before and during document extraction."""

    max_file_bytes: int = 15 * 1024 * 1024
    max_pdf_pages: int = 100
    max_extracted_characters: int = 250_000


DEFAULT_LIMITS = Limits()
SUPPORTED_EXTENSIONS = frozenset({".pdf", ".docx", ".txt"})
