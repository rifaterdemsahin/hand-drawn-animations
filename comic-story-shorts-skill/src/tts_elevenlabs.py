#!/usr/bin/env python3
"""Optional ElevenLabs Narration VO & Word-Timing Generator.
Reads ELEVENLABS_API_KEY from the environment, writes:
  audio/vo.wav            (48 kHz stereo PCM WAV, universal aresample=48000)
  audio/vo_alignment.json (character-level timestamps)
  audio/vo_words.json     (word-level start/end timestamps)
"""
import argparse
import base64
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "audio"
DEFAULT_SCRIPT = ROOT / "script.txt"
EXAMPLE_SCRIPT = ROOT / "example" / "script.txt"
DEFAULT_VOICE_ID = "cjVigY5qzO86Huf0OWal"
DEFAULT_MODEL_ID = "eleven_multilingual_v2"


def parse_words(align: dict) -> list:
    chars = align.get("characters", [])
    starts = align.get("character_start_times_seconds", [])
    ends = align.get("character_end_times_seconds", [])
    joined = "".join(chars)
    words = []
    for m in re.finditer(r"\S+", joined):
        c0, c1 = m.start(), m.end() - 1
        words.append({
            "word": m.group(0),
            "start": round(float(starts[c0]), 4),
            "end": round(float(ends[c1]), 4),
        })
    return words


def main():
    ap = argparse.ArgumentParser(description="Optional ElevenLabs storytelling VO generator.")
    ap.add_argument("--script", type=pathlib.Path, default=None)
    ap.add_argument("--voice-id", default=DEFAULT_VOICE_ID)
    ap.add_argument("--model-id", default=DEFAULT_MODEL_ID)
    ap.add_argument("--speed", type=float, default=1.10)
    args = ap.parse_args()

    env_name = "ELEVENLABS_API_KEY"
    cred = os.getenv(env_name, "").strip()
    if not cred:
        print(f"Set {env_name} first, or use the $0 generator: python3 src/tts_free.py", file=sys.stderr)
        sys.exit(1)

    script_path = args.script or (DEFAULT_SCRIPT if DEFAULT_SCRIPT.exists() else EXAMPLE_SCRIPT)
    text = script_path.read_text(encoding="utf-8").strip()
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{args.voice_id}/with-timestamps?output_format=mp3_44100_192"
    payload = json.dumps({
        "text": text,
        "model_id": args.model_id,
        "voice_settings": {
            "stability": 0.56,
            "similarity_boost": 0.78,
            "style": 0.12,
            "use_speaker_boost": True,
            "speed": args.speed,
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": cred,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    raw_mp3 = AUDIO_DIR / "vo_raw.mp3"
    raw_mp3.write_bytes(base64.b64decode(body["audio_base64"]))
    align = body.get("alignment") or body.get("normalized_alignment") or {}
    (AUDIO_DIR / "vo_alignment.json").write_text(json.dumps(align, indent=2), encoding="utf-8")

    vo_wav = AUDIO_DIR / "vo.wav"
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(raw_mp3),
        "-af", "aresample=48000,highpass=f=70,pan=stereo|c0=c0|c1=c0",
        "-c:a", "pcm_s16le", str(vo_wav),
    ], check=True)

    with wave.open(str(vo_wav), "rb") as wf:
        dur = wf.getnframes() / float(wf.getframerate())

    words = parse_words(align)
    (AUDIO_DIR / "vo_words.json").write_text(json.dumps(words, indent=2), encoding="utf-8")
    print(f"VO READY (ElevenLabs): {vo_wav} | dur={dur:.2f}s | words={len(words)} | chars={len(text)}")


if __name__ == "__main__":
    main()
