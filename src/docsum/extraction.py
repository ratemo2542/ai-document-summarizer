"""Bounded, local document text extraction."""

from pathlib import Path
from zipfile import ZipFile

from docx import Document
from pypdf import PdfReader

from docsum.config import DEFAULT_LIMITS, Limits, SUPPORTED_EXTENSIONS
from docsum.errors import (
    DocumentLimitError,
    DocumentReadError,
    UnsupportedFileTypeError,
)


def extract_text(path: str | Path, limits: Limits = DEFAULT_LIMITS) -> str:
    """Extract text from a supported file without writing its contents elsewhere."""
    source = Path(path)

    if source.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileTypeError(
            f"Unsupported file type: {source.suffix or '[no extension]'}. "
            "Supported formats are PDF, DOCX, and TXT."
        )

    try:
        size = source.stat().st_size
    except OSError as exc:
        raise DocumentReadError("The document could not be accessed.") from exc

    if size > limits.max_file_bytes:
        raise DocumentLimitError(
            f"File exceeds the {limits.max_file_bytes // (1024 * 1024)} MB size limit."
        )

    try:
        extension = source.suffix.lower()
        if extension == ".txt":
            text = source.read_text(encoding="utf-8-sig")
        elif extension == ".pdf":
            text = _extract_pdf(source, limits)
        else:
            _validate_docx_archive(source, limits)
            document = Document(source)
            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            )
    except (DocumentLimitError, UnsupportedFileTypeError, DocumentReadError):
        raise
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise DocumentReadError(
            "The document could not be read. It may be damaged, encrypted, or invalid."
        ) from exc
    except Exception as exc:
        # Parser libraries may raise format-specific exceptions; do not expose internals.
        raise DocumentReadError("The document could not be read safely.") from exc

    text = text.strip()
    if len(text) > limits.max_extracted_characters:
        raise DocumentLimitError(
            f"Extracted text exceeds the {limits.max_extracted_characters:,} character limit."
        )
    if not text:
        raise DocumentReadError(
            "No readable text was found. Scanned PDFs require OCR, which is not supported yet."
        )
    return text


def _validate_docx_archive(path: Path, limits: Limits) -> None:
    """Reject suspiciously large DOCX archives before the XML parser reads them."""
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > limits.max_docx_entries:
            raise DocumentLimitError("DOCX contains too many archive entries.")

        total_uncompressed = sum(entry.file_size for entry in entries)
        if total_uncompressed > limits.max_docx_uncompressed_bytes:
            raise DocumentLimitError("DOCX expands beyond the allowed processing limit.")

        for entry in entries:
            if entry.file_size > 0 and entry.compress_size == 0:
                raise DocumentLimitError("DOCX contains an invalid compressed entry.")
            if entry.compress_size > 0:
                ratio = entry.file_size / entry.compress_size
                if ratio > limits.max_docx_compression_ratio:
                    raise DocumentLimitError("DOCX compression ratio exceeds the safety limit.")


def _extract_pdf(path: Path, limits: Limits) -> str:
    reader = PdfReader(str(path), strict=True)
    if reader.is_encrypted:
        raise DocumentReadError("Encrypted PDFs are not supported.")
    if len(reader.pages) > limits.max_pdf_pages:
        raise DocumentLimitError(
            f"PDF exceeds the {limits.max_pdf_pages} page limit."
        )

    parts: list[str] = []
    total = 0
    for page in reader.pages:
        page_text = page.extract_text() or ""
        total += len(page_text)
        if total > limits.max_extracted_characters:
            raise DocumentLimitError(
                f"Extracted text exceeds the {limits.max_extracted_characters:,} character limit."
            )
        parts.append(page_text)
    return "\n".join(parts)
