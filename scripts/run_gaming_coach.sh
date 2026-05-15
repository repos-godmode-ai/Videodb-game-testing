#!/usr/bin/env bash
# Run the tic-tac-toe VideoDB coach (Streamlit). Repo root must be on PYTHONPATH.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT"
PORT="${PORT:-8505}"
exec python3 -m streamlit run "$ROOT/gaming_coach/app.py" \
  --server.address 0.0.0.0 \
  --server.port "$PORT" \
  "$@"
