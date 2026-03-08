# md2html transformer

`md2html` is a Python CLI script that converts Markdown to HTML from either a file path or stdin.

## Requirements

- Python 3.11+
- `markdown`
- `bleach`
- `pytest` (for tests)

Install dependencies:

```bash
pip install markdown bleach pytest
```

## Usage

```bash
python md2html.py input.md
python md2html.py input.md -o output.html
cat input.md | python md2html.py --sanitize
python md2html.py input.md --full-document
```

## CLI options

- `input` (optional positional): Markdown file path. If omitted, reads stdin.
- `-o, --output`: Write HTML to a file instead of stdout.
- `--sanitize`: Sanitize generated HTML via an allowlist (XSS mitigation).
- `--full-document`: Wrap output as a complete HTML5 document.

## Behavior

- Supports headings, lists, code blocks, tables, and nested lists.
- Uses UTF-8 for input and output files.
- Returns non-zero exit code on failures.
- Prints friendly errors to stderr for:
  - missing files
  - UTF-8 decode issues
  - read/write failures
  - missing input (no file and no piped stdin)

## Test

```bash
pytest -q
```
