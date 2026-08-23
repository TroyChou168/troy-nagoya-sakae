const CACHE_NAME = "sakae-guide-20260823-1";
const PRECACHE = [
  "./",
  "./index.html",
  "./style.css?v=20260823-1",
  "./app.js?v=20260823-1",
  "./manifest.webmanifest",
  "./assets/sakae-map.svg",
  "./assets/icon-192.png",
  "./assets/icon-512.png",
  "./data/facilities.json?v=20260823-1",
  "./data/stores.json?v=20260823-1"
];

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(PRECACHE)));
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

async function networkFirst(request, fallbackUrl) {
  const cache = await caches.open(CACHE_NAME);
  try {
    const response = await fetch(request);
    if (response.ok) cache.put(request, response.clone());
    return response;
  } catch (error) {
    return (await cache.match(request, {ignoreSearch: true})) || (fallbackUrl && await cache.match(fallbackUrl)) || Response.error();
  }
}

self.addEventListener("fetch", event => {
  const {request} = event;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith(networkFirst(request, "./index.html"));
    return;
  }
  if (url.pathname.includes("/data/")) {
    event.respondWith(networkFirst(request));
    return;
  }
  event.respondWith(
    caches.match(request, {ignoreSearch: true}).then(cached => cached || fetch(request).then(response => {
      if (response.ok) caches.open(CACHE_NAME).then(cache => cache.put(request, response.clone()));
      return response;
    }))
  );
});
