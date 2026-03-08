from __future__ import annotations

import io

import pytest

import md2html


def test_markdown_to_html_basic_heading_and_list() -> None:
    src = "# 제목\n- a\n- b\n"
    html = md2html.markdown_to_html(src)
    assert "<h1>제목</h1>" in html
    assert "<ul>" in html
    assert "<li>a</li>" in html
    assert "<li>b</li>" in html


def test_markdown_to_html_supports_tables() -> None:
    src = "| c1 | c2 |\n|---|---|\n| 1 | 2 |\n"
    html = md2html.markdown_to_html(src)
    assert "<table>" in html
    assert "<td>1</td>" in html
    assert "<td>2</td>" in html


def test_markdown_to_html_supports_nested_lists() -> None:
    src = "- parent\n  - child\n"
    html = md2html.markdown_to_html(src)
    assert "<ul>" in html
    assert "<li>parent" in html
    assert "<li>child</li>" in html


def test_sanitize_removes_script_tag_but_keeps_text() -> None:
    src = "hello <script>alert(1)</script>"
    html = md2html.markdown_to_html(src)
    sanitized = md2html.sanitize_html(html)
    assert "<script>" not in sanitized
    assert "<p>hello alert(1)</p>" == sanitized


def test_without_sanitize_keeps_inline_script_tag() -> None:
    src = "hello <script>alert(1)</script>"
    html = md2html.markdown_to_html(src)
    assert "<script>alert(1)</script>" in html


def test_wrap_full_document_contains_html5_shell() -> None:
    wrapped = md2html.wrap_full_document("<p>x</p>")
    assert wrapped.startswith("<!DOCTYPE html>")
    assert "<html lang=\"en\">" in wrapped
    assert "<body>" in wrapped
    assert "<p>x</p>" in wrapped


def test_main_reads_file_and_writes_output_file(tmp_path) -> None:
    src = tmp_path / "input.md"
    out = tmp_path / "output.html"
    src.write_text("# T\n", encoding="utf-8")

    rc = md2html.main([str(src), "-o", str(out)])

    assert rc == 0
    html = out.read_text(encoding="utf-8")
    assert "<h1>T</h1>" in html


def test_main_reads_stdin_when_no_path(monkeypatch, capsys) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("# From stdin\n"))
    rc = md2html.main([])
    out = capsys.readouterr().out
    assert rc == 0
    assert "<h1>From stdin</h1>" in out


def test_main_missing_file_returns_nonzero_and_stderr(capsys) -> None:
    rc = md2html.main(["does-not-exist.md"])
    err = capsys.readouterr().err
    assert rc == 1
    assert "Input file not found" in err


def test_main_no_input_and_tty_returns_nonzero(monkeypatch, capsys) -> None:
    class TtyInput:
        @staticmethod
        def isatty() -> bool:
            return True

        @staticmethod
        def read() -> str:
            return ""

    monkeypatch.setattr("sys.stdin", TtyInput())
    rc = md2html.main([])
    err = capsys.readouterr().err
    assert rc == 1
    assert "No input provided" in err


def test_main_full_document_and_sanitize(monkeypatch, capsys) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("hello <script>alert(1)</script>"))
    rc = md2html.main(["--sanitize", "--full-document"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "<!DOCTYPE html>" in out
    assert "<script>" not in out
    assert "<p>hello alert(1)</p>" in out


def test_invalid_cli_option_raises_system_exit() -> None:
    with pytest.raises(SystemExit):
        md2html.parse_args(["--not-an-option"])
