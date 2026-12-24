/* Kesit ana sayfası service worker: önce ağ, ağ yoksa son kopya. Yalnız ana sayfanın kendi dosyalarını önbelleğe alır.
   Beş uygulamanın her birinin kendi service worker'ı vardır ve kapsamı daha dar olduğu için onlar geçerlidir; buraya yalnız
   uygulama henüz hiç açılmamışken istek düşer. Önbellek adresi ortaktır: yalnız kesit-ana-* adlı önbelleklere dokunulur. */
const CACHE = 'kesit-ana-v1';
const SAYFA = '/';
const CORE = [SAYFA, '/manifest.webmanifest', '/favicon.svg', '/icon-192.png', '/tasima.js', '/olcum-ders.js', '/en-tour.js', '/geri-bildirim.js', '/vendor/fonts.css',
  '/vendor/fonts/bricolage-grotesque-latin-wght-normal.woff2', '/vendor/fonts/bricolage-grotesque-latin-ext-wght-normal.woff2',
  '/vendor/fonts/ibm-plex-sans-latin-400-normal.woff2', '/vendor/fonts/ibm-plex-sans-latin-ext-400-normal.woff2',
  '/vendor/fonts/ibm-plex-sans-latin-600-normal.woff2', '/vendor/fonts/ibm-plex-sans-latin-ext-600-normal.woff2',
  '/kart/sql.webp', '/kart/powerbi.webp', '/kart/python.webp', '/kart/istatistik.webp', '/kart/excel.webp'];
const UYGULAMA = /^\/(sql|powerbi|python|istatistik|excel)\//;
const KAPALI = `<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Çevrimdışı · Kesit</title>
<body style="font:16px/1.6 system-ui,sans-serif;max-width:34rem;margin:15vh auto;padding:0 20px"><h1 style="font-size:1.5rem">Bu uygulama henüz bu cihazda yok</h1>
<p>İnternet yok. Bir uygulama, internet varken bir kez açıldıktan sonra çevrimdışı da çalışır.</p><p><a href="/">‹ Kesit</a></p></body></html>`;
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => Promise.allSettled(CORE.map(u => c.add(u))))); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('kesit-ana-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (UYGULAMA.test(u.pathname)) {
    if (r.mode !== 'navigate') return;
    /* Excel ve İstatistik docs/ altında çalışır; kökleri yalnız yönlendirir ve onların service worker'ının dışında kalır. */
    e.respondWith(fetch(r).catch(async () => /^\/(istatistik|excel)\/$/.test(u.pathname) && await caches.match(u.origin + u.pathname + 'docs/')
      ? Response.redirect(u.pathname + 'docs/', 302) : new Response(KAPALI, { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } })));
    return;
  }
  if (!CORE.includes(u.pathname)) return;
  e.respondWith(fetch(r).then(res => { if (res.ok && res.type === 'basic' && !res.redirected) { const k = res.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put(u.pathname, k)).catch(() => {})); } return res; })
    .catch(() => caches.open(CACHE).then(c => c.match(u.pathname)).then(m => m || Response.error())));
});
