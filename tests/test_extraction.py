from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from docsum.config import Limits
from docsum.errors import DocumentLimitError, UnsupportedFileTypeError
from docsum.extraction import extract_text


def test_extracts_utf8_text_file(tmp_path: Path):
    source = tmp_path / "notes.txt"
    source.write_text("A useful document.", encoding="utf-8")
    assert extract_text(source) == "A useful document."


def test_rejects_unsupported_extension(tmp_path: Path):
    source = tmp_path / "notes.md"
    source.write_text("Not supported.", encoding="utf-8")
    with pytest.raises(UnsupportedFileTypeError):
        extract_text(source)


def test_rejects_file_over_size_limit(tmp_path: Path):
    source = tmp_path / "large.txt"
    source.write_text("123456", encoding="utf-8")
    with pytest.raises(DocumentLimitError):
        extract_text(source, Limits(max_file_bytes=5))


def test_rejects_extracted_text_over_limit(tmp_path: Path):
    source = tmp_path / "notes.txt"
    source.write_text("123456", encoding="utf-8")
    with pytest.raises(DocumentLimitError):
        extract_text(source, Limits(max_extracted_characters=5))


def test_rejects_docx_with_too_many_entries(tmp_path: Path):
    source = tmp_path / "many.docx"
    with ZipFile(source, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("one.xml", "a")
        archive.writestr("two.xml", "b")
    with pytest.raises(DocumentLimitError):
        extract_text(source, Limits(max_docx_entries=1))
