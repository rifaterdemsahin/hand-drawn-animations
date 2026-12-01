#!/usr/bin/env bash
# Usage: ./scripts/make_video.sh <name> [--paid]
# Runs the 5-layer skill pipeline for productions/<name>:
#   script from manifest → $0 animatic (or Seedance with --paid) → 4 fps QA → voice → 24 fps assembly
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
cd "$ROOT/comic-story-shorts-skill"
name="${1:?usage: make_video.sh <name> [--paid]}"
P="productions/$name"
M="$P/story_shots.json"
[ -f "$M" ] || { echo "Missing $M (run ./scripts/new_production.sh $name)"; exit 1; }

echo "== Layer 1: build script.txt from manifest =="
"$PY" -c "import json,sys; d=json.load(open('$M')); open('$P/script.txt','w').write(' '.join(s['text'].strip() for s in d['shots'])+'\n')"
cat "$P/script.txt"

rm -f clips/*.mp4 clips/*_job.json
echo "== Layers 3+4: keyframes + animation =="
if [ "${2:-}" = "--paid" ]; then
  "$PY" src/animate_clips.py --manifest "$M"
else
  "$PY" src/zero_cost_animatic.py --manifest "$M"
fi

echo "== Layer 4 QA: 4 fps strips + stillness audit (clips/sheets/) =="
"$PY" src/check_strips.py

echo "== Layer 5: voiceover =="
if [ -n "${ELEVENLABS_API_KEY:-}" ]; then "$PY" src/tts_elevenlabs.py --script "$P/script.txt"; else "$PY" src/tts_free.py --script "$P/script.txt"; fi

echo "== Layer 5: assemble =="
"$PY" src/assemble.py --manifest "$M" --out "$P/out/$name.mp4"
ffmpeg -loglevel error -y -i "$P/out/$name.mp4" -vf "fps=1,scale=216:384,tile=8x2" -frames:v 1 "$P/out/contact_sheet.jpg"
echo "✅ $P/out/$name.mp4  (contact sheet: $P/out/contact_sheet.jpg)"
