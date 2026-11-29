"""Centralized safety limits for document processing."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Limits:
    """Resource limits applied before and during document extraction."""

    max_file_bytes: int = 15 * 1024 * 1024
    max_pdf_pages: int = 100
    max_extracted_characters: int = 250_000
    max_docx_entries: int = 2_000
    max_docx_uncompressed_bytes: int = 50 * 1024 * 1024
    max_docx_compression_ratio: int = 100


DEFAULT_LIMITS = Limits()
SUPPORTED_EXTENSIONS = frozenset({".pdf", ".docx", ".txt"})
