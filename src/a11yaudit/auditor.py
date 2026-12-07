"""Static HTML accessibility (WCAG 2.1) parser and rule engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional, Set

_SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}


@dataclass
class A11yFinding:
    rule_id: str
    severity: str
    file: str
    line: int
    message: str


@dataclass
class A11yReport:
    files_scanned: int
    findings: List[A11yFinding] = field(default_factory=list)

    def count_by_severity(self) -> Dict[str, int]:
        counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in self.findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        return counts

    def should_fail(self, fail_on: str) -> bool:
        threshold = _SEVERITY_RANK[fail_on.upper()]
        return any(_SEVERITY_RANK.get(f.severity, 0) >= threshold for f in self.findings)


class _A11yParser(HTMLParser):
    def __init__(self, file_label: str) -> None:
        super().__init__()
        self.file_label = file_label
        self.findings: List[A11yFinding] = []
        self.label_fors: Set[str] = set()
        self.inputs: List[tuple[int, Dict[str, str]]] = []
        self._last_heading = 0
        self._active_interactive: Optional[tuple[str, int, Dict[str, str], List[str]]] = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        line = self.getpos()[0]
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "html" and not attr_map.get("lang", "").strip():
            self.findings.append(A11yFinding("AA001", "HIGH", self.file_label, line, "<html> is missing a lang attribute."))

        if t == "img" and "alt" not in attr_map:
            self.findings.append(A11yFinding("AA002", "HIGH", self.file_label, line, "<img> is missing an alt attribute."))

        if t == "label" and attr_map.get("for"):
            self.label_fors.add(attr_map["for"].strip())

        if t == "input":
            itype = attr_map.get("type", "text").lower()
            if itype not in ("hidden", "submit", "button", "reset"):
                self.inputs.append((line, attr_map))

        if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(t[1])
            if self._last_heading > 0 and level > self._last_heading + 1:
                self.findings.append(
                    A11yFinding(
                        "AA004",
                        "MEDIUM",
                        self.file_label,
                        line,
                        f"Skipped heading level from <h{self._last_heading}> to <h{level}>.",
                    )
                )
            self._last_heading = level

        if "tabindex" in attr_map:
            try:
                if int(attr_map["tabindex"]) > 0:
                    self.findings.append(
                        A11yFinding("AA005", "MEDIUM", self.file_label, line, "Positive tabindex (> 0) disrupts focus order.")
                    )
            except ValueError:
                pass

        if t == "button" or (t == "a" and "href" in attr_map):
            self._active_interactive = (t, line, attr_map, [])

    def handle_data(self, data: str) -> None:
        if self._active_interactive is not None:
            self._active_interactive[3].append(data)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if self._active_interactive is not None and self._active_interactive[0] == t:
            kind, line, attr_map, chunks = self._active_interactive
            text = "".join(chunks).strip()
            has_aria = bool(attr_map.get("aria-label", "").strip() or attr_map.get("aria-labelledby", "").strip())
            if not text and not has_aria:
                self.findings.append(
                    A11yFinding(
                        "AA006",
                        "HIGH",
                        self.file_label,
                        line,
                        f"<{kind}> has no accessible text or aria-label.",
                    )
                )
            self._active_interactive = None

    def finalize(self) -> None:
        for line, attr_map in self.inputs:
            has_aria = bool(attr_map.get("aria-label", "").strip() or attr_map.get("aria-labelledby", "").strip())
            has_label = bool(attr_map.get("id", "").strip() in self.label_fors)
            if not has_aria and not has_label:
                self.findings.append(
                    A11yFinding("AA003", "HIGH", self.file_label, line, "<input> is missing a label or aria-label.")
                )


def scan_html_paths(target: str | Path) -> A11yReport:
    root = Path(target).resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")
    candidates = [root] if root.is_file() else sorted(root.rglob("*"))
    scanned = 0
    findings: List[A11yFinding] = []
    for p in candidates:
        if not p.is_file() or p.suffix.lower() not in (".html", ".htm"):
            continue
        if "node_modules" in p.parts or ".git" in p.parts:
            continue
        scanned += 1
        parser = _A11yParser(str(p))
        parser.feed(p.read_text(encoding="utf-8", errors="replace"))
        parser.finalize()
        findings.extend(parser.findings)
    return A11yReport(files_scanned=scanned, findings=findings)
