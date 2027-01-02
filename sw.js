// 오프라인 실행용 서비스 워커.
// 화면/코드: 인터넷 우선(새 배포가 바로 보임), 안 되면 저장본.
// 이미지/글꼴: 저장본 우선, 뒤에서 조용히 갱신(다음 실행 때 반영).
// 같은 주소(github.io)의 다른 앱 저장소를 건드리지 않도록 이름은 항상 PREFIX로 시작.
const PREFIX = 'hexa-aether-';
const CACHE = PREFIX + 'v22';
const CORE = ['./', './tailwind.css', './manifest.json', './icons/icon-180.png', './icons/icon-192.png'];
const FONT_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(CORE.map(u => new Request(u, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// 게임이 보낸 이미지 목록을 저장(첫 방문 때 이미 받은 그림도 오프라인에서 쓰도록)
self.addEventListener('message', e => {
  if (!e.data || e.data.type !== 'cache-assets') return;
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(e.data.urls.map(async u => {
    if (!(await c.match(u))) await c.add(u).catch(() => {});
  }))));
});

async function save(key, res) {
  if (res.ok || res.type === 'opaque') await (await caches.open(CACHE)).put(key, res.clone());
  return res;
}

async function networkFirst(req, key) {
  const net = fetch(req.url, { cache: 'no-cache' }).then(r => save(key, r));
  const slow = new Promise(r => setTimeout(r, 4000));
  const hit = () => caches.open(CACHE).then(c => c.match(key));
  try {
    return (await Promise.race([net, slow])) || (await hit()) || (await net);
  } catch (err) {
    const h = await hit();
    if (h) return h;
    throw err;
  }
}

async function cacheFirst(e) {
  const hit = await (await caches.open(CACHE)).match(e.request);
  const net = fetch(e.request).then(r => save(e.request, r));
  if (!hit) return net;
  e.waitUntil(net.catch(() => {}));
  return hit;
}

self.addEventListener('fetch', e => {
  const { request } = e;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (FONT_HOSTS.includes(url.hostname)) return e.respondWith(cacheFirst(e));
  if (url.origin !== location.origin) return;
  if (request.mode === 'navigate' && url.pathname.includes('/play/')) return e.respondWith(fetch(request.url, { cache: 'no-cache' }).catch(() => fetch(request))); // 1부 미리보기: 저장하지 않고 늘 새로 확인
  if (request.mode === 'navigate') return e.respondWith(networkFirst(request, './'));
  if (url.pathname.includes('/assets/') || url.pathname.includes('/icons/')) return e.respondWith(cacheFirst(e));
  e.respondWith(networkFirst(request, request.url));
});
