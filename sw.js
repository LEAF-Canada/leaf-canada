// LEAF Canada app: keeps pages available offline, always prefers the latest version online.
const CACHE = "leaf-v4";
const CORE = ["./", "app/home/", "assets/site.css", "assets/logo.webp", "assets/icon-192.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const url = new URL(r.url);
  if (r.mode === "navigate") {
    // Pages: try the network first so updates show straight away; fall back to the saved copy offline.
    e.respondWith(fetch(r).then(res => { const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)); return res; })
      .catch(() => caches.match(r).then(m => m || caches.match("./"))));
    return;
  }
  if (url.origin === location.origin || url.hostname === "images.unsplash.com" || url.hostname.endsWith("gstatic.com") || url.hostname === "fonts.googleapis.com") {
    // Files and photos: use the saved copy, refresh it in the background.
    e.respondWith(caches.match(r).then(m => {
      const net = fetch(r).then(res => { if (res.ok || res.type === "opaque") { const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)); } return res; }).catch(() => m);
      return m || net;
    }));
  }
});
