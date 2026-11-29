"""Command-line interface."""

import argparse
import sys
from pathlib import Path

from docsum.errors import DocsumError
from docsum.extraction import extract_text
from docsum.summarization import summarize_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="docsum",
        description="Summarize PDF, DOCX, and TXT documents locally.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    summarize = subparsers.add_parser("summarize", help="Summarize a document")
    summarize.add_argument("file", type=Path, help="Path to a PDF, DOCX, or TXT file")
    summarize.add_argument(
        "--sentences", type=int, default=5, help="Number of sentences (default: 5)"
    )
    summarize.add_argument(
        "--output", type=Path, help="Optional output text file; stdout is used by default"
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.sentences < 1:
        print("Error: --sentences must be at least 1.", file=sys.stderr)
        return 2

    try:
        if args.output and args.output.resolve() == args.file.resolve():
            print("Error: output path must not overwrite the source document.", file=sys.stderr)
            return 2

        document_text = extract_text(args.file)
        summary = summarize_text(document_text, args.sentences)
        if args.output:
            args.output.write_text(summary + "\n", encoding="utf-8")
        else:
            print(summary)
    except (DocsumError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
