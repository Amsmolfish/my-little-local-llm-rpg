#!/usr/bin/env bash
# Resume-safe GGUF download into ../models (not committed).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODELS="$ROOT/models"
mkdir -p "$MODELS"

declare -A URLS=(
  [magidonia]="https://huggingface.co/bartowski/TheDrummer_Magidonia-24B-v4.3-GGUF/resolve/main/TheDrummer_Magidonia-24B-v4.3-Q5_K_M.gguf"
  [dolphin]="https://huggingface.co/bartowski/cognitivecomputations_Dolphin3.0-R1-Mistral-24B-GGUF/resolve/main/cognitivecomputations_Dolphin3.0-R1-Mistral-24B-Q4_K_M.gguf"
  [rocinante]="https://huggingface.co/bartowski/TheDrummer_Rocinante-X-12B-v1-GGUF/resolve/main/TheDrummer_Rocinante-X-12B-v1-Q5_K_M.gguf"
  [unslop]="https://huggingface.co/mradermacher/UnslopNemo-12B-v3-GGUF/resolve/main/UnslopNemo-12B-v3.Q5_K_M.gguf"
)

key="${1:-}"
if [[ -z "$key" || -z "${URLS[$key]+x}" ]]; then
  echo "usage: $0 {magidonia|dolphin|rocinante|unslop}"
  echo "Cydonia: open MODELS.md and curl a Q5_K_M from the HF page."
  exit 1
fi
url="${URLS[$key]}"
name="$(basename "${url%%\?*}")"
dest="$MODELS/$name"
part="$dest.partial"
echo "fetch $key -> $dest"
curl -L --fail --retry 5 --retry-all-errors -C - -A "chronostasis-local-ea" -o "$part" "$url"
mv -f "$part" "$dest"
echo "ok $(du -h "$dest" | awk '{print $1}')  $dest"
