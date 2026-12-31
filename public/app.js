const $ = id => document.getElementById(id), A = $('audio'), clip = new Audio();
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch { return d } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch {} };
let data = [], L, T, kind, url, token = 0, lastSave = 0, hangul = load('hangul', false), speed = load('speed', 1), mean = false;
// 참여 모드: 말할 틈에 누르면 다음으로, 안 누르면 두 번까지 반복
// 어려운 말: 끝까지 누르지 못했거나 그림 고르기에서 틀린 말. '어려운 말' 복습에서 바로 누르면 빠진다
const hardOf = l => { const h = load('hard', {}); return l.phrases.filter(p => h[p.id]).map(p => p.id) };
const isJa = () => kind == 'ja' || kind == 'hard';
let hardSet = new Set();
let join = load('join', true), cur = null, tries = 0, idle = 0, missed = new Set();
const PHASE = {guide:'안내', listen:'들어 보세요', repeat:'따라 말하세요', recall:'일본어로 말해 보세요', understand:'무슨 뜻일까요?', answer:'정답', check:'따라 말하세요'};
const SCENE = {l2: 'scene.html#l2', l3: 'scene.html#l3', l4: 'scene.html#l4', l5: 'scene.html#l5'}; // 움직이는 장면이 있는 레슨
const sceneLink = l => { const a = el('a', '장면 보기', 'scene'); a.href = SCENE[l.id]; return a };
const QUIZ = {l2: 'quiz.html#l2', l3: 'quiz.html#l3', l4: 'quiz.html#l4', l5: 'quiz.html#l5'};   // 소리 듣고 그림 고르기
const NAME = {learn:'레슨', review:'복습', ja:'일본어로', hard:'어려운 말'};
const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e };

function home() {
  const h = $('home'), done = load('done', {}), last = load('last', null); h.replaceChildren();
  h.append(el('h1', '귀로 배우는 여행 일본어'), el('p', '재생하고 화면을 끈 뒤, 신호음이 나면 소리 내어 말하세요.', 'dim'));
  // 이어 듣기 → 배운 레슨 복습 → 다음 새 레슨 순으로 추천
  let pick, text; const lastL = last && data.find(l => l.id === last.id), today = new Date().toDateString();
  const due = data.find(l => done[l.id + 'learn'] && done[l.id + 'learn'] !== today && !done[l.id + 'review']);
  const fresh = data.find(l => !done[l.id + 'learn']);
  if (lastL && last.t > 5) { pick = [lastL, last.kind, last.t]; text = `이어서 듣기: ${lastL.title} ${NAME[last.kind]}` }
  else if (due) { pick = [due, 'review', 0]; text = `오늘의 복습: ${due.title}` }
  else { pick = [fresh || data[0], fresh ? 'learn' : 'review', 0]; text = `시작하기: ${pick[0].title}` }
  const b = el('button', text, 'primary'); b.onclick = () => open(...pick); h.append(b);
  data.forEach((l, i) => {
    const s = el('section', '', 'lesson'), r = el('div', '', 'row');
    s.append(el('h2', `${i + 1}. ${l.title}`), el('p', l.phrases.filter(p => !p.hear).slice(0, 3).map(p => p.ko).join(' / '), 'dim'));
    for (const k of Object.keys(l.tracks)) {
      const hard = k == 'hard' && hardOf(l).length; if (k == 'hard' && !hard) continue;
      const x = el('button', hard ? `어려운 말 ${hard}개` : `${NAME[k]} ${Math.round(l.tracks[k].duration / 60)}분${done[l.id + k] ? ' ✓' : ''}`);
      // 일본어 진행은 한 번 마치면 한국어로 된 진행 말 설명을 건너뛴다
      x.onclick = () => open(l, k, k == 'ja' && data.some(d => done[d.id + k]) && (!join || load('joinHeard', false)) ? l.tracks[k].marks[1][0] : 0); r.append(x);
    }
    if (SCENE[l.id]) r.prepend(sceneLink(l));
    if (QUIZ[l.id]) { const a = el('a', '그림 고르기' + (done[l.id + 'quiz'] ? ' ✓' : ''), 'scene'); a.href = QUIZ[l.id]; r.append(a) }
    s.append(r); h.append(s);
  });
}

async function open(l, k, at) {
  const my = ++token; A.pause(); L = l; kind = k; T = l.tracks[k]; hardSet = new Set(hardOf(l));
  const only = k == 'hard';   // 어려운 말의 토막만 이어서 들려준다
  if (only) T = {...T, marks: T.marks.filter(m => T.skips.some(s => s.a == m[0] && hardSet.has(s.when)))};
  $('seek').hidden = $('times').hidden = $('save').hidden = only; mean = false; cur = null; tries = idle = 0; missed = new Set(); stray = 0; showMean(); showJoin(); $('pause').hidden = !joinOn(); $('pause').disabled = true; $('play').classList.remove('wait');
  $('home').hidden = true; $('player').hidden = false; scrollTo(0, 0);
  $('ptitle').textContent = `${l.title} ${NAME[k]}`; $('dur').textContent = fmt(T.duration); $('seek').max = T.duration;
  $('save').href = T.src; $('save').download = `일본어-${l.title}-${NAME[k]}.mp3`;
  $('err').hidden = true; $('play').disabled = true; $('play').textContent = '준비 중'; phrases(); draw(at);
  try {
    // 통째로 받아 두면 이동 중 통신이 끊겨도 끝까지 재생된다
    const r = await fetch(T.src); if (!r.ok) throw Error(r.status);
    const blob = await r.blob(); if (my !== token) return;
    if (url) URL.revokeObjectURL(url);
    A.src = url = URL.createObjectURL(blob); A.playbackRate = A.defaultPlaybackRate = speed;
    A.currentTime = at; $('play').disabled = false; session(); play();
  } catch { if (my === token) { fail('음성을 불러오지 못했습니다. 연결을 확인한 뒤 재생을 누르세요.'); A.removeAttribute('src') } }
}
function fail(m) { $('err').textContent = m; $('err').hidden = false; $('play').disabled = false; $('play').textContent = '재생' }
function play() {
  if (!A.getAttribute('src')) return open(L, kind, 0);
  clip.pause(); A.play().catch(() => { $('play').textContent = '재생' });
}
const joinOn = () => join && !!T?.checks;
const canNext = () => joinOn() && !!cur && !A.paused && A.currentTime < cur.k;
function press() {   // 문장이 나오는 중이나 말할 틈에 누르면 다음으로
  if (!canNext()) return false;
  const h = load('hard', {}); if (kind == 'hard' && !tries) { delete h[cur.p]; save('hard', h) }
  const k = cur.k; cur = null; idle = 0; stray = 0; go(k + .02); return true;
}
// 이어폰 한 번 누르기(기기에 따라 play 또는 pause로 들어온다).
// 참여 모드에서는 실수로 멈추지 않게, 때아닌 누르기는 1초쯤 간격으로 두 번일 때만 일시정지한다.
let stray = 0, pausedAt = 0;
function ear(cmd) {
  // 멈춘 뒤에도 pause를 보내는 이어폰이 있어, 1초가 지나면 어떤 신호든 다시 재생한다
  if (A.paused) { if (cmd == 'play' || performance.now() - pausedAt > 1000) play(); return }
  if (!joinOn()) { if (cmd == 'pause') A.pause(); return }
  if (press()) return;
  const now = performance.now(), gap = now - stray;
  if (stray && gap < 400) return;            // 빠른 연속 신호는 한 번으로 본다
  if (stray && gap < 2500) { stray = 0; A.pause() } else stray = now;
}
const toggle = () => { if (A.paused) play(); else if (joinOn()) press(); else A.pause() };
function tick() {
  if (!T?.checks || A.paused || A.seeking) return;
  const t = A.currentTime;
  // 건너뛸 토막이 이어지면 한 번에 넘는다 (사이사이 소리가 새지 않게)
  const skipped = s => s.when == 'join' ? !join : kind == 'hard' ? !hardSet.has(s.when) : join && !missed.has(s.when);
  const skipAt = x => T.skips.find(s => x >= s.a - .02 && x < s.b - .3 && skipped(s));
  let to = 0; for (let s = skipAt(t); s; s = skipAt(to)) to = s.b;
  if (to) return go(to);
  const c = T.checks.find(c => t >= c.s - .05 && t < c.k) || null;
  if (c !== cur) { cur = c; tries = 0 }
  if (!c) return;
  if (!join) { if (t >= c.g + c.auto) go(c.n); return }
  if (t < c.e) return;
  // 세 번 연달아 누르지 않으면 손을 못 쓰는 상황으로 보고 반복 없이 진행한다
  if (idle < 3 && tries < 2) { tries++; return go(c.s) }
  if (idle < 3) { missed.add(c.p); const h = load('hard', {}); h[c.p] = 1; save('hard', h) }
  idle++; go(c.n);
}
const label = () => {
  const on = joinOn();
  $('play').textContent = A.ended ? '다시 듣기' : A.paused ? '재생' : on ? '다음으로' : '일시정지';
  $('play').classList.toggle('wait', on && !A.paused && !canNext());   // 아직 누를 때가 아니면 흐리게
  $('pause').hidden = !on; $('pause').disabled = A.paused;
};
const at = (list, t) => list.findLastIndex(x => x[0] <= t + .05);
function draw(t) {
  const c = T.cues[Math.max(0, at(T.cues, t))], p = L && data.flatMap(l => l.phrases).find(p => p.id === c[3]);
  $('phase').textContent = c[1] == 'check' && join ? '두 번 따라 말하고 누르세요' : PHASE[c[1]]; const hide = isJa() && !mean && c[1] != 'guide';
  $('cue').textContent = hide ? '화면을 끄고 귀로 들어 보세요' : c[2]; $('cue').classList.toggle('quiet', hide);
  $('read').textContent = hangul && p ? p.read : '';
  // 뜻 보기: 남자 목소리(진행 말)가 나오는 동안 그 뜻을 배울 문장과 따로 보여 준다
  const v = mean && T.guides?.find(x => t >= x[0] - .05 && t < x[1]), sub = v && c[1] != 'guide';
  // 안내 상자는 진행 표시 줄과 같은 자리를 번갈아 쓴다 (빈자리를 남기지 않기 위해)
  $('voice').hidden = !sub; $('phase').hidden = !!sub; $('stage').classList.toggle('guide', c[1] == 'guide');
  $('voice').textContent = v ? `안내 목소리: ${v[2]}${hangul ? ` (${v[3]})` : ''}` : '';
  $('stage').classList.toggle('guiding', !!sub);
  $('seek').value = t; $('cur').textContent = fmt(t);
}
function go(t) { A.currentTime = Math.max(0, Math.min(t, T.duration - .1)); draw(A.currentTime) }
function step(d) {
  const i = at(T.marks, A.currentTime);
  // 구간 초반이면 이전 구간으로, 아니면 현재 구간 처음으로
  const j = d < 0 && A.currentTime - (T.marks[i]?.[0] ?? 0) > 4 ? i : i + d;
  if (T.marks[Math.max(0, j)]) go(T.marks[Math.max(0, j)][0]);
}
function phrases() {
  $('scene').replaceChildren(...(SCENE[L.id] ? [sceneLink(L)] : []));
  $('hangul').textContent = hangul ? '한글 발음 숨기기' : '한글 발음 보기';
  $('phrases').replaceChildren(...L.phrases.filter(p => kind != 'hard' || hardSet.has(p.id)).map(p => {
    const li = el('li'), b = el('button', p.ko); if (hangul) b.append(el('span', p.read));
    b.onclick = () => { A.pause(); clip.src = `audio/p-${p.id}.mp3?v=4`; clip.play().catch(() => fail('음성을 불러오지 못했습니다.')) };
    li.append(b); return li;
  }));
}
function session() {
  if (!('mediaSession' in navigator)) return; const m = navigator.mediaSession;
  m.metadata = new MediaMetadata({title: `${L.title} ${NAME[kind]}`, artist: '일본어', artwork: [{src: 'icon.svg', type: 'image/svg+xml', sizes: 'any'}]});
  for (const [k, f] of Object.entries({play: () => ear('play'), pause: () => ear('pause'), previoustrack: () => step(-1), 
    // 참여 모드에서는 두 번 누르기가 '다음으로'다. 박자가 어긋나도 구간을 건너뛰지 않는다
    nexttrack: () => press() || (joinOn() && !A.paused) || step(1),
    seekbackward: () => go(A.currentTime - 10), seekforward: () => go(A.currentTime + 10), seekto: e => go(e.seekTime)})) try { m.setActionHandler(k, f) } catch {}
}
const keep = () => { if (T && kind != 'hard' && A.getAttribute('src') && !A.ended) save('last', {id: L.id, kind, t: A.currentTime}) };
A.ontimeupdate = () => { tick(); draw(A.currentTime); if (!$('play').disabled) label(); if (Math.abs(A.currentTime - lastSave) > 5) { lastSave = A.currentTime; keep() } };
A.onplay = label;
A.onpause = () => { pausedAt = performance.now(); label(); keep() };
$('pause').onclick = () => A.pause();
A.onended = () => { const d = load('done', {}); d[L.id + kind] = new Date().toDateString(); save('done', d); if (kind != 'hard') save('last', null); if (joinOn()) save('joinHeard', true); label() };
$('play').onclick = toggle; $('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
$('seek').oninput = e => go(+e.target.value);
$('back').onclick = () => { token++; A.pause(); clip.pause(); $('player').hidden = true; $('home').hidden = false; home() };
const showSpeed = () => $('speed').textContent = `속도 ${speed.toFixed(1)}배`; showSpeed();
$('speed').onclick = () => { speed = {1: 1.2, 1.2: .8, .8: 1}[speed] || 1; A.playbackRate = A.defaultPlaybackRate = speed; save('speed', speed); showSpeed() };
$('mean').onclick = () => { mean = !mean; showMean(); draw(A.currentTime) };
const showJoin = () => { $('join').hidden = !T.checks; $('join').textContent = join ? '참여 모드 켜짐' : '참여 모드 꺼짐'; $('join').setAttribute('aria-pressed', join) };
$('join').onclick = () => { join = !join; save('join', join); idle = tries = 0; showJoin(); draw(A.currentTime); label() };
const showMean = () => { $('mean').hidden = !isJa(); $('mean').textContent = mean ? '뜻 숨기기' : '뜻 보기' };
$('hangul').onclick = () => { hangul = !hangul; save('hangul', hangul); phrases(); draw(A.currentTime) };
fetch('data.json').then(r => r.json()).then(d => { data = d; home() }).catch(() => $('home').append(el('p', '레슨을 불러오지 못했습니다. 새로고침해 주세요.')));
addEventListener('pageshow', e => { if (e.persisted && !$('home').hidden) home() });   // 그림 고르기에서 뒤로 왔을 때 개수 갱신
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
