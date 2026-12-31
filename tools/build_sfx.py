#!/usr/bin/env python3
"""효과음: 합성 + content/sfx의 녹음 -> public/audio/sfx-*.mp3 (ffmpeg 필요)"""
import array, math, random, shutil, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "public/audio"; SR = 22050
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
S["plates"] = b = buf(1.5)
for at in (0, .7): hit(b, at, ((1870, 1), (3120, .7), (4650, .4)), .3, .28); hit(b, at, ((210, 1),), .1, .4); hit(b, at + .07, ((2050, 1), (3400, .5)), .18, .12)
S["bill"] = b = buf(1.5)    # 철컥, 찰랑
hit(b, 0, ((260, 1), (700, .6)), .07, .5); hit(b, .12, ((330, 1), (900, .6)), .07, .5); note(b, .24, 2489, 1.1, .3, True)
for i, at in enumerate((.5, .6, .68, .8)): hit(b, at, ((3100 + 260 * (i % 3), 1), (4700, .5)), .16, .12)
S["star"] = b = buf(1.3)    # 반짝: 빠르게 올라가는 맑은 소리
for i, f in enumerate((1047, 1319, 1568, 2093, 2637)): note(b, i * .08, f, .5 + .1 * i, .2, True)
for f in (ROOT / "content/sfx").glob("*.mp3"): shutil.copy(f, OUT / f"sfx-{f.name}")   # 실제 녹음
# 길 묻기: 방향은 한쪽 귀에서만 난다. 휴대폰 스피커로 들어도 구별되게 높낮이도 다르다
S["right"] = b = buf(1.1)
for at in (0, .5): note(b, at, 1047, .3, .4, True); note(b, at + .12, 1397, .45, .4, True)
S["left"] = b = buf(1.1)
for at in (0, .5): note(b, at, 659, .3, .45, True); note(b, at + .12, 494, .45, .45, True)
S["far"] = b = buf(1.7)     # 핑, 핑, 핑: 점점 멀어진다
for i, v in enumerate((.6, .26, .1)): note(b, i * .45, 1175, .7, v, True)
# 호텔: 엘리베이터가 3층에 도착. 띵, 띵, 띠잉
S["lift"] = b = buf(2.0)
for at, f, d in ((0, 880, .35), (.4, 880, .35), (.8, 1319, 1.1)): note(b, at, f, d, .4, True)
SIDE = {"left": 0, "right": 1}
for k, b in S.items():
    pcm, ch = array.array("h", (int(max(-1, min(1, x)) * 30000) for x in b)), 1
    if k in SIDE: st = array.array("h", bytes(4 * len(pcm))); st[SIDE[k]::2] = pcm; pcm, ch = st, 2
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-b:a", "64k", str(OUT / f"sfx-{k}.mp3")], input=pcm.tobytes(), check=True)
