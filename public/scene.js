// 규칙: 점원은 오른쪽, 나(붉은 옷)는 왼쪽. 말하는 사람 입가에 소리 물결. 글자는 쓰지 않는다.
const K = '#14342f', SW = `stroke="${K}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"`;
const an = (name, dur, delay, n = 1) => `class="a" style="animation-name:${name};animation-duration:${dur}s;animation-delay:${delay}s;animation-iteration-count:${n}"`;
const g = (x, y, s, attr = '') => `<g transform="translate(${x} ${y})"><g ${attr}>${s}</g></g>`;
const bag = `<path d="M-13-24v-14q0-7 6-7t6 7v14M5-24v-14q0-7 6-7t6 7v14" fill="none" ${SW}/><path d="M-22-25h44l4 45q0 5-5 5h-42q-5 0-5-5z" fill="#fff" ${SW}/><path d="M-10-10l-2 20M12-8l2 14" fill="none" stroke="#b9cbc3" stroke-width="3"/>`;
const onigiri = `<path d="M-4-17q4-5 8 0l15 25q3 7-5 7h-28q-8 0-5-7z" fill="#fff" ${SW}/><path d="M-8 2h16v13h-16z" fill="${K}"/>`;
const bottle = `<path d="M-5-30h10v8q7 4 7 12v28q0 4-4 4h-16q-4 0-4-4v-28q0-8 7-12z" fill="#8cc79a" ${SW}/><path d="M-12-4h24v13h-24z" fill="#fff" ${SW}/>`;
const bento = `<rect x="-28" y="-13" width="56" height="26" rx="5" fill="#33443f" ${SW}/><rect x="-23" y="-8" width="24" height="16" rx="3" fill="#fff"/><circle cx="-11" cy="0" r="4" fill="#d6452f"/><rect x="5" y="-8" width="18" height="7" rx="2" fill="#f0b74a"/><rect x="5" y="1" width="18" height="7" rx="2" fill="#8cc79a"/>`;
const steam = (d, n = 'infinite') => [-12, 0, 12].map((x, i) => `<path d="M${x}-18q-5-5 0-10t0-10" fill="none" stroke="#d6452f" stroke-width="3.5" stroke-linecap="round" ${an('steam', 1.3, d + i * .2, n)}/>`).join('');
const card = `<rect x="-17" y="-11" width="34" height="22" rx="3" fill="#4d7fc4" ${SW}/><path d="M-17-4h34" stroke="${K}" stroke-width="5"/>`;
const q = `<path d="M-6-8q0-8 7-8t7 7q0 5-7 8v5M1 11v.5" fill="none" stroke="#d6452f" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>`;
const yes = `<circle r="15" fill="none" stroke="#2f8f5b" stroke-width="6"/>`, no = `<path d="M-13-13l26 26M13-13l-26 26" stroke="#d6452f" stroke-width="6" stroke-linecap="round"/>`;
const arm = (d, c) => `<path d="${d}" fill="none" stroke="${K}" stroke-width="21" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${c}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>`;
const hand = (x, y) => `<circle cx="${x}" cy="${y}" r="9" fill="#f6cfa8" ${SW}/>`;
const CC = '#5f9e8f', MC = '#ef7a66';
const YOU = '#1f7a68', ME = '#d6452f';
const bubble = (side, s, d) => g(164, 52, `<path d="${side == 'c' ? 'M34 22l24 16l-8-28' : 'M-34 22l-24 20l8-32'}" fill="#fff" stroke="${side == 'c' ? YOU : ME}" stroke-width="4" stroke-linejoin="round"/><rect x="-54" y="-36" width="108" height="64" rx="18" fill="#fff" stroke="${side == 'c' ? YOU : ME}" stroke-width="4" stroke-linejoin="round"/><path d="${side == 'c' ? 'M33 24l16-14' : 'M-33 24l-16-14'}" stroke="#fff" stroke-width="8"/>${s}`, an('pop', .3, d));
const clerk = (front = '') => `<path d="M222 215v-68q0-28 36-28t36 28v68z" fill="${CC}" ${SW}/><path d="M240 122v93h36v-93" fill="#f7f4ea" ${SW}/>
<g><circle cx="258" cy="90" r="28" fill="#f6cfa8" ${SW}/><path d="M229 88q-2-32 29-32t30 34q-8-2-12-14q-20 8-47 12z" fill="${K}"/><circle cx="243" cy="94" r="3" fill="${K}"/><circle cx="261" cy="94" r="3" fill="${K}"/><ellipse class="mouth c" cx="251" cy="106" rx="5" ry="3" fill="#a33"/></g>
<path class="wave c" d="M220 98q-5 8 0 16M211 93q-8 13 0 26" fill="none" stroke="#1f7a68" stroke-width="4" stroke-linecap="round"/>${front}`;
const me = (head = '') => `<path d="M36 305v-108q0-32 40-32t40 32v108z" fill="${MC}" ${SW}/>
<g ${head}><circle cx="76" cy="134" r="30" fill="#f6cfa8" ${SW}/><path d="M107 128q0-31-31-31t-31 38q0 14 8 20q4-18 6-28q26 2 48 1z" fill="#6b4632"/><circle cx="82" cy="138" r="3" fill="${K}"/><circle cx="98" cy="138" r="3" fill="${K}"/><ellipse class="mouth m" cx="90" cy="150" rx="5" ry="3" fill="#a33"/></g>
<path class="wave m" d="M114 142q5 8 0 16M123 137q8 13 0 26" fill="none" stroke="#d6452f" stroke-width="4" stroke-linecap="round"/>`;
const room = `<rect width="360" height="300" fill="#dbe8e0"/><g fill="none" stroke="#b4cabf" stroke-width="4"><path d="M0 60h120M0 112h40M300 60h60"/></g><g fill="#c3d6cc"><rect x="10" y="32" width="16" height="26" rx="3"/><rect x="32" y="38" width="22" height="20" rx="3"/><rect x="62" y="30" width="14" height="28" rx="3"/><rect x="84" y="40" width="22" height="18" rx="3"/><rect x="312" y="34" width="18" height="24" rx="3"/><rect x="336" y="40" width="18" height="18" rx="3"/></g>`;
const counter = `<path d="M0 212h360v88H0z" fill="#e9c892"/><path d="M0 212h360" ${SW}/><path d="M0 230h360" stroke="#cfa566" stroke-width="3"/>`;
const holdBag = attr => `<g ${attr}>${arm('M230 145L204 158', CC)}<g ${an('wiggle', .5, .9, 2)}>${g(200, 190, bag)}</g>${hand(202, 152)}</g>`;
const goods = (a = '', b = '') => g(150, 217, onigiri, a) + g(182, 212, bottle, b);
const SC = [
 {id:'fukuro', who:'c', say:1.5, sfx:[['bag', .8]], end:6.5, svg: clerk(holdBag(an('rise', .6, .2))) + counter + goods() + bubble('c', g(-18, 6, `<g transform="scale(.72)">${bag}</g>`) + g(26, -2, q), 1.4) + me()},
 {id:'hai', who:'m', say:.9, sfx:[['yes', .2], ['bag', 3]], end:6.5, svg: clerk() + counter + g(150, 217, onigiri, an('tobag', .8, 2.8)) + g(182, 212, bottle, an('tobag2', .8, 3.5)) + g(210, 208, bag) + bubble('m', g(-22, 6, `<g transform="scale(.72)">${bag}</g>`) + g(26, -4, yes), .4) + me(an('nod', 1, .2))},
 {id:'iie', who:'m', say:.9, sfx:[['no', .2]], end:6.5, svg: clerk(holdBag(an('sink', .7, 3))) + counter + goods(an('tome', .7, 3.8), an('tome', .7, 3.8)) + bubble('m', g(-22, 6, `<g transform="scale(.72)">${bag}</g>`) + g(26, -4, no), .4) + me(an('shake', 1, .2)) + `<g ${an('wavehand', .9, .3, 3)}>${arm('M106 205L134 186', MC)}${hand(140, 180)}</g>`},
 {id:'atatame', who:'c', say:.9, sfx:[['microwave', 3.6]], end:7.5, svg: `<path d="M296 172h64" ${SW}/><rect x="298" y="120" width="56" height="50" rx="5" fill="#f7f4ea" ${SW}/><rect x="305" y="128" width="42" height="34" rx="3" fill="#41544f" ${SW}/><rect x="306" y="129" width="40" height="32" rx="2" fill="#41544f" ${an('heat', 1.75, 3.6)}/>` + clerk(arm('M230 148L210 178', CC) + hand(208, 184)) + counter + g(212, 203, bento, an('toheat', .8, 2.7)) + g(326, 128, steam(5.4, 2)) + bubble('c', g(-16, 10, `<g transform="scale(.8)">${bento}${steam(.8)}</g>`) + g(32, -2, q), .5) + me()},
 {id:'ikura', who:'m', say:.9, sfx:[['register', 3]], end:6.5, svg: clerk() + counter + `<path d="M284 212v-34h60v34z" fill="#f7f4ea" ${SW}/><rect x="290" y="150" width="48" height="26" rx="3" fill="${K}" ${SW}/><g ${an('pop', .25, 3)}><text x="314" y="169" text-anchor="middle" font-size="17" font-weight="700" fill="#ffd36b" font-family="system-ui">¥320</text></g>` + goods() + bubble('m', g(-20, -4, `<circle r="19" fill="#ffd36b" ${SW}/><path d="M-8-10l8 10l8-10M0 0v12M-7 2h14M-7 7h14" fill="none" ${SW}/>`) + g(26, -4, q), .5) + me() + `<g ${an('point', .7, .3, 2)}>${arm('M104 205L122 212', MC)}${hand(128, 214)}</g>`},
 {id:'card', who:'m', say:.9, sfx:[['card', 3.35]], end:6.5, svg: clerk() + counter + `<path d="M186 214l4-34h34l4 34z" fill="#41544f" ${SW}/><rect x="195" y="186" width="24" height="14" rx="2" fill="#8fa79f"/><rect x="195" y="186" width="24" height="14" rx="2" fill="#5fe08f" ${an('pop', .2, 3.4)}/>` + bubble('m', g(-20, -4, `<g transform="scale(1.15)">${card}</g>`) + g(28, -4, yes), .5) + me() + `<g ${an('tap', 1.6, 2.6)}>${arm('M104 208L126 200', MC)}${g(148, 192, card)}${hand(132, 197)}</g>`},
];
const $ = id => document.getElementById(id), voice = new Audio(), cache = {};
let i = 0, timers = [], P = {}, shown = false, started = false;
const sfx = k => (cache[k] ??= new Audio(`audio/sfx-${k}.mp3`));
const stop = () => { timers.forEach(clearTimeout); timers = []; voice.pause(); Object.values(cache).forEach(a => a.pause()); mouth(false) };
const mouth = on => $('view').classList.toggle('talk-' + SC[i].who, on) || $('view').classList.remove('talk-' + (SC[i].who == 'c' ? 'm' : 'c'));
const go = a => { a.currentTime = 0; a.play().catch(() => {}) };
const at = (s, f) => timers.push(setTimeout(f, s * 1000));
const speak = () => { voice.src = `audio/p-${SC[i].id}.mp3`; go(voice) };
voice.onplaying = () => mouth(true); voice.onended = voice.onpause = () => mouth(false);
function draw(idle) {
  const v = $('view'); v.className = idle ? 'idle' : '';
  v.innerHTML = `<svg viewBox="0 0 360 300" aria-hidden="true">${room}${SC[i].svg}</svg>`;
  const me = SC[i].who == 'm'; $('speaker').dataset.who = me ? 'me' : 'you'; $('who').textContent = me ? '나' : '상대';
  $('count').textContent = `${i + 1} / ${SC.length}`; meaning();
  $('prev').disabled = !i; $('next').textContent = i == SC.length - 1 ? '처음으로' : '다음';
}
function meaning() { $('mean').textContent = shown ? P[SC[i].id] || '' : ''; $('show').textContent = shown ? '뜻 숨기기' : '뜻 보기' }
function run() {
  stop(); const s = SC[i], intro = started ? 0 : 1.3;
  if (!started) { started = true; go(sfx('door')); $('play').textContent = '다시 보기' }
  at(intro, () => { draw(); s.sfx.forEach(([k, t]) => at(t, () => go(sfx(k)))); at(s.say, speak); at(s.end, speak) });
}
function move(n) { stop(); i = n; shown = false; run() }
$('play').onclick = $('view').onclick = run;
$('next').onclick = () => move((i + 1) % SC.length); $('prev').onclick = () => move(Math.max(0, i - 1));
$('show').onclick = () => { shown = !shown; meaning() };
$('voice').onclick = () => { stop(); speak() };
document.addEventListener('visibilitychange', () => document.hidden && stop());
fetch('data.json').then(r => r.json()).then(d => { for (const p of d.flatMap(l => l.phrases)) P[p.id] = p.ko; meaning() });
draw(true);
