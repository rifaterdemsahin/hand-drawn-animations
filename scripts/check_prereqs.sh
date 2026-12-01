#!/usr/bin/env bash
# Checks everything a production needs. Prints ✅ / ❌ with the fix command.
cd "$(dirname "$0")/.." || exit 1
ok=0
chk() { if eval "$2" >/dev/null 2>&1; then echo "✅ $1"; else echo "❌ $1  →  $3"; ok=1; fi; }
opt() { if eval "$2" >/dev/null 2>&1; then echo "✅ $1"; else echo "➖ $1 (optional)  →  $3"; fi; }
echo "== Required (free) =="
chk "python3 >= 3.10"        'python3 -c "import sys; assert sys.version_info >= (3,10)"' "brew install python"
chk "ffmpeg"                 'command -v ffmpeg'                                         "brew install ffmpeg"
chk "project venv (.venv)"   '[ -x .venv/bin/python ]'                                    "python3 -m venv .venv"
chk "edge-tts / pillow / numpy" '.venv/bin/python -c "import edge_tts, PIL, numpy"'      ".venv/bin/pip install -r requirements.txt"
chk "Montserrat caption font" '[ -f comic-story-shorts-skill/assets/fonts/Montserrat-VariableFont_wght.ttf ]' "re-copy the skill folder"
chk "internet (edge-tts voice)" 'curl -sI --max-time 5 https://speech.platform.bing.com >/dev/null' "connect to the internet (or macOS 'say' fallback is used)"
echo "== Optional (paid upgrades / deploy) =="
opt "higgsfield CLI (Seedance animation, ~1 cr/s)" 'command -v higgsfield' "npm i -g @higgsfield/cli && higgsfield auth login"
opt "ELEVENLABS_API_KEY (premium voice)" '[ -n "$ELEVENLABS_API_KEY" ]' "export ELEVENLABS_API_KEY=..."
opt "flyctl logged in (deploy)" 'fly auth whoami' "brew install flyctl && fly auth login"
opt "git push access" 'git ls-remote origin -q' "set up GitHub SSH key"
exit $ok
