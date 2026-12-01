---
name: comic-story-shorts-skill
description: Build 24 fps 9:16 vertical hand-drawn indie-comic story Shorts with locked 2D monoline ink, $0 start/end keyframes anchored on one Master Character Sheet, 1 credit/sec Seedance 2.0 Mini animation, 4 fps QA strips, word-synced yellow-gold captions, and linear -14 LUFS mastered audio. Works in both Claude Code (paid) and $0 OpenCode (DeepSeek V4.1 free).
---

# Comic Story Shorts Skill (5-Layer Hybrid 2D Animation Pipeline)

Build 50-to-60-second vertical `1080x1920` (`9:16`, `24.00 fps`) indie-comic story Shorts using an **80/20 hybrid cost stack**:
- **80% of the visual craft is `$0`:** one locked Master Character & Style Sheet + all `9:16` Start & End keyframes + code-rendered captions + procedural ambient/Foley audio + FFmpeg BT.709 linear loudness mastering.
- **20% (`1.0 credit/sec`):** real 24 fps 2D character acting, liquid/dust physics, and smooth camera moves via `seedance_2_0_mini` (`~4–5 cr` per beat, `~$3.50–$4.60` total for a full 55-second Short).

Works with **Claude Code** (paid) OR **100% `$0` OpenCode** (`opencode -m opencode/deepseek-v4.1-flash-free`, zero API key required). See `SETUP.md` for the exact 6-step install and run flow.

---

## Locked Visual DNA (Never Break Style Unity)

- **Medium:** 100% flat 2D hand-drawn indie-comic cel illustration. **ZERO 3D shading, ZERO painterly oil blur, ZERO photoreal textures, ZERO anime sparkle gradients.**
- **Linework:** Crisp uniform black monoline ink (`~4px` at `1080x1920`), slightly organic hand-inked line weight; fine short ink dashes for chin stubble, wood planks, eyebrows, and knuckle creases; subtle matte print-dust texture in dark fills.
- **Locked Electric Palette (carry across every beat):**
  - Sunlit coral-pink walls, skies, and dusty roads: `#F48C8A` / `#F7A19E`
  - Cool cobalt-indigo interior shadows and night skies: `#2E56A6` / `#3C5EAB`
  - Hero coat signature emerald-teal: `#1F7A6B` + matte black hat/vest `#111316` + crisp white collar
  - Warm peach skin + soft coral cheek/nose blush: `#FBA59A` / `#F27B76`
  - Hero prop luminous glacier-cyan: `#7AD2F8` / `#BCE8FC`
  - Luminous gold accents (coins, sawdust, sparks): `#F6D03B` / `#EAB308`
  - Warm terracotta/sienna timber & wooden counters: `#C9785C` / `#9E523D`

---

## The 5-Layer Workflow

### Layer 1 — Verified Fact Story & Beat Script (`example/script.txt` + `example/story_shots.json`)
1. Verify every date, number, location, and historical claim against at least two primary/encyclopedic sources before drafting a single line.
2. Write a tight 160–200 word story (~50–58 seconds spoken) split into **10–14 visual beats** (`3–5.5s` each):
   - **Hook (Beat 1):** Visual doorway pullback or high-contrast reveal on sentence one (`<= 4.8s`).
   - **Conflict & Twist (Beats 2–7):** Escalating comedic/dramatic character acting, macro tactile physics (pouring/splashing), and expressive crowd reactions.
   - **Climax & Scale (Beats 8–10):** Dynamic sprint/queue reveal, foreground prop close-up (`"$0 COST"`), sweeping payoff scale shot, and a tight closing hero portrait delivering the one-sentence thesis.

### Layer 2 — `$0` Master Character & Style Sheet (`prompts/master-sheet.md` -> `refs/char_style_sheet.png`)
- Generate **ONE** master turnaround sheet (`16:9` or `4:3`) showing the hero front-smirk, 3/4 holding hero prop, wide-eyed shock, full-body outfit, plus 2 supporting cast archetypes (mocking merchant, wide-eyed bartender) on a flat warm parchment backdrop.
- Save to `refs/char_style_sheet.png` (a sample is included in `example/refs/char_style_sheet.png`).

### Layer 3 — `$0` Vertical `9:16` Start & End Keyframes (`prompts/keyframes.md` -> `keyframes/*.png`)
- Generate EVERY `9:16` keyframe while attaching **`refs/char_style_sheet.png`** as a visual reference so face geometry, monoline ink width, and colors stay locked across all scenes.
- **FLF vs I2V Rule (Critical):**
  - Use **Start + End keyframes (FLF)** ONLY when the start and end share the **same continuous room/location and clean single-subject motion** (e.g., doorway pullback, pocket reveal, pouring stream, reaction build).
  - Use **Start-only (I2V)** for continuous tracking walks, running crowds, sweeping ocean/city glides, and tight closing hero push-ins.
  - **NEVER force a single FLF clip to whip-pan past a named character** — AI video models routinely leave the character standing on one edge and spawn a cloned copy on the other edge while inventing broken physics. Split action and reaction into a crisp **2-shot hard cut** (`s06a` → `s06b`) instead!
  - **Lock printed prop lettering explicitly:** Whenever a shot features bold text on a prop (e.g., `"$0 COST"`), explicitly tell the animation prompt to keep every letter intact and NEVER morph text into moving particles or coins.

### Layer 4 — `1.0 cr/s` Animation + Mandatory `4 fps` Strip & Stillness Audit
1. Configure `example/story_shots.json` (or your own `story_shots.json`), then animate all beats:
   ```bash
   python3 src/animate_clips.py
   ```
   - Calls `higgsfield generate create seedance_2_0_mini --aspect-ratio 9:16 --resolution 720p --generate-audio false --image refs/char_style_sheet.png` (`1.0 cr/s`, `4–5 cr` per clip).
2. **ALWAYS audit every clip at `4 fps` + motion/stillness metrics BEFORE assembly:**
   ```bash
   python3 src/check_strips.py
   ```
   - Exports `4 fps` dark-gutter contact strips into `clips/sheets/` and measures `dup_pct` and `tail_still_frames` on every raw clip.
   - Visually check every strip for: warped prop text, extra limbs/cloned cast, frozen ease-out tails (`last_active` frame), or cropped signage — trim `src_end_frame` in `story_shots.json` BEFORE assembling so motion stays 100% alive to the cut!

### Layer 5 — Voiceover + Native 24 fps Assembly + Hard-Clamped Captions + Linear `-14 LUFS` Audio
1. Generate `$0` voiceover + word timings (or optional ElevenLabs):
   ```bash
   python3 src/tts_free.py
   # Optional paid upgrade (set ELEVENLABS_API_KEY env var first):
   # python3 src/tts_elevenlabs.py
   ```
2. Assemble the `1080x1920`, `24.00 fps` BT.709 H.264 master MP4:
   ```bash
   python3 src/assemble.py
   ```
   - **Zero nearest-neighbor stretch stutter:** Uses native `1.00x` `24 fps` frame slices whenever `n_out <= n_active_src`. For gentle beats slightly longer than 5s (`1.05x–1.20x`), uses bidirectional optical-flow MCI (`minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`) — NEVER apply MCI on fast foreground hand drops when native frames cover the slot!
   - **Hard-clamped kinetic yellow-gold captions:** Renders `Montserrat-VariableFont_wght.ttf` Weight 850 (`#F4C824` gold fill + `7px` `#0B0D10` black outline + tight drop shadow) centered at `y = 1510px` (or per-shot `caption_y: 1650` to clear foreground prop lettering!). Programmatically clamps EVERY caption strictly inside its owning shot (`owner(f_start) == owner(f_end - 1)`) so ZERO captions flash across a cut!
   - **Self-contained `$0` linear-mastered audio:** Pre-limits voice (`-14.2 LUFS`, `alimiter=-2.8 dB`), synthesizes a warm procedural ambient bed at `-37.5 LUFS` with a dramatic `0.56s` `-30 dB` dip right before the closing thesis line, adds subtle procedural Foley/UI accents over an ultra-quiet uncorrelated pink floor, and asserts two-pass **LINEAR** `loudnorm=I=-14.0:TP=-1.5:LRA=11:linear=true` before muxing BT.709 H.264 + 48 kHz stereo AAC.
   - **Built-in decoded QA assertion:** Decodes the finished MP4 (masking out the caption band) and asserts `dup_pct <= 3.0%` and `tail_still_frames < 6` on every single shot!
