"""Tests for A11yAudit."""

from __future__ import annotations

import json
from pathlib import Path

from a11yaudit.cli import main


def test_accessible_html_passes(tmp_path: Path, capsys) -> None:
    page = tmp_path / "index.html"
    page.write_text(
        '<!doctype html><html lang="en"><body><h1>Title</h1><h2>Sub</h2>'
        '<label for="email">Email</label><input id="email" type="email">'
        '<img src="a.png" alt="Logo"><button>Save</button></body></html>',
        encoding="utf-8",
    )
    assert main(["check", str(page), "--fail-on", "low", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["findings"] == []


def test_detects_wcag_violations(tmp_path: Path, capsys) -> None:
    page = tmp_path / "bad.html"
    page.write_text(
        '<html><body><h1>H1</h1><h3>H3</h3><input type="text"><img src="x.png">'
        '<button tabindex="2"></button></body></html>',
        encoding="utf-8",
    )
    rc = main(["check", str(page), "--fail-on", "high", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    ids = {f["rule_id"] for f in payload["findings"]}
    assert {"AA001", "AA002", "AA003", "AA004", "AA005", "AA006"}.issubset(ids)
