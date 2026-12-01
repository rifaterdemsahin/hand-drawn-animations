#!/usr/bin/env python3
"""Animate locked 9:16 keyframes into 24 fps 2D indie-comic clips via seedance_2_0_mini (1.0 cr/s).
Reads story_shots.json (or example/story_shots.json), attaches refs/char_style_sheet.png on every
shot, and saves downloaded MP4 clips to clips/.
"""
import argparse
import concurrent.futures
import json
import pathlib
import subprocess
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "story_shots.json"
EXAMPLE_MANIFEST = ROOT / "example" / "story_shots.json"


def resolve_asset(rel_path: str) -> pathlib.Path:
    p = ROOT / rel_path
    if p.exists():
        return p
    alt = ROOT / "example" / rel_path
    if alt.exists():
        return alt
    raise FileNotFoundError(f"Missing asset: {rel_path} (checked {p} and {alt})")


def run_shot(shot: dict, char_ref: pathlib.Path, clips_dir: pathlib.Path, dry_run: bool):
    sid = shot["id"]
    clip_name = shot.get("clip", f"{sid.lower()}.mp4")
    out_mp4 = clips_dir / clip_name

    if out_mp4.exists() and out_mp4.stat().st_size > 100_000:
        print(f"[SKIP] {sid}: {out_mp4.name} already exists", flush=True)
        return

    start_img = resolve_asset(shot["start_image"])
    duration = int(shot.get("duration", 4))
    cmd = [
        "higgsfield", "generate", "create", "seedance_2_0_mini",
        "--aspect-ratio", "9:16",
        "--resolution", "720p",
        "--duration", str(duration),
        "--generate-audio", "false",
        "--start-image", str(start_img),
        "--image", str(char_ref),
        "--prompt", shot["prompt"],
        "--wait", "--wait-timeout", "15m", "--wait-interval", "5s",
        "--json",
    ]
    if shot.get("end_image"):
        end_img = resolve_asset(shot["end_image"])
        cmd += ["--end-image", str(end_img)]

    if dry_run:
        print(f"[DRY-RUN] {sid} ({duration}s, {duration} cr): {' '.join(cmd[:14])} ...", flush=True)
        return

    print(f"[START] {sid} ({duration}s, {duration} cr) -> {out_mp4.name}", flush=True)
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"{sid} failed (rc={res.returncode}):\n{res.stdout}\n{res.stderr}")

    (clips_dir / f"{sid.lower()}_job.json").write_text(res.stdout, encoding="utf-8")
    parsed = json.loads(res.stdout)
    job = parsed[0] if isinstance(parsed, list) else parsed
    url = job.get("result_url")
    if job.get("status") != "completed" or not url:
        raise RuntimeError(f"{sid} unexpected job response: {job}")

    tmp = clips_dir / f".{clip_name}.tmp"
    urllib.request.urlretrieve(url, str(tmp))
    tmp.replace(out_mp4)
    print(f"[DONE]  {sid}: {out_mp4.name} ({out_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Animate vertical comic story beats via seedance_2_0_mini.")
    ap.add_argument("--manifest", type=pathlib.Path, default=None, help="Path to story_shots.json")
    ap.add_argument("--only", default="", help="Comma-separated shot IDs to run (e.g. S01,S06b)")
    ap.add_argument("--workers", type=int, default=3, help="Concurrent API jobs (default 3)")
    ap.add_argument("--dry-run", action="store_true", help="Print planned API commands without spending credits")
    args = ap.parse_args()

    manifest_path = args.manifest or (DEFAULT_MANIFEST if DEFAULT_MANIFEST.exists() else EXAMPLE_MANIFEST)
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    char_ref = resolve_asset(data.get("char_style_sheet", "refs/char_style_sheet.png"))

    clips_dir = ROOT / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    wanted = {x.strip().lower() for x in args.only.split(",") if x.strip()}
    shots = [s for s in data["shots"] if not wanted or s["id"].lower() in wanted]
    total_cr = sum(int(s.get("duration", 4)) for s in shots)
    print(f"Manifest: {manifest_path.name} | Shots: {len(shots)} | Planned credits: {total_cr} cr", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = [ex.submit(run_shot, s, char_ref, clips_dir, args.dry_run) for s in shots]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    print("Animation batch complete. Next: run `python3 src/check_strips.py` before assembling.")


if __name__ == "__main__":
    main()
