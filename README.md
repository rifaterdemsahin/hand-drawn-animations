# hand-drawn-animations

Hand-drawn indie-comic 9:16 Shorts built with the [`comic-story-shorts-skill`](comic-story-shorts-skill/SKILL.md).

🌐 Live site: https://hand-drawn-ice-king.fly.dev — the render · prerequisites · use-as-template

## Quick start
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./scripts/check_prereqs.sh                 # ✅/❌ for every prerequisite
./scripts/new_production.sh my-story       # scaffold from productions/_template
#   edit comic-story-shorts-skill/productions/my-story/story_shots.json, swap refs/ + keyframes/
./scripts/make_video.sh my-story           # $0 render   (add --paid for Seedance via Higgsfield)
```

## What you provide
| Input | You | Pipeline |
|---|---|---|
| Story | 4–14 beat lines in `story_shots.json` | builds the VO script |
| Images | 1 master character sheet (+ optional 1080×1920 keyframes) | crops panels, animates |
| Audio | nothing (optional `ELEVENLABS_API_KEY`) | edge-tts VO, music bed, SFX, −14 LUFS master |
| Infra | python3, ffmpeg, venv (optional higgsfield, flyctl) | `check_prereqs.sh` verifies |

## Layout
- `comic-story-shorts-skill/` — the skill (src, prompts, example assets)
  - `src/zero_cost_animatic.py` — generic $0 Layer 3+4 stand-in driven by the manifest
  - `productions/_template/` — copy-me production
  - `productions/ice-king-hook/` — first delivered Short
- `scripts/` — check_prereqs, new_production, make_video
- `deploy/` — nginx site on Fly.io (`cd deploy && fly deploy --ha=false`)
