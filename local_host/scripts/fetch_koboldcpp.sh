#!/usr/bin/env bash
# Grab the latest KoboldCpp Linux binary into ../bin (not committed).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/bin"
mkdir -p "$BIN"
# Stable-ish asset name on LostRuins releases; override with KOBOLD_URL if it moves.
URL="${KOBOLD_URL:-https://github.com/LostRuins/koboldcpp/releases/latest/download/koboldcpp-linux-x64}"
dest="$BIN/koboldcpp-linux-x64"
echo "fetch KoboldCpp -> $dest"
curl -L --fail --retry 5 -C - -o "$dest.partial" "$URL"
mv -f "$dest.partial" "$dest"
chmod +x "$dest"
echo "ok $dest"
echo "releases: https://github.com/LostRuins/koboldcpp/releases"
