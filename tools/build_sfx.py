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
def hit(b, at, fs, d, v):   # 짧고 딱딱한 부딪힘
    for f, a in fs: note(b, at, f, d, v * a, True)
# 식당
S["bell"] = b = buf(1.6)
for i, (at, f) in enumerate(((0, 2093), (.09, 2637), (.2, 2349), (.33, 2637), (.5, 2093), (.72, 2349))): note(b, at, f, .8, .2 * .85 ** i, True)
S["steps"] = b = buf(1.7)
for i in range(3): hit(b, .5 * i, ((300, 1), (910, .4)), .09, .8); hit(b, .5 * i + .2, ((470, 1), (1400, .4)), .07, .6)
S["menu"] = b = buf(1.3)
for at in (0, .65):         # 책장: 스윽 커지다가 탁
    lp = 0
    for i in range(int(.38 * SR)):
        t = i / SR; lp += (.15 + 1.2 * t) * (R.uniform(-1, 1) - lp); b[int(at * SR) + i] += .55 * lp * (t / .38) ** 2 * min(1, (.38 - t) / .02)
    hit(b, at + .37, ((240, 1), (620, .5)), .06, .4)
S["plates"] = b = buf(1.5)
for at in (0, .7): hit(b, at, ((1870, 1), (3120, .7), (4650, .4)), .3, .28); hit(b, at, ((210, 1),), .1, .4); hit(b, at + .07, ((2050, 1), (3400, .5)), .18, .12)
S["water"] = b = buf(2.2)
for _ in range(110):        # 보글보글: 컵이 찰수록 높아진다
    o = R.uniform(0, 1.95); f = R.uniform(420, 800) * (1 + o * .55); d = R.uniform(.03, .08); s = int(o * SR)
    for i in range(int(d * SR)):
        t = i / SR; b[s + i] += .14 * math.sin(math.pi * t / d) * math.sin(6.2832 * (f * t + f * 3 * t * t))
lp = 0
for i in range(int(2.1 * SR)): t = i / SR; lp += .3 * (R.uniform(-1, 1) - lp); b[i] += .1 * lp * min(1, t * 6, (2.1 - t) * 6)
S["bill"] = b = buf(1.5)    # 철컥, 찰랑
hit(b, 0, ((260, 1), (700, .6)), .07, .5); hit(b, .12, ((330, 1), (900, .6)), .07, .5); note(b, .24, 2489, 1.1, .3, True)
for i, at in enumerate((.5, .6, .68, .8)): hit(b, at, ((3100 + 260 * (i % 3), 1), (4700, .5)), .16, .12)
for k, b in S.items():
    pcm = array.array("h", (int(max(-1, min(1, x)) * 30000) for x in b))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "64k", str(OUT / f"sfx-{k}.mp3")], input=pcm.tobytes(), check=True)
