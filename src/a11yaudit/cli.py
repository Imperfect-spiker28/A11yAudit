"""Command-line interface for A11yAudit."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .auditor import scan_html_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="a11yaudit",
        description="Static HTML WCAG 2.1 accessibility linter for CI/CD.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_chk = sub.add_parser("check", help="Check HTML files or directories")
    p_chk.add_argument("path", default=".", nargs="?", help="HTML file or directory (default: .)")
    p_chk.add_argument("--fail-on", choices=["high", "medium", "low"], default=None, help="Exit 1 on severity")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON report")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        try:
            report = scan_html_paths(args.path)
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        if args.json:
            print(
                json.dumps(
                    {
                        "files_scanned": report.files_scanned,
                        "counts": report.count_by_severity(),
                        "findings": [
                            {
                                "rule_id": f.rule_id,
                                "severity": f.severity,
                                "file": f.file,
                                "line": f.line,
                                "message": f.message,
                            }
                            for f in report.findings
                        ],
                    },
                    indent=2,
                )
            )
        else:
            counts = report.count_by_severity()
            print(
                f"Scanned {report.files_scanned} HTML file(s): "
                f"{counts['HIGH']} HIGH, {counts['MEDIUM']} MEDIUM, {counts['LOW']} LOW"
            )
            for f in report.findings:
                print(f"[{f.severity}] {f.rule_id} {f.file}:{f.line} - {f.message}")

        if args.fail_on and report.should_fail(args.fail_on):
            return 1
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
