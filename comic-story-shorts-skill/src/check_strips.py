#!/usr/bin/env python3
"""Decode 4 fps dark-gutter contact strips and compute per-clip duplicate-frame % and
trailing-stillness metrics so morphs, cloned characters, warped prop text, and frozen ease-out
tails are caught BEFORE final assembly. Supports --self-test for zero-spend verification.
"""
import argparse
import json
import math
import pathlib
import subprocess
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLIPS_DIR = ROOT / "clips"
SHEETS_DIR = CLIPS_DIR / "sheets"


def analyze_motion(mp4: pathlib.Path, mask_caption_band: bool = False) -> dict:
    raw = subprocess.check_output([
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(mp4),
        "-vf", "scale=360:640,format=gray",
        "-f", "rawvideo", "-",
    ])
    n = len(raw) // (360 * 640)
    assert n >= 2, f"Clip too short ({n} frames): {mp4}"
    arr = np.frombuffer(raw[: n * 360 * 640], dtype=np.uint8).reshape(n, 640, 360).astype(np.float32)
    diffs = np.abs(np.diff(arr, axis=0))
    if mask_caption_band:
        diffs = diffs[:, :450, :]

    mads = diffs.mean(axis=(1, 2))
    p99s = np.percentile(diffs, 99, axis=(1, 2))

    dups = int(np.sum((mads < 0.25) & (p99s <= 4)))
    dup_pct = round(100.0 * dups / max(1, len(mads)), 2)

    tail_still = 0
    for m, p99 in zip(reversed(mads), reversed(p99s)):
        if m < 0.90 and p99 <= 8:
            tail_still += 1
        else:
            break

    last_active = n - 1
    while last_active > 0 and (mads[last_active - 1] < 1.5 and p99s[last_active - 1] <= 10):
        last_active -= 1

    return {
        "frames": n,
        "duration_sec": round(n / 24.0, 3),
        "dup_frames": dups,
        "dup_pct": dup_pct,
        "tail_still_frames": tail_still,
        "recommended_src_end": last_active,
        "tail_0_5s_mad": round(float(np.median(mads[-12:])) if len(mads) >= 12 else float(np.median(mads)), 3),
    }


def build_4fps_strip(mp4: pathlib.Path, out_jpg: pathlib.Path) -> int:
    with tempfile.TemporaryDirectory() as td:
        tdir = pathlib.Path(td)
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(mp4),
            "-vf", "fps=4,scale=270:480:flags=lanczos",
            str(tdir / "f_%03d.png"),
        ], check=True)
        frames = sorted(tdir.glob("f_*.png"))
        assert frames, f"No frames decoded from {mp4}"

        cols = 5
        rows = math.ceil(len(frames) / cols)
        tw, th, g, hdr = 270, 480, 6, 34
        canvas = Image.new("RGB", (cols * tw + (cols + 1) * g, hdr + rows * th + (rows + 1) * g), (16, 18, 22))
        draw = ImageDraw.Draw(canvas)
        font = ImageFont.load_default()
        draw.text((g, 10), f"{mp4.stem.upper()} ({mp4.name}) — {len(frames)} frames @ 4 fps", fill=(244, 200, 36), font=font)

        for i, fp in enumerate(frames):
            r, c = divmod(i, cols)
            x = g + c * (tw + g)
            y = hdr + g + r * (th + g)
            canvas.paste(Image.open(fp).convert("RGB"), (x, y))
            draw.rectangle([x + 4, y + 4, x + 70, y + 22], fill=(10, 12, 16))
            draw.text((x + 8, y + 7), f"{i * 0.25:4.2f}s", fill=(255, 255, 255), font=font)

        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_jpg, quality=88)
        return len(frames)


def run_self_test():
    """Verify strip extraction and duplicate/stillness detection on a synthetic 24-frame moving test clip."""
    with tempfile.TemporaryDirectory() as td:
        tdir = pathlib.Path(td)
        test_mp4 = tdir / "self_test_clip.mp4"
        test_jpg = tdir / "self_test_4fps.jpg"
        # Generate 1.5s (36 frames @ 24 fps) moving testsrc2 vertical clip
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=24:duration=1.5",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(test_mp4),
        ], check=True)
        n_tiles = build_4fps_strip(test_mp4, test_jpg)
        stats = analyze_motion(test_mp4)
        assert test_jpg.exists() and test_jpg.stat().st_size > 5_000, "Strip output missing"
        assert stats["dup_pct"] == 0.0 and stats["tail_still_frames"] == 0, f"Unexpected stats: {stats}"
        print(f"SELF-TEST PASS: {n_tiles} tiles @ 4 fps | frames={stats['frames']} | dup={stats['dup_pct']}% | tail_still={stats['tail_still_frames']}f")


def main():
    ap = argparse.ArgumentParser(description="Build 4 fps QA strips and audit clip motion/stillness.")
    ap.add_argument("--clips-dir", type=pathlib.Path, default=CLIPS_DIR)
    ap.add_argument("--self-test", action="store_true", help="Run synthetic 24fps self-test and exit 0")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return

    clips = sorted(p for p in args.clips_dir.glob("*.mp4") if not p.name.startswith("."))
    if not clips:
        raise SystemExit(f"No MP4 clips found in {args.clips_dir}. Run `python3 src/animate_clips.py` first.")

    report = {}
    for mp4 in clips:
        strip_jpg = args.clips_dir / "sheets" / f"{mp4.stem}_4fps.jpg"
        n_tiles = build_4fps_strip(mp4, strip_jpg)
        stats = analyze_motion(mp4)
        report[mp4.stem] = stats
        flag = "WARN_TAIL" if stats["tail_still_frames"] >= 6 else "OK"
        print(
            f"  {mp4.stem:6s}: {stats['frames']:3d}f ({stats['duration_sec']:.2f}s) | "
            f"dup={stats['dup_pct']:4.1f}% | tail_still={stats['tail_still_frames']:2d}f | "
            f"rec_end={stats['recommended_src_end']:3d} | {n_tiles} tiles -> {strip_jpg.name} [{flag}]"
        )

    out_json = args.clips_dir / "motion_report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Audit saved: {out_json}")


if __name__ == "__main__":
    main()
