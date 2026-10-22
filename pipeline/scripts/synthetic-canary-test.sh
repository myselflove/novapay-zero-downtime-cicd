#!/usr/bin/env bash
# Runs synthetic canary statistical analysis using Python statistical engine.
set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="${SCRIPT_DIR}/synthetic-canary-test.py"

if [ ! -f "${PYTHON_SCRIPT}" ]; then
  echo "Error: Python statistical engine not found at ${PYTHON_SCRIPT}" >&2
  exit 1
fi

exec python3 "${PYTHON_SCRIPT}" "$@"
