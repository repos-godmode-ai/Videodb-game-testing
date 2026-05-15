#!/usr/bin/env bash
# Run the minimal VideoDB API key checker (Streamlit).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT"
PORT="${PORT:-8501}"
exec python3 -m streamlit run "$ROOT/videodb_streamlit/app.py" \
  --server.address 0.0.0.0 \
  --server.port "$PORT" \
  "$@"
