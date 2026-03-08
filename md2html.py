#!/usr/bin/env python3
"""Convert Markdown input to HTML via CLI."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

import bleach
import markdown


class Md2HtmlError(Exception):
    """Domain-specific error for user-facing CLI failures."""


DEFAULT_EXTENSIONS = [
    "fenced_code",
    "tables",
    "sane_lists",
]

SANITIZE_ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS).union(
    {
        "p",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "pre",
        "code",
        "table",
        "thead",
        "tbody",
        "tr",
        "th",
        "td",
        "hr",
        "br",
    }
)

SANITIZE_ALLOWED_ATTRIBUTES = {
    **bleach.sanitizer.ALLOWED_ATTRIBUTES,
    "a": ["href", "title", "rel", "target"],
    "code": ["class"],
    "th": ["colspan", "rowspan"],
    "td": ["colspan", "rowspan"],
}

SANITIZE_ALLOWED_PROTOCOLS = ["http", "https", "mailto"]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="md2html",
        description="Convert Markdown from a file or stdin into HTML.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Input Markdown file path. If omitted, reads from stdin.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output HTML file path. If omitted, writes to stdout.",
    )
    parser.add_argument(
        "--sanitize",
        action="store_true",
        help="Sanitize generated HTML with a safe allowlist policy.",
    )
    parser.add_argument(
        "--full-document",
        action="store_true",
        help="Wrap the output as a full HTML5 document.",
    )
    return parser.parse_args(argv)


def read_markdown(input_path: str | None) -> str:
    if input_path:
        path = Path(input_path)
        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError as exc:
            raise Md2HtmlError(f"Input file not found: {path}") from exc
        except UnicodeDecodeError as exc:
            raise Md2HtmlError(f"Failed to decode UTF-8 input file: {path}") from exc
        except OSError as exc:
            raise Md2HtmlError(f"Failed to read input file: {path} ({exc})") from exc

    if sys.stdin.isatty():
        raise Md2HtmlError("No input provided. Pass an input file or pipe Markdown via stdin.")
    return sys.stdin.read()


def markdown_to_html(markdown_text: str) -> str:
    try:
        return markdown.markdown(markdown_text, extensions=DEFAULT_EXTENSIONS)
    except Exception as exc:  # pragma: no cover - defensive for parser internals
        raise Md2HtmlError(f"Failed to parse Markdown input: {exc}") from exc


def sanitize_html(html: str) -> str:
    return bleach.clean(
        html,
        tags=SANITIZE_ALLOWED_TAGS,
        attributes=SANITIZE_ALLOWED_ATTRIBUTES,
        protocols=SANITIZE_ALLOWED_PROTOCOLS,
        strip=True,
    )


def wrap_full_document(fragment_html: str) -> str:
    return "\n".join(
        [
            "<!DOCTYPE html>",
            "<html lang=\"en\">",
            "<head>",
            "  <meta charset=\"utf-8\">",
            "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
            "  <title>md2html output</title>",
            "</head>",
            "<body>",
            fragment_html,
            "</body>",
            "</html>",
        ]
    )


def write_html(html: str, output_path: str | None) -> None:
    if output_path:
        path = Path(output_path)
        try:
            path.write_text(html, encoding="utf-8")
        except OSError as exc:
            raise Md2HtmlError(f"Failed to write output file: {path} ({exc})") from exc
        return

    if html.endswith("\n"):
        sys.stdout.write(html)
    else:
        sys.stdout.write(f"{html}\n")


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        markdown_text = read_markdown(args.input)
        html = markdown_to_html(markdown_text)
        if args.sanitize:
            html = sanitize_html(html)
        if args.full_document:
            html = wrap_full_document(html)
        write_html(html, args.output)
        return 0
    except Md2HtmlError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
