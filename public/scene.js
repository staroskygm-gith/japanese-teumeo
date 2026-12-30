const $ = id => document.getElementById(id), voice = new Audio(), cache = {};
let i = 0, timers = [], P = {}, shown = false, started = false;
const sfx = k => (cache[k] ??= new Audio(`audio/sfx-${k}.mp3`));
const stop = () => { timers.forEach(clearTimeout); timers = []; voice.pause(); Object.values(cache).forEach(a => a.pause()); mouth(false) };
const mouth = on => $('view').classList.toggle('talk-' + SC[i].who, on) || $('view').classList.remove('talk-' + (SC[i].who == 'c' ? 'm' : 'c'));
const go = a => { a.currentTime = 0; a.play().catch(() => {}) };
const at = (s, f) => timers.push(setTimeout(f, s * 1000));
const speak = () => { voice.src = `audio/p-${SC[i].id}.mp3?v=3`; go(voice) };
voice.onplaying = () => mouth(true); voice.onended = voice.onpause = () => mouth(false);
function draw(idle) {
  const v = $('view'); v.className = idle ? 'idle' : '';
  v.innerHTML = picture(SC[i]);
  $('count').textContent = `${i + 1} / ${SC.length}`; meaning();
  $('prev').disabled = !i; $('next').textContent = i == SC.length - 1 ? '처음으로' : '다음';
}
function meaning() { $('mean').textContent = shown ? P[SC[i].id] || '' : ''; $('show').textContent = shown ? '뜻 숨기기' : '뜻 보기' }
function run() {
  stop(); const s = SC[i], intro = started || !SET.enter ? 0 : 1.3;
  if (!started) { started = true; if (SET.enter) go(sfx(SET.enter)); $('play').textContent = '다시 보기' }
  at(intro, () => { draw(); s.sfx.forEach(([k, t]) => at(t, () => go(sfx(k)))); at(s.say, speak); at(s.end, speak) });
}
function move(n) { stop(); i = n; shown = false; run() }
$('play').onclick = $('view').onclick = run;
$('next').onclick = () => move((i + 1) % SC.length); $('prev').onclick = () => move(Math.max(0, i - 1));
$('show').onclick = () => { shown = !shown; meaning() };
$('voice').onclick = () => { stop(); speak() };
document.addEventListener('visibilitychange', () => document.hidden && stop());
fetch('data.json').then(r => r.json()).then(d => { for (const p of d.flatMap(l => l.phrases)) P[p.id] = p.ko; meaning() });
document.title = SET.title + ' 장면';
draw(true);
