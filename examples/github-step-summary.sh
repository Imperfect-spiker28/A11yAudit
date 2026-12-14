#!/usr/bin/env bash
echo '### A11yAudit Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
