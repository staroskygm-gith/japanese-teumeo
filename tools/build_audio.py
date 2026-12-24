#!/usr/bin/env python3
"""content/lessons.json -> public/audio/*.mp3 + public/data.json (macOS say, ffmpeg 필요).
음성 교체: JA_VOICE="Kyoko (Enhanced)" python3 tools/build_audio.py"""
import array, hashlib, json, math, os, random, subprocess, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE, OUT = ROOT / ".cache", ROOT / "public/audio"
SR = 22050
JA, KO = os.environ.get("JA_VOICE", "Kyoko"), os.environ.get("KO_VOICE", "Yuna (Premium)")
CACHE.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)

def tts(voice, text, rate):
    f = CACHE / (hashlib.sha1(f"{voice}|{rate}|{text}".encode()).hexdigest() + ".wav")
    if not f.exists():
        tmp = f.with_name("tmp.wav")
        subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(tmp),
                        f"--data-format=LEI16@{SR}", text], check=True)
        tmp.rename(f)
    with wave.open(str(f)) as w:
        a = array.array("h", w.readframes(w.getnframes()))
    if not a or max(a) < 500: raise SystemExit(f"빈 음성: {voice} {text}")
    # 앞뒤 무음을 잘라 간격을 일정하게
    lo = next(i for i, x in enumerate(a) if abs(x) > 150)
    hi = next(i for i in range(len(a) - 1, -1, -1) if abs(a[i]) > 150)
    return a[max(0, lo - 400):hi + 1500]

def tone():
    n = int(SR * .16)
    return array.array("h", (int(3800 * math.sin(math.pi * i / n) * math.sin(2 * math.pi * 660 * i / SR)) for i in range(n)))

class Track:
    def __init__(s): s.a = array.array("h"); s.cues = []; s.marks = []
    def now(s): return round(len(s.a) / SR, 2)
    def cue(s, phase, text="", pid=None): s.cues.append([s.now(), phase, text, pid])
    def mark(s, label): s.marks.append([s.now(), label])
    def gap(s, sec): s.a.extend(array.array("h", bytes(2 * int(SR * sec))))
    def ko(s, text, after=.5): s.a.extend(tts(KO, text, 185)); s.gap(after)
    def ja(s, text, slow=False, after=.6):
        c = tts(JA, text, 110 if slow else 165); s.a.extend(c); s.gap(after); return len(c) / SR
    def turn(s, sec): s.a.extend(tone()); s.gap(sec)
    def guide(s, text): s.cue("guide", text); s.ko(text, .7)

def dur(p): return len(tts(JA, p["ja"], 165)) / SR

def teach(t, p):
    t.mark(p["ko"])
    if p.get("hear"):
        t.cue("listen", p["ko"], p["id"]); t.ko("이번에는 듣고 알아들을 말입니다.")
    t.cue("listen", p["ko"], p["id"]); t.ko(p["ko"] + ("" if p["ko"][-1] in "?." else "."))
    t.ja(p["ja"], after=.9); t.ja(p["ja"], slow=True, after=.9)
    if p.get("note"): t.ko(p["note"], .7)
    t.cue("repeat", p["ko"], p["id"]); t.ko("따라 말해 보세요.", .3)
    for c in p.get("chunks", []):
        d = t.ja(c, slow=True, after=.2); t.turn(d + 1)
    for slow in (True, False, False):
        d = t.ja(p["ja"], slow=slow, after=.2); t.turn(d * 1.2 + 1)

def recall(t, p):
    if p.get("hear"):
        t.cue("understand", "무슨 뜻일까요?"); t.ja(p["ja"], after=.2); t.turn(3)
        t.cue("answer", p["ko"], p["id"]); t.ko(p["ko"] + ("" if p["ko"][-1] in "?." else ".")); t.ja(p["ja"], after=1)
    else:
        t.cue("recall", p["ko"]); t.ko(p["ko"] + ("" if p["ko"][-1] in "?." else "."), .2); t.turn(dur(p) * 1.4 + 2.2)
        t.cue("answer", p["ko"], p["id"]); d = t.ja(p["ja"], after=.2); t.turn(d * 1.2 + .8)

def roleplay(t, L, P):
    t.mark("실전 대화"); t.guide("이제 실전입니다. 상황을 듣고 일본어로 말해 보세요.")
    for x in L["dialog"]:
        if x[0] == "hear":
            p = P[x[1]]; t.cue("understand", "상대의 말을 들어 보세요"); t.ja(p["ja"], after=1.6)
            t.cue("answer", p["ko"], p["id"]); t.gap(1)
        else:
            p = P[x[2]]; t.cue("recall", x[1]); t.ko(x[1], .2); t.turn(dur(p) * 1.4 + 2.4)
            t.cue("answer", p["ko"], p["id"]); t.ja(p["ja"], after=1.5)

def learn(L, prev, P):
    t = Track(); t.mark("시작"); t.guide(f"{L['title']}. {L['scene']}")
    t.guide("신호음이 들리면 소리 내어 말해 보세요.")
    if prev:
        t.mark("지난 레슨 복습"); t.guide("먼저 지난 레슨을 떠올려 봅시다.")
        for p in prev["phrases"][:4]: recall(t, p)
    ps = L["phrases"]
    for i, p in enumerate(ps):
        teach(t, p)
        back = [ps[j] for j in (i - 1, i - 3) if j >= 0]   # 간격을 두고 다시 꺼내기
        if back:
            t.guide("앞에서 배운 말을 떠올려 보세요.")
            for q in back: recall(t, q)
        recall(t, p)
    t.mark("전체 떠올리기"); t.guide("배운 말을 섞어서 떠올려 봅시다.")
    for p in random.Random(L["id"]).sample(ps, len(ps)): recall(t, p)
    roleplay(t, L, P); t.guide("잘하셨습니다. 오늘 레슨을 마칩니다.")
    return t

def review(L, P):
    t = Track(); t.mark("시작"); t.guide(f"{L['title']} 복습입니다. 신호음이 들리면 말해 보세요.")
    for p in random.Random(L["id"] + "r").sample(L["phrases"], len(L["phrases"])):
        t.mark(p["ko"]); recall(t, p)
    roleplay(t, L, P); t.guide("복습을 마칩니다.")
    return t

def mp3(samples, name):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-b:a", "64k", str(OUT / name)], input=samples.tobytes(), check=True)

def main():
    Ls = json.loads((ROOT / "content/lessons.json").read_text())
    P = {p["id"]: p for L in Ls for p in L["phrases"]}
    out = []
    for i, L in enumerate(Ls):
        tracks = {}
        for kind, t in (("learn", learn(L, Ls[i - 1] if i else None, P)), ("review", review(L, P))):
            f = f"{L['id']}-{kind}.mp3"; mp3(t.a, f)
            tracks[kind] = {"src": f"audio/{f}", "duration": t.now(), "cues": t.cues, "marks": t.marks}
            print(f"{f}: {t.now() / 60:.1f}분")
        for p in L["phrases"]: mp3(tts(JA, p["ja"], 165), f"p-{p['id']}.mp3")
        out.append({"id": L["id"], "title": L["title"], "scene": L["scene"], "tracks": tracks,
                    "phrases": [{k: p.get(k) for k in ("id", "ko", "read", "note", "hear")} for p in L["phrases"]]})
    (ROOT / "public/data.json").write_text(json.dumps(out, ensure_ascii=False))
if __name__ == "__main__": main()
