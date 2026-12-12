#!/usr/bin/env bash
# Packs the world into a zip and uploads it to a GitHub Release.
# Usage: scripts/release_world.sh <tag>      e.g. scripts/release_world.sh world-v2
set -euo pipefail
TAG="${1:?usage: release_world.sh <tag>}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ZIP="/tmp/tiktok-minigames-${TAG}.zip"
cd "$ROOT/worlds"
rm -f "$ZIP"
zip -qr "$ZIP" tiktok-minigames -x "*/README.md"
cd "$ROOT"
gh release create "$TAG" "$ZIP" --title "TikTok Minigames — ${TAG}" \
  --notes "Файл мира TikTok Minigames (Minecraft Java 1.20.4). Распакуйте папку tiktok-minigames в .minecraft/saves/."
