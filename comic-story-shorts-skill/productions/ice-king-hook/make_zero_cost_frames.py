#!/usr/bin/env python3
"""$0 stand-in for Layers 3 + 4 of the comic-story-shorts skill.

Layer 3 ($0 keyframes): crops each pose from the Master Character Sheet
(example/refs/char_style_sheet.png) and composes it as an ink-bordered comic
panel on the locked cobalt/coral palette -> keyframes/sNN_start.png.

Layer 4 ($0 animation): instead of Seedance 2.0 Mini (1 cr/s via Higgsfield),
renders 6 s / 24 fps clips locally with camera moves, character acting
(bounce / tremble / bob) and hand-drawn "line boil" jitter on twos
-> <skill>/clips/sNN.mp4, ready for src/check_strips.py and src/assemble.py.
"""
import math
import pathlib
import subprocess

import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent.parent
SHEET = SKILL / "example/refs/char_style_sheet.png"
KF = HERE / "keyframes"
CLIPS = SKILL / "clips"
W, H, FPS, SECS = 1080, 1920, 24, 6
N = FPS * SECS

COBALT, COBALT_D = (46, 86, 166), (34, 62, 128)
CORAL = (244, 140, 138)
PARCH = (246, 239, 228)
INK = (17, 19, 22)

# Pose crops on the 1376x768 master sheet (x0, y0, x1, y1)
POSES = {
    "s02": (1010, 30, 1340, 380),   # mocking merchant, roaring laugh
    "s03": (375, 405, 655, 710),    # hero, wide-eyed shock
    "s04": (1000, 390, 1345, 745),  # Havana bartender with iced glass
    "s05": (332, 28, 660, 392),     # hero holding glacier-cyan ice cube
}


def background(t: float) -> Image.Image:
    """Cobalt interior with a slowly drifting diagonal coral sunbeam + ink hatching."""
    im = Image.new("RGB", (W, H), COBALT)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 64):  # timber plank lines
        d.line([(0, y), (W, y)], fill=COBALT_D, width=3)
    off = 120 * math.sin(t * 0.6)
    d.polygon([(560 + off, 0), (900 + off, 0), (340 + off, H), (0 + off, H)], fill=CORAL)
    return im


def panel(pose: str) -> Image.Image:
    crop = Image.open(SHEET).convert("RGB").crop(POSES[pose])
    scale = 900 / crop.width
    crop = crop.resize((900, int(crop.height * scale)), Image.Resampling.LANCZOS)
    pw, ph = crop.width + 40, crop.height + 40
    p = Image.new("RGB", (pw, ph), PARCH)
    p.paste(crop, (20, 20))
    ImageDraw.Draw(p).rectangle([0, 0, pw - 1, ph - 1], outline=INK, width=10)
    return p


def make_keyframes():
    KF.mkdir(parents=True, exist_ok=True)
    for pose in POSES:
        frame = background(0.0)
        p = panel(pose)
        frame.paste(p, ((W - p.width) // 2, 760 - p.height // 2))
        frame.save(KF / f"{pose}_start.png")
        print(f"keyframe {pose}_start.png")


def encoder(out: pathlib.Path):
    return subprocess.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out),
    ], stdin=subprocess.PIPE)


def zoom(img: Image.Image, z: float, cx: float, cy: float) -> Image.Image:
    """Crop around (cx, cy) at zoom z and resize back to full frame."""
    cw, ch = img.width / z, img.height / z
    x0 = min(max(cx - cw / 2, 0), img.width - cw)
    y0 = min(max(cy - ch / 2, 0), img.height - ch)
    return img.resize((W, H), Image.Resampling.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def render_s01():
    start = Image.open(SKILL / "example/keyframes/s01_start.png").convert("RGB")
    end = Image.open(SKILL / "example/keyframes/s01_end.png").convert("RGB")
    enc = encoder(CLIPS / "s01.mp4")
    for f in range(N):
        t = f / FPS
        a = zoom(start, 1.0 + 0.14 * t / 2.3, 540, 900)          # smug push-in
        zb = 2.4 - 1.4 * (1 - (1 - min(max((t - 1.6) / 4.4, 0), 1)) ** 2)                          # pull back out the doors
        b = zoom(end, zb, 545, 870)
        mix = ease((t - 1.6) / 0.7)
        frame = Image.blend(a, b, mix)
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    enc.wait()


def render_panel_clip(pose: str):
    p = panel(pose)
    enc = encoder(CLIPS / f"{pose}.mp4")
    for f in range(N):
        t = f / FPS
        frame = background(t)
        boil = (f // 2) % 3 - 1  # hand-drawn line boil on twos
        if pose == "s02":    # belly laugh: fast shoulder bounce
            dx, dy, z = boil, -abs(14 * math.sin(t * 11)), 1.0 + 0.05 * t / SECS
        elif pose == "s03":  # shock: snap-zoom then tremble
            dx, dy = 6 * math.sin(t * 47), 4 * math.cos(t * 39)
            z = 0.85 + 0.25 * ease(t / 0.35) - 0.04 * ease((t - 0.35) / 1.0)
        elif pose == "s04":  # raise the glass: slow bob + drift
            dx, dy, z = 18 * math.sin(t * 1.3) + boil, -10 * math.sin(t * 2.6), 1.0 + 0.04 * t / SECS
        else:                # hero thesis push-in
            dx, dy, z = boil, 3 * math.sin(t * 2.0), 1.0 + 0.10 * ease(t / SECS)
        sp = p.resize((int(p.width * z), int(p.height * z)), Image.Resampling.BICUBIC)
        frame.paste(sp, (int((W - sp.width) / 2 + dx), int(760 - sp.height / 2 + dy)))
        if pose == "s05":    # twinkle glint on the ice cube
            g = ImageDraw.Draw(frame)
            r = 10 + 8 * abs(math.sin(t * 3.1))
            cx, cy = W / 2 - 190 * z + dx, 760 - 62 * z + dy
            g.line([(cx - r * 2, cy), (cx + r * 2, cy)], fill=(255, 255, 255), width=5)
            g.line([(cx, cy - r * 2), (cx, cy + r * 2)], fill=(255, 255, 255), width=5)
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    enc.wait()


if __name__ == "__main__":
    CLIPS.mkdir(parents=True, exist_ok=True)
    make_keyframes()
    render_s01()
    print("clip s01.mp4")
    for pose in POSES:
        render_panel_clip(pose)
        print(f"clip {pose}.mp4")
