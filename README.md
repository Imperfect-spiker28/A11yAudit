# A11yAudit

Zero-dependency static HTML accessibility (WCAG 2.1) linter for CI/CD pipelines.

## Rules

- `AA001` (`HIGH`) — `<html>` missing `lang` attribute.
- `AA002` (`HIGH`) — `<img>` missing `alt` attribute.
- `AA003` (`HIGH`) — `<input>` (non-hidden/submit) missing associated `<label for=...>`, `aria-label`, or `aria-labelledby`.
- `AA004` (`MEDIUM`) — Skipped heading level (e.g. `<h1>` followed directly by `<h3>`).
- `AA005` (`MEDIUM`) — Positive `tabindex` (`> 0`) disrupting keyboard focus order.
- `AA006` (`HIGH`) — Empty `<button>` or `<a href>` without text or `aria-label`.

## Installation

```bash
pip install -e .
```

## Usage

```bash
a11yaudit check dist/ --fail-on high --json
```
