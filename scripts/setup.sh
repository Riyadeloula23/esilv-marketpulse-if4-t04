#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

if ! command -v python3.12 >/dev/null 2>&1; then
    echo "Python 3.12 est nécessaire." >&2
    exit 1
fi

if [[ ! -x .venv/bin/python ]]; then
    python3.12 -m venv .venv
fi

.venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else "Python 3.12 requis.")'
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check

echo "Installation terminée."
