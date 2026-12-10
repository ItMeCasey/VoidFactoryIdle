#!/usr/bin/env python3
"""Synthesizes the game's sounds from scratch (sine and noise with envelopes, no samples) and encodes them to .ogg with ffmpeg.
Writes scripts/assets/voidfactoryidle/sounds/<name>.ogg and sounds.json. Run: python scripts/make_sounds.py (needs numpy and ffmpeg)."""
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent / "assets" / "voidfactoryidle"
rng = np.random.default_rng(20261210)

def t(seconds):
    return np.arange(int(SR * seconds)) / SR

def env(n, attack=0.004, release=0.5):
    a = max(1, int(SR * attack))
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    r = max(1, int(n * release))
    e[-r:] *= np.linspace(1, 0, r) ** 2
    return e

def tone(freq, seconds, shape="sine", vol=0.5):
    x = t(seconds)
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, x.shape)) / SR if np.ndim(freq) else 2 * np.pi * freq * x
    w = np.sin(ph) if shape == "sine" else np.sign(np.sin(ph)) * 0.6 if shape == "square" else 2 * (ph / (2 * np.pi) % 1) - 1
    return w * env(len(x)) * vol

def noise(seconds, vol=0.3, lowpass=0.2):
    x = rng.standard_normal(int(SR * seconds))
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        y[i] = y[i - 1] + lowpass * (x[i] - y[i - 1])
    return y / (np.max(np.abs(y)) + 1e-9) * env(len(x)) * vol

def seq(parts, gap=0.0):
    out = []
    for p in parts:
        out.append(p)
        if gap:
            out.append(np.zeros(int(SR * gap)))
    return np.concatenate(out)

def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out

def echo(x, delay=0.11, gain=0.35, times=3):
    out = np.concatenate([x, np.zeros(int(SR * delay * times))])
    for k in range(1, times + 1):
        d = int(SR * delay * k)
        out[d:d + len(x)] += x * gain ** k
    return out

sounds = {
    "click": tone(1400, 0.05, vol=0.35) + noise(0.05, 0.08, 0.6),
    "deny": tone(150, 0.14, "square", 0.3),
    "sell": seq([tone(880, 0.06, vol=0.4), tone(1320, 0.09, vol=0.4)]),
    "buy": echo(seq([tone(523.25, 0.07, vol=0.4), tone(659.25, 0.07, vol=0.4), tone(783.99, 0.12, vol=0.45)]), 0.09, 0.3, 2),
    "harvest": mix(tone(np.linspace(150, 55, int(SR * 0.2)), 0.2, vol=0.6), noise(0.12, 0.35, 0.15)),
    "complete": echo(seq([tone(f, 0.16, vol=0.4) for f in (523.25, 659.25, 783.99, 1046.5)]), 0.16, 0.45, 4),
    "machine": mix(tone(np.linspace(140, 60, int(SR * 0.14)), 0.14, vol=0.7), noise(0.09, 0.35, 0.3), tone(1700, 0.04, vol=0.25)),
    "whir": mix(tone(np.linspace(80, 150, int(SR * 0.7)), 0.7, "saw", 0.22), noise(0.7, 0.18, 0.05)),
    "collapse": mix(tone(np.linspace(700, 38, int(SR * 1.6)), 1.6, vol=0.55), noise(1.4, 0.4, 0.05), tone(np.linspace(350, 30, int(SR * 1.6)), 1.6, "saw", 0.18)),
}

(OUT / "sounds").mkdir(parents=True, exist_ok=True)
events = {}
for name, data in sounds.items():
    data = np.clip(data / max(1.0, np.max(np.abs(data)) / 0.9), -1, 1)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / f"{name}.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((data * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "4", str(OUT / "sounds" / f"{name}.ogg")], check=True)
    events[name] = {"sounds": [{"name": f"voidfactoryidle:{name}"}]}
(OUT / "sounds.json").write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
print("made", len(sounds), "sounds:", ", ".join(sounds))
