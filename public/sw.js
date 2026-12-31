// 내용 버전: 2026-12-31 호텔 (음성이나 화면을 바꾸면 이 줄도 바꿔야 휴대폰이 새로 저장한다)
// 온라인이면 최신 파일, 오프라인이면 저장본. 설치 시 모든 레슨을 미리 저장한다.
const C = 'teumeo-v1', SHELL = ['./', 'app.js', 'style.css', 'data.json', 'icon.svg', 'manifest.webmanifest', 'scene.html', 'scene.css', 'scene.js', 'art.js', 'quiz.html', 'quiz.js'];
const SFX = ['door', 'bag', 'yes', 'no', 'microwave', 'register', 'card', 'bell', 'walk', 'pages', 'plates', 'pour', 'bill', 'star', 'train', 'flush', 'far', 'go', 'right', 'left', 'map', 'street', 'desk', 'notice', 'stamp', 'lift', 'wheels', 'keys', 'crowd', 'slide'].map(k => `audio/sfx-${k}.mp3`);
self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(C); await c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'})));
  const d = await (await c.match('data.json')).json();
  // 이미 저장한 음성은 다시 받지 않는다
  const audio = [...SFX, ...d.flatMap(l => [...Object.values(l.tracks).map(t => t.src), ...l.phrases.map(p => `audio/p-${p.id}.mp3?v=4`)])];
  const have = await Promise.all(audio.map(u => c.match(u)));
  await c.addAll(audio.filter((_, i) => !have[i]));
  // 바뀐 음성의 옛 버전을 지운다
  const keep = audio.map(u => new URL(u, location).href);
  for (const k of await c.keys()) if (k.url.includes('/audio/') && !keep.includes(k.url)) await c.delete(k);
  self.skipWaiting();
})()));
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.status === 200) { const k = r.clone(); e.waitUntil(caches.open(C).then(c => c.put(e.request, k))) } return r;
  }).catch(async () => (await caches.match(e.request)) || Response.error()));
});
