#!/usr/bin/env bash
set -euo pipefail
echo 'Running A11yAudit checks'
pytest -q
