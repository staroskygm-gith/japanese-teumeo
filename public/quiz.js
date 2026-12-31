// 일본어만 듣고 그림 고르기. 틀린 문장은 끝에 한 번 더 묻고 어려운 말로 기억한다.
const $ = id => document.getElementById(id), voice = new Audio(), cache = {};
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch { return d } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch {} };
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
document.title = SET.title + ' 그림 고르기';
let queue = [], n = 0, wrong = new Set(), timers = [], P = {}, state = 'ready';
const at = (s, f) => timers.push(setTimeout(f, s * 1000));
const go = a => { a.currentTime = 0; a.play().catch(() => {}) };
const sfx = k => (cache[k] ??= new Audio(`audio/sfx-${k}.mp3`));
const talk = (s, on) => $('view').classList.toggle('talk-' + s.who, on);
const stop = () => { timers.forEach(clearTimeout); timers = []; voice.pause(); Object.values(cache).forEach(a => a.pause()) };
const speak = id => { const u = `audio/p-${id}.mp3?v=4`; if (!voice.src.endsWith(u)) voice.src = u; go(voice) };
voice.onplaying = () => state == 'shown' && talk(queue[n].s, true);
voice.onended = voice.onpause = () => $('view').className = '';

function start() { queue = shuffle(SC).map(s => ({s})); n = 0; wrong = new Set(); ask() }
function ask() {
  stop(); state = 'ask'; const {s, retry} = queue[n];
  $('count').textContent = `${n + 1} / ${queue.length}`; $('msg').textContent = retry ? '한 번 더 들어 보세요.' : '어떤 장면일까요?';
  $('mean').textContent = ''; $('phrases').replaceChildren();
  $('view').hidden = true; $('main').hidden = true; $('show').hidden = true; $('again').hidden = false; $('grid').hidden = false;
  const picks = shuffle([s, ...shuffle(SC.filter(x => x != s)).slice(0, 3)]);
  $('grid').replaceChildren(...picks.map((x, i) => {
    const b = document.createElement('button'); b.innerHTML = picture(x); b.dataset.id = x.id;
    b.style.setProperty('--t', STILL[x.id] + 's'); b.setAttribute('aria-label', `그림 ${i + 1}`); b.onclick = () => answer(x == s); return b;
  }));
  at(.5, () => speak(s.id));
}
function answer(ok) {
  if (state != 'ask') return;
  stop(); state = 'shown'; const {s, retry} = queue[n];
  if (!ok) {
    wrong.add(s.id); const h = load('hard', {}); h[s.id] = 1; save('hard', h);
    if (!retry) queue.push({s, retry: true});
  }
  $('msg').textContent = ok ? '맞았어요!' : '이 장면이에요.';
  $('grid').hidden = true; $('view').hidden = false; $('view').innerHTML = picture(s);
  s.sfx.forEach(([k, t]) => at(t, () => go(sfx(k)))); at(s.say, () => speak(s.id));
  $('show').hidden = false; $('main').hidden = false; $('main').textContent = '다음';
  if (ok) at(s.end - .3, next);       // 맞으면 장면이 끝난 뒤 저절로 넘어간다
}
function next() { ++n < queue.length ? ask() : finish() }
function finish() {
  stop(); state = 'done'; const d = load('done', {}); d[LID + 'quiz'] = new Date().toDateString(); save('done', d);
  $('count').textContent = ''; $('mean').textContent = ''; $('grid').hidden = $('view').hidden = $('again').hidden = $('show').hidden = true;
  $('msg').textContent = wrong.size ? `${SC.length}개 중 ${SC.length - wrong.size}개를 바로 알아들었어요. 아래 말은 다시 들어 보세요.` : `${SC.length}개를 모두 알아들었어요!`;
  $('phrases').replaceChildren(...[...wrong].map(id => { const li = document.createElement('li'), b = document.createElement('button'); b.textContent = P[id] || '다시 듣기'; b.onclick = () => speak(id); li.append(b); return li }));
  $('main').hidden = false; $('main').textContent = '한 번 더 하기';
}
$('main').onclick = () => state == 'shown' ? next() : start();
$('again').onclick = () => { if (state == 'shown') { timers.forEach(clearTimeout); timers = [] } speak(queue[n].s.id) };
$('show').onclick = () => { timers.forEach(clearTimeout); timers = []; $('mean').textContent = P[queue[n].s.id] || '' };  // 뜻을 볼 때는 저절로 넘어가지 않는다
document.addEventListener('visibilitychange', () => document.hidden && stop());
fetch('data.json').then(r => r.json()).then(d => { for (const p of d.flatMap(l => l.phrases)) P[p.id] = p.ko });
