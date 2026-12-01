#!/usr/bin/env bash
# Usage: ./scripts/new_production.sh <name>   — scaffold productions/<name> from the template.
set -euo pipefail
cd "$(dirname "$0")/../comic-story-shorts-skill"
name="${1:?usage: new_production.sh <name>}"
dst="productions/$name"
[ -e "$dst" ] && { echo "$dst already exists"; exit 1; }
cp -R productions/_template "$dst"
# Sample art so it renders immediately — replace with your own.
cp example/refs/char_style_sheet.png "$dst/refs/char_style_sheet.png"
cp example/keyframes/s01_start.png example/keyframes/s01_end.png "$dst/keyframes/"
echo "Created comic-story-shorts-skill/$dst"
echo "Next: edit $dst/story_shots.json, swap refs/ and keyframes/, then ./scripts/make_video.sh $name"
