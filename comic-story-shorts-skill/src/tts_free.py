#!/usr/bin/env python3
"""$0 Free Narration Voiceover & Word-Timing Generator (edge-tts with macOS say fallback).
Reads script.txt (or example/script.txt), writes:
  audio/vo.wav        (48 kHz stereo PCM WAV, universal aresample=48000)
  audio/vo_words.json (word-level start/end timestamps for synced yellow-gold captions)
"""
import argparse
import asyncio
import json
import pathlib
import platform
import re
import shutil
import subprocess
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "audio"
DEFAULT_SCRIPT = ROOT / "script.txt"
EXAMPLE_SCRIPT = ROOT / "example" / "script.txt"
DEFAULT_VOICE = "en-US-AndrewNeural"


async def synth_edge_tts_with_words(text: str, out_mp3: pathlib.Path, voice: str, rate: str):
    import edge_tts  # type: ignore

    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    audio_chunks = bytearray()
    raw_boundaries = []
    async for chunk in comm.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_chunks.extend(chunk["data"])
        elif ctype == "WordBoundary":
            t0 = chunk["offset"] / 1e7
            dur = chunk["duration"] / 1e7
            raw_boundaries.append({
                "word": chunk["text"].strip(),
                "start": round(t0, 4),
                "end": round(t0 + dur, 4),
            })
    out_mp3.write_bytes(bytes(audio_chunks))
    return raw_boundaries


def align_boundaries_to_script(text: str, boundaries: list, total_dur: float) -> list:
    """Attach exact punctuation from script tokens onto edge-tts word timings, or compute
    proportional timings cleanly when using an offline fallback backend."""
    tokens = text.split()
    if len(boundaries) == len(tokens):
        return [
            {"word": tok, "start": b["start"], "end": b["end"]}
            for tok, b in zip(tokens, boundaries)
        ]

    if boundaries:
        # Match tokens sequentially by alphanumeric skeleton; interpolate any missed token
        def norm(s: str) -> str:
            return re.sub(r"[^a-z0-9]", "", s.lower())

        out = []
        bi = 0
        for tok in tokens:
            nt = norm(tok)
            matched = None
            for look in range(bi, min(len(boundaries), bi + 4)):
                if norm(boundaries[look]["word"]) == nt:
                    matched = boundaries[look]
                    bi = look + 1
                    break
            if matched:
                out.append({"word": tok, "start": matched["start"], "end": matched["end"]})
            else:
                prev_e = out[-1]["end"] if out else 0.0
                out.append({"word": tok, "start": round(prev_e, 4), "end": round(min(total_dur, prev_e + 0.22), 4)})
        return out

    # Proportional word timing fallback (offline macOS say / stub)
    weights = [max(2, len(re.sub(r"[^A-Za-z0-9]", "", tok))) + (4 if tok.endswith((".", "?", "!")) else 0) for tok in tokens]
    wsum = float(sum(weights)) or 1.0
    cursor = 0.0
    out = []
    for tok, w in zip(tokens, weights):
        dur = total_dur * (w / wsum)
        out.append({"word": tok, "start": round(cursor, 4), "end": round(cursor + dur * 0.92, 4)})
        cursor += dur
    return out


def convert_to_48k_stereo(src: pathlib.Path, dst: pathlib.Path) -> float:
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(src),
        "-af", "aresample=48000,highpass=f=70,pan=stereo|c0=c0|c1=c0",
        "-c:a", "pcm_s16le", str(dst),
    ], check=True)
    with wave.open(str(dst), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def main():
    ap = argparse.ArgumentParser(description="$0 free storytelling voiceover & word-timing generator.")
    ap.add_argument("--script", type=pathlib.Path, default=None)
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--rate", default="+6%", help="Speaking rate offset for crisp Shorts pacing (default +6%%)")
    args = ap.parse_args()

    script_path = args.script or (DEFAULT_SCRIPT if DEFAULT_SCRIPT.exists() else EXAMPLE_SCRIPT)
    text = script_path.read_text(encoding="utf-8").strip()
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    vo_wav = AUDIO_DIR / "vo.wav"
    raw_mp3 = AUDIO_DIR / "vo_raw.mp3"

    backend = "edge-tts"
    boundaries = []
    try:
        boundaries = asyncio.run(synth_edge_tts_with_words(text, raw_mp3, args.voice, args.rate))
        dur = convert_to_48k_stereo(raw_mp3, vo_wav)
    except Exception as exc:
        print(f"edge-tts unavailable ({exc}); using local fallback...")
        if platform.system() == "Darwin" and shutil.which("say"):
            backend = "macos-say"
            aiff = AUDIO_DIR / "vo_raw.aiff"
            subprocess.run(["say", "-r", "185", "-o", str(aiff), text], check=True)
            dur = convert_to_48k_stereo(aiff, vo_wav)
            aiff.unlink(missing_ok=True)
        else:
            backend = "silent-timing-stub"
            est_sec = max(12.0, len(text.split()) / 3.2)
            subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-f", "lavfi", "-t", f"{est_sec:.2f}", "-i", "anullsrc=r=48000:cl=stereo",
                "-c:a", "pcm_s16le", str(vo_wav),
            ], check=True)
            dur = est_sec

    words = align_boundaries_to_script(text, boundaries, dur)
    (AUDIO_DIR / "vo_words.json").write_text(json.dumps(words, indent=2), encoding="utf-8")
    print(f"VO READY ({backend}): {vo_wav} | dur={dur:.2f}s | words={len(words)} -> audio/vo_words.json")


if __name__ == "__main__":
    main()
