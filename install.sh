#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PET_DIR="${CODEX_HOME:-$HOME/.codex}/pets/mihari-oyama"

mkdir -p "$PET_DIR"
cp "$ROOT/codex-pets/mihari-oyama/pet.json" "$PET_DIR/pet.json"
cp "$ROOT/codex-pets/mihari-oyama/spritesheet.webp" "$PET_DIR/spritesheet.webp"

echo "Installed Mihari Oyama Codex Pet to $PET_DIR"
echo "Open Codex Settings > Appearance > Pets, refresh local custom pets, then select Mihari Oyama."
