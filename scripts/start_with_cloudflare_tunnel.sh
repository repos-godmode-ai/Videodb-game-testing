#!/usr/bin/env bash
# Start Streamlit on 0.0.0.0:8501 and expose it with a Cloudflare Quick Tunnel (trycloudflare.com).
# Use this so you can open the app from your phone on the same URL printed by cloudflared.

set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT"

BIN="$ROOT/bin/cloudflared"
if [[ ! -x "$BIN" ]]; then
  echo "Downloading cloudflared to $BIN …"
  mkdir -p "$ROOT/bin"
  OS="$(uname -s)"
  ARCH="$(uname -m)"
  ASSET="cloudflared-linux-amd64"
  if [[ "$OS" == "Darwin" && "$ARCH" == "arm64" ]]; then
    ASSET="cloudflared-darwin-arm64"
  elif [[ "$OS" == "Darwin" && "$ARCH" == "x86_64" ]]; then
    ASSET="cloudflared-darwin-amd64"
  elif [[ "$OS" == "Linux" && "$ARCH" == "aarch64" ]]; then
    ASSET="cloudflared-linux-arm64"
  elif [[ "$OS" == "Linux" && "$ARCH" == "x86_64" ]]; then
    ASSET="cloudflared-linux-amd64"
  else
    echo "Unsupported OS/arch: $OS $ARCH. Install cloudflared manually and add it to PATH."
    exit 1
  fi
  curl -fsSL -o "$BIN" "https://github.com/cloudflare/cloudflared/releases/latest/download/${ASSET}"
  chmod +x "$BIN"
fi

PORT="${PORT:-8501}"
# Which app to expose, relative to repo root (default: API key demo).
STREAMLIT_ENTRY="${STREAMLIT_ENTRY:-videodb_streamlit/app.py}"
echo "Starting Streamlit: $STREAMLIT_ENTRY on 0.0.0.0:$PORT …"
python3 -m streamlit run "$ROOT/$STREAMLIT_ENTRY" \
  --server.headless true \
  --server.address 0.0.0.0 \
  --server.port "$PORT" \
  --server.fileWatcherType none &
ST_PID=$!

cleanup() {
  echo ""
  echo "Stopping Streamlit (pid $ST_PID)…"
  kill "$ST_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

sleep "${STREAMLIT_WAIT:-4}"

echo ""
echo "Starting Cloudflare Quick Tunnel → http://127.0.0.1:$PORT"
echo "When you see a https://….trycloudflare.com URL, open it on your phone."
echo ""

exec "$BIN" tunnel --url "http://127.0.0.1:$PORT"
