const CACHE='luminar-shell-d0f6a1c6f246a43e';
const FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(FILES))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('luminar-shell-')&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',event=>{const url=new URL(event.request.url);if(event.request.method!=='GET'||url.origin!==self.location.origin||!url.pathname.startsWith(new URL(self.registration.scope).pathname))return;if(event.request.mode==='navigate'){event.respondWith(caches.open(CACHE).then(async c=>await c.match('./index.html')||fetch(event.request)));return;}event.respondWith(caches.match(event.request).then(r=>r||fetch(event.request)));});
