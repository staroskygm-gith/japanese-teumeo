#!/usr/bin/env python3
"""효과음 합성 -> public/audio/sfx-*.mp3 (ffmpeg 필요)"""
import array, math, random, subprocess
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "public/audio"; SR = 22050
R = random.Random(7)
def buf(sec): return [0.0] * int(SR * sec)
def note(b, at, f, d, v=.35, bell=False):
    s = int(at * SR)
    for i in range(min(int(d * SR), len(b) - s)):
        t = i / SR; env = min(1, t / .005) * (math.exp(-5 * t / d) if bell else min(1, (d - t) / .015))
        b[s + i] += v * env * (math.sin(2 * math.pi * f * t) + (.3 * math.sin(2 * math.pi * f * 2.76 * t) if bell else 0))
def rustle(b, at, d, v=.5):
    s, lp, prev = int(at * SR), 0, 0
    grains = [(R.uniform(0, d - .05), R.uniform(.015, .06), R.uniform(.3, 1)) for _ in range(int(d * 45))]
    for i in range(int(d * SR)):
        t = i / SR; g = sum(a * math.exp(-(t - o) / w * 3) for o, w, a in grains if 0 <= t - o < w * 2)
        x = R.uniform(-1, 1); lp += .75 * (x - lp); hp = lp - prev; prev = lp
        b[s + i] += v * g * hp * math.sin(math.pi * t / d) ** .5
S = {}
S["door"] = b = buf(1.8); note(b, 0, 784, .9, bell=True); note(b, .45, 587, 1.3, bell=True)
S["bag"] = b = buf(1.0); rustle(b, 0, .45); rustle(b, .5, .45)
S["yes"] = b = buf(.5); note(b, 0, 523, .18, .25, True); note(b, .13, 784, .35, .25, True)
S["no"] = b = buf(.5); note(b, 0, 440, .18, .25, True); note(b, .15, 330, .35, .25, True)
S["microwave"] = b = buf(3.0)
for i in range(int(1.7 * SR)):
    t = i / SR; b[i] += .13 * min(1, t * 8, (1.7 - t) * 12) * (math.sin(6.2832 * 120 * t) + .5 * math.sin(6.2832 * 240 * t) + .25 * math.sin(6.2832 * 361 * t))
note(b, 1.75, 1760, 1.2, .4, True)
S["register"] = b = buf(.7); note(b, 0, 1320, .09, .2); note(b, .22, 1320, .09, .2)
S["card"] = b = buf(.5); note(b, 0, 1568, .1, .22); note(b, .14, 2093, .2, .22)
for k, b in S.items():
    pcm = array.array("h", (int(max(-1, min(1, x)) * 30000) for x in b))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "64k", str(OUT / f"sfx-{k}.mp3")], input=pcm.tobytes(), check=True)
