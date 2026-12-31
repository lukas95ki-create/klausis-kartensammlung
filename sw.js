// Hält App und Kartenlisten auf dem Gerät vor, damit die App auch ohne Netz startet.
// Online gilt immer der neueste Stand, auch bei der täglichen Preisdatei. Kartenbilder verwaltet der Browser selbst.
const CACHE = 'sammlung-v1';
const SHELL = ['./', 'manifest.webmanifest', 'icon-192.png', 'text.woff2', 'scan.js', 'katalog/logos.js', 'katalog/gengar.js'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !(e.request.url.startsWith(self.registration.scope) || e.request.url.endsWith('/preise/preise.json'))) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put(e.request, copy))); }
    return r;
  }).catch(async () => (await caches.match(e.request, { ignoreSearch: true })) || Response.error()));
});
