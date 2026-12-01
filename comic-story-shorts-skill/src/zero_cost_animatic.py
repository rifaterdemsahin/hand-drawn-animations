#!/usr/bin/env python3
"""Generic $0 stand-in for Layers 3 + 4 (keyframes + animation), driven by story_shots.json.

For every shot it builds a 6 s / 24 fps clip into <skill>/clips/<clip> from ONE of:
  - "start_image" (+ optional "end_image")  -> full-frame 9:16 keyframes you supply
  - "panel_crop": [x0, y0, x1, y1]          -> a pose cropped from the Master Character Sheet,
                                               framed as an ink-bordered comic panel
and animates it with a "motion" preset:
  pushin | pullback | laugh | shock | bob | drift   (FLF shots: start dissolves into end)

Usage:  python3 src/zero_cost_animatic.py --manifest productions/<name>/story_shots.json
Swap this step for src/animate_clips.py (Seedance via Higgsfield, ~1 cr/s) when you want real AI motion.
"""
import argparse
import json
import math
import pathlib
import subprocess

from PIL import Image, ImageDraw

SKILL = pathlib.Path(__file__).resolve().parent.parent
CLIPS = SKILL / "clips"
W, H, FPS, SECS = 1080, 1920, 24, 6
N = FPS * SECS

COBALT, COBALT_D, CORAL = (46, 86, 166), (34, 62, 128), (244, 140, 138)
PARCH, INK = (246, 239, 228), (17, 19, 22)
PRESETS = ("pushin", "pullback", "laugh", "shock", "bob", "drift")


def resolve(rel: str, manifest_dir: pathlib.Path) -> pathlib.Path:
    for base in (manifest_dir, SKILL, SKILL / "example"):
        p = base / rel
        if p.exists():
            return p
    raise FileNotFoundError(f"Missing asset {rel!r} (looked in {manifest_dir}, {SKILL}, {SKILL / 'example'})")


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def background(t: float, palette: dict) -> Image.Image:
    im = Image.new("RGB", (W, H), tuple(palette.get("bg", COBALT)))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=tuple(palette.get("bg_lines", COBALT_D)), width=3)
    off = 120 * math.sin(t * 0.6)
    d.polygon([(560 + off, 0), (900 + off, 0), (340 + off, H), (0 + off, H)], fill=tuple(palette.get("beam", CORAL)))
    return im


def make_panel(sheet: Image.Image, crop: list) -> Image.Image:
    c = sheet.crop(tuple(crop))
    c = c.resize((900, int(c.height * 900 / c.width)), Image.Resampling.LANCZOS)
    if c.height > 1100:  # keep the panel above the caption band
        c = c.resize((int(c.width * 1100 / c.height), 1100), Image.Resampling.LANCZOS)
    p = Image.new("RGB", (c.width + 40, c.height + 40), PARCH)
    p.paste(c, (20, 20))
    ImageDraw.Draw(p).rectangle([0, 0, p.width - 1, p.height - 1], outline=INK, width=10)
    return p


def zoom(img: Image.Image, z: float, cx: float, cy: float) -> Image.Image:
    cw, ch = img.width / z, img.height / z
    x0 = min(max(cx - cw / 2, 0), img.width - cw)
    y0 = min(max(cy - ch / 2, 0), img.height - ch)
    return img.resize((W, H), Image.Resampling.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def acting(preset: str, t: float, f: int):
    """Return (dx, dy, zoom) for a preset at time t."""
    boil = (f // 2) % 3 - 1  # hand-drawn line boil on twos
    if preset == "laugh":
        return boil, -abs(14 * math.sin(t * 11)), 1.0 + 0.05 * t / SECS
    if preset == "shock":
        return 6 * math.sin(t * 47), 4 * math.cos(t * 39), 0.85 + 0.25 * ease(t / 0.35) - 0.04 * ease((t - 0.35) / 1.0)
    if preset == "bob":
        return 18 * math.sin(t * 1.3) + boil, -10 * math.sin(t * 2.6), 1.0 + 0.04 * t / SECS
    if preset == "drift":
        return 40 * (t / SECS - 0.5) + boil, 3 * math.sin(t * 2.0), 1.03
    return boil, 3 * math.sin(t * 2.0), 1.0 + 0.10 * ease(t / SECS)  # pushin (default)


def encoder(out: pathlib.Path):
    return subprocess.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out),
    ], stdin=subprocess.PIPE)


def render_fullframe(shot: dict, mdir: pathlib.Path, out: pathlib.Path):
    start = Image.open(resolve(shot["start_image"], mdir)).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    end = None
    if shot.get("end_image"):
        end = Image.open(resolve(shot["end_image"], mdir)).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    fx, fy = shot.get("focus", [W / 2, H / 2])  # where the pullback starts zoomed-in on the end frame
    enc = encoder(out)
    for f in range(N):
        t = f / FPS
        a = zoom(start, 1.0 + 0.14 * t / 2.3, W / 2, H * 0.47)
        if end is not None:
            zb = 2.4 - 1.4 * (1 - (1 - min(max((t - 1.6) / 4.4, 0), 1)) ** 2)
            frame = Image.blend(a, zoom(end, zb, fx, fy), ease((t - 1.6) / 0.7))
        elif shot.get("motion") == "pullback":
            frame = zoom(start, 1.35 - 0.35 * ease(t / SECS), fx, fy)
        else:
            frame = zoom(start, 1.0 + 0.12 * t / SECS, W / 2 + 30 * math.sin(t), H * 0.45)
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    assert enc.wait() == 0


def render_panel(shot: dict, sheet: Image.Image, palette: dict, out: pathlib.Path):
    p = make_panel(sheet, shot["panel_crop"])
    preset = shot.get("motion", "pushin")
    cy0 = 120 + p.height // 2 if p.height > 1100 else 760
    enc = encoder(out)
    for f in range(N):
        t = f / FPS
        frame = background(t, palette)
        dx, dy, z = acting(preset, t, f)
        sp = p.resize((int(p.width * z), int(p.height * z)), Image.Resampling.BICUBIC)
        frame.paste(sp, (int((W - sp.width) / 2 + dx), int(cy0 - sp.height / 2 + dy)))
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    assert enc.wait() == 0


def main():
    ap = argparse.ArgumentParser(description="$0 keyframe + animatic renderer for story_shots.json")
    ap.add_argument("--manifest", type=pathlib.Path, required=True)
    ap.add_argument("--only", default="", help="Comma-separated shot IDs")
    args = ap.parse_args()

    mpath = args.manifest.resolve()
    mdir = mpath.parent
    data = json.loads(mpath.read_text(encoding="utf-8"))
    palette = data.get("palette", {})
    sheet = None
    CLIPS.mkdir(parents=True, exist_ok=True)
    wanted = {x.strip().lower() for x in args.only.split(",") if x.strip()}

    for shot in data["shots"]:
        if wanted and shot["id"].lower() not in wanted:
            continue
        out = CLIPS / shot["clip"]
        if shot.get("motion", "pushin") not in PRESETS:
            raise SystemExit(f"{shot['id']}: unknown motion {shot['motion']!r}; use one of {PRESETS}")
        if "panel_crop" in shot:
            if sheet is None:
                sheet = Image.open(resolve(data["char_style_sheet"], mdir)).convert("RGB")
            render_panel(shot, sheet, palette, out)
        elif shot.get("start_image"):
            render_fullframe(shot, mdir, out)
        else:
            raise SystemExit(f"{shot['id']}: needs 'panel_crop' or 'start_image'")
        print(f"[DONE] {shot['id']} -> clips/{shot['clip']} ({shot.get('motion', 'pushin')})", flush=True)


if __name__ == "__main__":
    main()
