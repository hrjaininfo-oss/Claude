#!/bin/bash
# Render every shot, N workers in parallel (resumable: finished frames are skipped).
# usage: PYTHON=python3 WORKERS=2 THREADS=2 QUALITY=film ./render_all.sh
cd "$(dirname "$0")"
PY=${PYTHON:-python3}; seq -f 's%02g' 1 29 | xargs -P "${WORKERS:-2}" -I{} "$PY" render.py {} --quality "${QUALITY:-film}" --threads "${THREADS:-2}"
