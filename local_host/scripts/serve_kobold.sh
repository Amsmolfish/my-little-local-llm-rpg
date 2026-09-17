#!/usr/bin/env bash
# Start KoboldCpp with the first GGUF found in ../models (Fedora / CUDA).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/bin/koboldcpp-linux-x64"
MODELS="$ROOT/models"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
CTX="${CTX:-16384}"
GPULAYERS="${GPULAYERS:-99}"

if [[ ! -x "$BIN" ]]; then
  echo "missing $BIN — run: ./scripts/fetch_koboldcpp.sh" >&2
  exit 1
fi
shopt -s nullglob
ggufs=("$MODELS"/*.gguf "$MODELS"/*.GGUF)
if [[ ${#ggufs[@]} -eq 0 ]]; then
  echo "no GGUF in $MODELS — see MODELS.md or ./scripts/fetch_model.sh" >&2
  exit 1
fi
MODEL="${MODEL:-${ggufs[0]}}"
echo "serving $(basename "$MODEL") on http://$HOST:$PORT/v1  ctx=$CTX"
exec "$BIN" "$MODEL" \
  --host "$HOST" --port "$PORT" \
  --contextsize "$CTX" \
  --gpulayers "$GPULAYERS" \
  --usecublas \
  --quiet
