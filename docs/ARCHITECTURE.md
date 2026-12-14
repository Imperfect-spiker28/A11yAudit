# A11yAudit Architecture

## Source Modules

- `src/a11yaudit/__init__.py`
- `src/a11yaudit/auditor.py`
- `src/a11yaudit/cli.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
