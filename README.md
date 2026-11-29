# AI Document Summarizer

A secure, local-first Python tool for extracting text from PDF, DOCX, and TXT files and producing concise, source-grounded summaries.

> **Project status:** Early development. The first milestone is a tested document-ingestion and extractive-summarization core. An optional hosted LLM provider and web interface can be added only after the core is reliable.

## Goals

- Process common document formats without uploading files to a third-party service.
- Enforce file-size, text-length, and page-count limits.
- Produce deterministic extractive summaries that do not invent facts.
- Offer a simple command-line interface.
- Keep the summarization engine provider-independent so an optional LLM backend can be added later.
- Include tests, linting, and security-focused defaults.

## Supported formats

| Format | Support |
| --- | --- |
| PDF | Text-based PDFs via `pypdf` |
| DOCX | Word documents via `python-docx` |
| TXT | UTF-8 and UTF-8-with-BOM text |

Scanned PDFs need OCR and are not supported in the first milestone. Legacy `.doc`, macro-enabled Office files, archives, and arbitrary uploads are intentionally unsupported.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
```

Summarize a document:

```bash
docsum summarize ./example.pdf --sentences 5
```

Write the summary to a file:

```bash
docsum summarize ./report.docx --sentences 7 --output summary.txt
```

## Security and privacy

- Files are read locally and are not transmitted by this project.
- The CLI accepts only PDF, DOCX, and TXT extensions and checks file size before parsing.
- PDF page count and extracted text length are bounded.
- DOCX files are parsed in memory; archive paths are never extracted to disk.
- The tool does not execute document macros, scripts, or embedded content.
- Error messages avoid dumping document contents.
- Do not process documents you are not authorized to access.

These controls reduce risk; they do not make hostile documents harmless. Keep dependencies updated and run untrusted files in an isolated environment.

## Development

```bash
pytest
ruff check .
ruff format --check .
```

## Roadmap

- [x] Define a local-first architecture and supported formats.
- [ ] Implement bounded PDF, DOCX, and TXT extraction.
- [ ] Implement deterministic extractive summarization.
- [ ] Add CLI and automated tests.
- [ ] Add an optional LLM provider with explicit user configuration.
- [ ] Add a web interface and document Q&A after the core passes security review.

## License

MIT. See [LICENSE](LICENSE).
