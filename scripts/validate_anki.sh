#!/usr/bin/env bash
# Native Anki validation in a disposable Debian container (anki==26.9.3 needs glibc >= 2.35).
# Never touches a personal Anki profile: collections are created under build/validation/.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p build/validation .cache/pip
# A content-correction package: same identities, one changed field, built after the full package.
sleep 1
.venv/bin/python - <<'EOF'
import sys
sys.path.insert(0, '.')
import json
from pathlib import Path
import deck
notes = json.loads(Path('build/notes.json').read_text(encoding='utf-8'))
notes[0]['meaning'] += ' (corrected)'
print(deck.package(notes, Path('build/validation/correction.apkg')))
EOF
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -e PIP_CACHE_DIR=/work/.cache/pip \
  -v "$ROOT":/work -w /work python:3.12-slim-bookworm \
  sh -c 'pip install --quiet --disable-pip-version-check --target /tmp/pkgs anki==26.9.3 && PYTHONPATH=/tmp/pkgs python scripts/validate_anki.py'
