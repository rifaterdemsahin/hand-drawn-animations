# Setup Guide — Comic Story Shorts Skill

Follow these exact 6 steps to generate a full 24 fps hand-drawn indie-comic vertical Short from scratch.

## Step 1 — Install the free render, voice, and video CLI tools
```bash
pip install edge-tts pillow numpy && brew install ffmpeg && npm i -g @higgsfield/cli
```
Gives your computer a free neural voice generator (`edge-tts`), Python image/audio math tooling for yellow-gold captions and linear mixing, FFmpeg for 1080p vertical BT.709 encoding, and the video CLI for one-credit-per-second animation clips.

*(Sign in to the video CLI once with `higgsfield auth login` when you are ready to animate clips in Step 5.)*

## Step 2 — Plug the skill into Claude Code (paid) or OpenCode + DeepSeek V4.1 (`$0` free)
- **Paid Claude Code:**
  ```bash
  cp -r comic-story-shorts-skill ~/.claude/skills/comic-story-shorts-skill
  ```
- **`$0` Free OpenCode (zero API key required):**
  ```bash
  brew install opencode
  cd comic-story-shorts-skill
  opencode -m opencode/deepseek-v4.1-flash-free
  ```
Loads the monoline comic style bible, start-and-end keyframe prompt templates, 4 fps QA strip checker, caption renderer, and YouTube loudness mixer automatically.

## Step 3 — Generate one Master Character & Style Sheet for zero dollars
- Paste the character sheet prompt from `prompts/master-sheet.md` into any free image generator and save the image as `refs/char_style_sheet.png`.
- Anchors every shot to the exact same face, outfit, flat monoline ink thickness, and coral-pink/cobalt-blue color palette so characters never morph between scenes.
- *(A verified Frederic Tudor sample sheet is bundled in `example/refs/char_style_sheet.png`.)*

## Step 4 — Generate `$0` vertical Start & End keyframes for each beat
- Generate `9:16` start and end frames for each 4-to-5-second beat using `prompts/keyframes.md` while passing `refs/char_style_sheet.png` as the visual reference, saving them into `keyframes/`.
- Lets you lock every camera pullback, pouring reveal, and comedic reaction visually for zero dollars before spending a single animation credit.
- *(Sample verified start/end keyframes are included in `example/keyframes/s01_start.png` and `example/keyframes/s01_end.png`.)*

## Step 5 — Animate each beat at one credit per second and inspect 4 fps strips
```bash
python3 src/animate_clips.py && python3 src/check_strips.py
```
Turns your locked keyframes into fluid 24 fps 2D animation with `seedance_2_0_mini` (`1.0 cr/s`) and exports 4-frames-per-second contact strips plus trailing-stillness metrics into `clips/sheets/` so you catch cloned characters, warped signs, or frozen tails before final assembly.

## Step 6 — Assemble the 9:16 master Short with synced captions and mixed audio
```bash
python3 src/tts_free.py && python3 src/assemble.py
```
Generates timed narration (`$0` via `edge-tts`), cuts every clip cleanly at native 24 fps with zero duplicate-frame stutter, burns word-synced `#F4C824` yellow-gold captions hard-clamped to shot boundaries, and masters audio to YouTube loudness (`-14.0 LUFS` linear, `-1.5 dBTP`).

*(Optional paid voice upgrade: export `ELEVENLABS_API_KEY` in your terminal and run `python3 src/tts_elevenlabs.py` instead of `src/tts_free.py`, then run `python3 src/assemble.py`.)*
