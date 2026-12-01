# Production template

Create a new production from this folder with:

```bash
./scripts/new_production.sh my-story      # copies this template + sample art
./scripts/make_video.sh my-story          # renders productions/my-story/out/my-story.mp4
```

What you provide (see the "Prerequisites" page on the site):

| Folder / file | You supply | Spec |
|---|---|---|
| `story_shots.json` → `text` | Story, one line per beat | 4–14 beats, ~3–5.5 s spoken each (~10–15 words) |
| `refs/char_style_sheet.png` | Master Character Sheet | 16:9 or 4:3, flat 2D monoline, 4–6 poses on plain background |
| `keyframes/*.png` (optional) | Full-frame scenes | 1080×1920 PNG, lower third (y 1380–1650) kept clear for captions |
| `panel_crop` | Pixel box of each pose on the sheet | `[x0, y0, x1, y1]` — open the sheet in Preview → Tools → Show Inspector to read coords |
| `motion` | Acting preset | `pushin` `pullback` `laugh` `shock` `bob` `drift` |
| audio | nothing — free edge-tts voice + procedural music are generated | optional `ELEVENLABS_API_KEY` for a premium voice |
