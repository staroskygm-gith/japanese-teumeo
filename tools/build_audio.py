#!/usr/bin/env python3
"""content/lessons.json -> public/audio/*.mp3 + public/data.json (macOS say, ffmpeg 필요).
음성 교체: JA_VOICE="Kyoko" python3 tools/build_audio.py (GAIN에도 크기를 추가). 낱말 음성이 바뀌면 public/*.js의 p-*.mp3?v= 번호도 올린다.
주의: say가 行って를 "おこなって", 何ですか를 "なにですか"로 잘못 읽어 가나로 적는다. 읽는 법이 둘 이상인 한자는 가나로 만든 소리와 비교해 볼 것"""
import array, functools, hashlib, json, math, os, random, subprocess, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE, OUT = ROOT / ".cache", ROOT / "public/audio"
SR = 22050
JA, KO = os.environ.get("JA_VOICE", "Kyoko (Enhanced)"), os.environ.get("KO_VOICE", "Yuna (Premium)")
MAN = os.environ.get("GUIDE_VOICE", "Otoya (Enhanced)")   # 일본어 진행 안내
# 음성마다 다른 크기를 약 -19 LUFS로 맞춘다. 효과음과 신호음은 묻히지 않게 조금 키운다.
GAIN = {"Kyoko (Enhanced)": .65, "Otoya (Enhanced)": .72, "Yuna (Premium)": .81}
FX = 1.4
def amp(a, g): return array.array("h", (max(-32768, min(32767, int(x * g))) for x in a))
CACHE.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)

@functools.lru_cache(None)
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
    return amp(a[max(0, lo - 400):hi + 1500], GAIN.get(voice, 1))

def tone():
    n = int(SR * .16)
    return array.array("h", (int(3800 * FX * math.sin(math.pi * i / n) * math.sin(2 * math.pi * 660 * i / SR)) for i in range(n)))

def voice(p): return MAN if p and p.get("hear") else JA   # 상대 말은 남자, 내 말은 여자. 일본어 진행 트랙은 안내가 남자라 예외

class Track:
    def __init__(s): s.a = array.array("h"); s.cues = []; s.marks = []; s.checks = []; s.skips = []; s.guides = []; s.pans = []
    def now(s): return round(len(s.a) / SR, 2)
    def cue(s, phase, text="", pid=None): s.cues.append([s.now(), phase, text, pid])
    def mark(s, label): s.marks.append([s.now(), label])
    def gap(s, sec): s.a.extend(array.array("h", bytes(2 * int(SR * sec))))
    def ko(s, text, after=.5): s.a.extend(tts(KO, text, 185)); s.gap(after)
    def ja(s, text, slow=False, after=.6, who=None):
        c = tts(voice(who), text, 110 if slow else 165); s.a.extend(c); s.gap(after); return len(c) / SR
    def turn(s, sec): s.a.extend(tone()); s.gap(sec)
    def guide(s, text): s.cue("guide", text); s.ko(text, .7)

def dur(p): return len(tts(JA, p["ja"], 165)) / SR

def teach(t, p):
    t.mark(p["ko"])
    if p.get("hear"):
        t.cue("listen", p["ko"], p["id"]); t.ko("이번에는 듣고 알아들을 말입니다.")
    t.cue("listen", p["ko"], p["id"]); t.ko(p["ko"] + ("" if p["ko"][-1] in "?." else "."))
    t.ja(p["ja"], who=p, after=.9); t.ja(p["ja"], who=p, slow=True, after=.9)
    if p.get("note"): t.ko(p["note"], .7)
    t.cue("repeat", p["ko"], p["id"]); t.ko("따라 말해 보세요.", .3)
    for c in p.get("chunks", []):
        d = t.ja(c, who=p, slow=True, after=.2); t.turn(d + 1)
    for slow in (True, False, False):
        d = t.ja(p["ja"], who=p, slow=slow, after=.2); t.turn(d * 1.2 + 1)

def recall(t, p):
    if p.get("hear"):
        t.cue("understand", "무슨 뜻일까요?"); t.ja(p["ja"], who=p, after=.2); t.turn(3)
        t.cue("answer", p["ko"], p["id"]); t.ko(p["ko"] + ("" if p["ko"][-1] in "?." else ".")); t.ja(p["ja"], who=p, after=1)
    else:
        t.cue("recall", p["ko"]); t.ko(p["ko"] + ("" if p["ko"][-1] in "?." else "."), .2); t.turn(dur(p) * 1.4 + 2.2)
        t.cue("answer", p["ko"], p["id"]); d = t.ja(p["ja"], who=p, after=.2); t.turn(d * 1.2 + .8)

def roleplay(t, L, P):
    t.mark("실전 대화"); t.guide("이제 실전입니다. 상황을 듣고 일본어로 말해 보세요.")
    for x in L["dialog"]:
        if x[0] == "hear":
            p = P[x[1]]; t.cue("understand", "상대의 말을 들어 보세요"); t.ja(p["ja"], who=p, after=1.6)
            t.cue("answer", p["ko"], p["id"]); t.gap(1)
        else:
            p = P[x[2]]; t.cue("recall", x[1]); t.ko(x[1], .2); t.turn(dur(p) * 1.4 + 2.4)
            t.cue("answer", p["ko"], p["id"]); t.ja(p["ja"], who=p, after=1.5)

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

# ---- 일본어 진행 트랙: 효과음이 뜻을, 남자 목소리가 진행을 맡는다 ----
def pcm(args, data=None):
    r = subprocess.run(["ffmpeg", "-v", "error", *args, "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"], input=data, stdout=subprocess.PIPE, check=True)
    return array.array("h", r.stdout)
_sfx, _guide = {}, {}
SIDE = {"left": 0, "right": 1}   # 한쪽 귀에서만 나는 효과음
def sfx(t, k, after=.4):
    if k not in _sfx:
        a = pcm(["-i", str(OUT / f"sfx-{k}.mp3")]); _sfx[k] = amp(a, min(FX * (2 if k in SIDE else 1), 26000 / max(map(abs, a))))
    if k in SIDE: t.pans.append((len(t.a), len(t.a) + len(_sfx[k]), SIDE[k]))
    t.a.extend(_sfx[k]); t.gap(after)
def low(t, text, after=.6):
    if text not in _guide:
        _guide[text] = tts(MAN, text, 150)
    a = t.now(); t.a.extend(_guide[text]); t.guides.append([a, round(t.now() + min(after, .4), 2), *GUIDE[text]]); t.gap(after)
LISTEN, SPEAK, AGAIN, INJA, END = "聞いてください", "言ってください", "もう一度", "日本語で？", "おつかれさまでした"
GUIDE = {LISTEN: ("들어 주세요", "키이테 쿠다사이"), SPEAK: ("말해 주세요", "잇테 쿠다사이"), AGAIN: ("한 번 더", "모- 이치도"),
         INJA: ("일본어로는?", "니혼고데?"), END: ("수고하셨습니다", "오츠카레사마데시타")}

def okay():
    b = array.array("h", bytes(2 * int(SR * .3)))
    for at, f in ((0, 1047), (.08, 1397)):
        o, n = int(at * SR), int(.14 * SR)
        for i in range(n): b[o + i] += int(3000 * FX * min(1, i / 60) * math.exp(-5 * i / n) * math.sin(2 * math.pi * f * i / SR))
    return b

def check(t, p):
    """문장 + 두 번 따라 말할 틈. 참여 모드는 s로 돌아가 반복하거나, 누르면 k(확인음)로 간다.
    자동 모드는 auto초만 기다리고 n으로 간다. e와 k 사이는 앱이 늦게 반응해도 되는 여유."""
    s = t.now(); d = t.ja(p["ja"], after=.2); g = t.now()
    t.cue("check", p["ko"], p["id"]); t.turn(d * 3 + 3); e = t.now(); t.gap(.8)
    k = t.now(); t.a.extend(okay()); t.gap(.3)
    t.checks.append({"p": p["id"], "s": s, "g": g, "e": e, "k": k, "n": t.now(), "auto": round(d * 1.2 + 1.1, 2)})

def ja_track(L, P, hard=False):
    """hard=True: 어려운 말 복습. 표현마다 한 토막이고, 앱이 어려운 말의 토막만 들려준다."""
    J, t = L["ja"], Track(); SFX = J["sfx"]; ps = L["phrases"]
    place, enter = J.get("place", "가게"), J.get("enter", "door"); going = J.get("going", place + "에 들어갑니다")
    if not hard: t.mark("진행 말 익히기")
    if not hard: t.guide("이제 일본어로 진행합니다. 남자 목소리가 안내하는 말, 네 가지만 기억하세요.")
    for ko, x in (("들어 주세요.", LISTEN), ("말해 주세요.", SPEAK), ("한 번 더.", AGAIN), ("일본어로는?", INJA)) if not hard else ():
        t.cue("guide", ko); t.ko(ko, .3); low(t, x, .6); low(t, x, .9)
    a = t.now()
    if not hard: t.guide("지금은 참여 모드입니다. 문장을 듣고 두 번 따라 말한 뒤, 이어폰 버튼을 두 번 누르면 다음으로 갑니다. 누르지 않으면 같은 문장을 다시 들려 드립니다.")
    if not hard: t.skips.append({"a": a, "b": t.now(), "when": "join"})
    if not hard: t.guide("뜻은 장면에서 들은 효과음이 알려 줍니다. 신호음이 나면 말하세요. 그럼, " + J.get("start", J.get("go", "가게로") + " 들어갑니다."))

    def ask(p, asked=None, checked=True):
        """asked: 점원의 질문. 이어지는 네/아니요 효과음에 맞게 대답한다."""
        if p.get("hear"):          # 말을 듣고 장면을 떠올린 뒤 효과음으로 확인
            t.cue("understand", "어떤 장면일까요?"); t.ja(p["ja"], after=2.6)
            t.cue("answer", p["ko"], p["id"]); sfx(t, SFX[p["id"]], .4)
            check(t, p) if checked else t.ja(p["ja"], after=1); return
        t.cue("recall", p["ko"])
        if asked: t.ja(asked["ja"], after=.4)
        sfx(t, SFX[p["id"]], .3)
        if not asked: low(t, INJA, .2)
        t.turn(dur(p) * 1.4 + 2.2)
        t.cue("answer", p["ko"], p["id"])
        if checked: check(t, p)
        else: d = t.ja(p["ja"], after=.2); t.turn(d * 1.2 + .8)

    if hard:
        t.cue("guide", "어려운 말만 다시 해 봅시다"); low(t, AGAIN, 1)
        for p in ps:
            a = t.now(); t.mark(p["ko"]); ask(p); t.gap(.5)
            t.skips.append({"a": a, "b": t.now(), "when": p["id"]})
        t.cue("guide", "수고하셨습니다"); low(t, END, 1)
        return t

    t.mark(J.get("first", place + " 앞")); t.cue("listen", going); sfx(t, enter, .8)
    for i, p in enumerate(ps):
        t.mark(p["ko"]); t.cue("listen", p["ko"], p["id"])
        low(t, LISTEN); sfx(t, SFX[p["id"]]); t.ja(p["ja"], after=.8); t.ja(p["ja"], slow=True, after=.8)
        sfx(t, SFX[p["id"]]); t.ja(p["ja"], after=1)
        t.cue("repeat", p["ko"], p["id"]); low(t, SPEAK, .4)
        d = t.ja(p["ja"], slow=True, after=.2); t.turn(d * 1.2 + 1)
        low(t, AGAIN, .4); check(t, p)
        for q in [ps[j] for j in (i - 1, i - 3) if j >= 0]: ask(q, checked=False)
        ask(p)
    t.mark("묻고 대답하기")
    for a, b in J["pairs"]: ask(P[b], P[a] if a else None)
    for n, talk in enumerate(J["talks"]):
        t.mark(f"실전 대화 {n + 1}"); t.cue("listen", going); sfx(t, enter, .8)
        for kind, k in talk:
            if kind == "sfx": sfx(t, k, .6); continue
            p = P[k]
            if kind == "hear": t.cue("understand", J.get("other", "점원") + "의 말을 들어 보세요"); t.ja(p["ja"], after=.5); continue
            t.cue("recall", p["ko"])
            if k in SFX: sfx(t, SFX[k], .3)
            t.turn(dur(p) * 1.4 + 2.2); t.cue("answer", p["ko"], p["id"]); t.ja(p["ja"], after=1.2)
        sfx(t, enter, .8)
    t.mark("마지막으로 한 번 더")   # 참여 모드에서는 누르지 못한 문장만 나온다
    for p in ps:
        a = t.now(); t.cue("listen", p["ko"], p["id"]); low(t, AGAIN, .4); sfx(t, SFX[p["id"]], .3); check(t, p)
        t.skips.append({"a": a, "b": t.now(), "when": p["id"]})
    t.cue("guide", "수고하셨습니다"); low(t, END, 1)
    return t

def mp3(samples, name, pans=()):
    ch = 1
    if pans:
        st = array.array("h", bytes(4 * len(samples))); st[0::2] = samples; st[1::2] = samples; ch = 2
        for a, b, side in pans: st[2 * a + 1 - side:2 * b:2] = array.array("h", bytes(2 * (b - a)))
        samples = st
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", str(ch), "-i", "-",
                    "-b:a", "96k", str(OUT / name)], input=samples.tobytes(), check=True)

def main():
    Ls = json.loads((ROOT / "content/lessons.json").read_text())
    P = {p["id"]: p for L in Ls for p in L["phrases"]}
    out = []
    for i, L in enumerate(Ls):
        tracks = {}
        ts = [("learn", learn(L, Ls[i - 1] if i else None, P)), ("review", review(L, P))]
        if "ja" in L: ts += [("ja", ja_track(L, P)), ("hard", ja_track(L, P, hard=True))]
        for kind, t in ts:
            f = f"{L['id']}-{kind}.mp3"; mp3(t.a, f, t.pans)
            # 내용이 바뀌면 주소도 바뀌어 휴대폰에 저장된 옛 음성을 대신한다
            v = "?v=" + hashlib.sha1((OUT / f).read_bytes()).hexdigest()[:8]
            tracks[kind] = {"src": f"audio/{f}{v}", "duration": t.now(), "cues": t.cues, "marks": t.marks}
            if t.checks: tracks[kind].update(checks=t.checks, skips=t.skips, guides=t.guides)
            print(f"{f}: {t.now() / 60:.1f}분")
        with ThreadPoolExecutor(6) as ex: list(ex.map(lambda p: mp3(amp(tts(voice(p), p["ja"], 165), .7), f"p-{p['id']}.mp3"), L["phrases"]))
        out.append({"id": L["id"], "title": L["title"], "scene": L["scene"], "tracks": tracks,
                    "phrases": [{k: p.get(k) for k in ("id", "ko", "read", "note", "hear")} for p in L["phrases"]]})
    (ROOT / "public/data.json").write_text(json.dumps(out, ensure_ascii=False))
if __name__ == "__main__": main()
