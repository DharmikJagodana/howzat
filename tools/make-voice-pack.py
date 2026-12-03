#!/usr/bin/env python3
"""Generates a Howzat sound pack with Kokoro-82M, an open-source TTS model (Apache 2.0).

Setup (one time):
  pip install kokoro-onnx soundfile numpy
  # model + voices from https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX
  #   onnx/model.onnx  and  voices/<voice>.bin  -> put them in tools/.kokoro/
  # also needs ffmpeg on PATH for the crowd/stadium mix.

Usage:
  python3 tools/make-voice-pack.py                                  # English pack, bm_george
  python3 tools/make-voice-pack.py --pack hindi --voice hm_psi --lang hi --lines tools/lines-hi.txt --speed-scale 0.85
"""
import argparse, glob, os, pathlib, subprocess, tempfile
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--pack", default="default")
ap.add_argument("--voice", default="bm_george")
ap.add_argument("--lang", default="en-gb")
ap.add_argument("--lines", default=str(root / "tools" / "lines.txt"))
ap.add_argument("--speed-scale", type=float, default=1.0, help="e.g. 0.85 for clearer Hindi")
ap.add_argument("--model-dir", default=str(root / "tools" / ".kokoro"))
args = ap.parse_args()

md = pathlib.Path(args.model_dir)
voices_bin = md / "voices-v1.0.bin"
if not voices_bin.exists():  # pack the per-voice .bin files into the npz kokoro-onnx expects
    arrays = {pathlib.Path(f).stem: np.fromfile(f, dtype=np.float32).reshape(-1, 1, 256)
              for f in glob.glob(str(md / "voices" / "*.bin"))}
    with open(voices_bin, "wb") as fh:
        np.savez(fh, **arrays)
tts = Kokoro(str(md / "model.onnx"), str(voices_bin))

# Speed per event: commentators speed up when something big happens.
speed = {"start": 1.0, "done": 1.12, "error": 1.12, "waiting": 1.0, "rain": 0.95}

# Broadcast polish: tighten, slight presence boost, a touch of stadium PA echo, loudness-normalised.
VOICE_FX = ("highpass=f=90,equalizer=f=3000:t=q:w=1.2:g=3,"
            "aecho=0.8:0.5:60|110:0.18|0.10,"
            "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,volume=1.4")

out_root = root / "sounds" / args.pack
for row in pathlib.Path(args.lines).read_text(encoding="utf-8").splitlines():
    if not row.strip() or row.startswith("#"):
        continue
    parts = row.split("|")
    event, name, line = parts[0], parts[1], parts[2]
    crowd = len(parts) > 3 and parts[3].strip() == "crowd"
    samples, sr = tts.create(line, voice=args.voice, speed=speed.get(event, 1.0) * args.speed_scale, lang=args.lang)
    out = out_root / event / f"{name}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "v.wav")
        sf.write(raw, samples, sr)
        dur = len(samples) / sr
        if crowd:
            total = dur + 1.4
            fx = (f"anoisesrc=color=pink:amplitude=0.5:duration={total:.2f}[n];"
                  f"[n]lowpass=f=1600,highpass=f=180,volume=0.22,afade=t=in:d=0.3,"
                  f"afade=t=out:st={total-0.9:.2f}:d=0.9[crowd];"
                  f"[0]{VOICE_FX},adelay=120|120[v];"
                  f"[crowd][v]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[m]")
        else:
            fx = f"[0]{VOICE_FX},apad=pad_dur=0.25,alimiter=limit=0.95[m]"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", raw,
                        "-filter_complex", fx, "-map", "[m]", "-ar", "22050", "-ac", "1", str(out)],
                       check=True)
    print(f"{out.relative_to(root)}  ({dur:.1f}s)  {line}")
