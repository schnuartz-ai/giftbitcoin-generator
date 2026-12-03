/* ClavaStack gift voucher generator – offline cache.
 * Only static app assets are cached. Never user input, never API responses.
 */
const CACHE = "gift-voucher-offline-v1";
const PAGE = "/de/bitcoin-lightning-verschenken/generator";
const ASSET = "/giftbitcoin-generator/";

const CORE = [
  PAGE,
  "/css/style.css",
  "/js/main.js",
  `${ASSET}bitcoin.png`,
  `${ASSET}geburtstag.png`,
  `${ASSET}weihnachten.png`,
  `${ASSET}en/bitcoin.png`,
  `${ASSET}en/geburtstag.png`,
  `${ASSET}en/weihnachten.png`,
  `${ASSET}bitcoin-demo-qr.png`,
  `${ASSET}christmas-demo-qr.png`,
  `${ASSET}folded-voucher-bitcoin.png`,
  `${ASSET}folded-voucher-bitcoin-en.png`,
  `${ASSET}folded-voucher-christmas.png`,
  `${ASSET}folded-voucher-christmas-en.png`,
  `${ASSET}folded-card-face.png`,
  `${ASSET}folded-preview.webp`,
  `${ASSET}uncle-jim-gift.png`,
  `${ASSET}sample-qr.png`,
];

const RUNTIME_PREFIXES = ["/_next/static/", ASSET, "/css/", "/js/", "/images/"];

function cacheable(url) {
  return (
    url.origin === self.location.origin &&
    !url.pathname.startsWith("/api/") &&
    !/\.mp4$/i.test(url.pathname)
  );
}

self.addEventListener("install", event => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE);
      // Cache one by one: a missing asset must not abort the whole install.
      await Promise.all(
        CORE.map(async url => {
          try {
            const response = await fetch(url, { cache: "reload", credentials: "same-origin" });
            if (response.ok) await cache.put(url, response.clone());
          } catch {
            // Optional asset; keep installing.
          }
        })
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    (async () => {
      const names = await caches.keys();
      await Promise.all(
        names
          .filter(name => name.startsWith("gift-voucher-offline-") && name !== CACHE)
          .map(name => caches.delete(name))
      );
      await self.clients.claim();
    })()
  );
});

self.addEventListener("message", event => {
  const data = event.data;
  if (!data || data.type !== "PRIME") return;

  const port = event.ports && event.ports[0];
  const urls = Array.isArray(data.urls) ? data.urls : [];

  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE);
      let cached = 0;

      await Promise.all(
        urls.map(async value => {
          try {
            const url = new URL(value, self.location.origin);
            if (!cacheable(url)) return;
            const response = await fetch(url.href, {
              cache: "reload",
              credentials: "same-origin",
            });
            if (response.ok) {
              await cache.put(url.href, response.clone());
              cached++;
            }
          } catch {
            // Skip assets that are unavailable right now.
          }
        })
      );

      if (port) port.postMessage({ type: "PRIMED", cached, total: urls.length });
    })()
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith(
      (async () => {
        try {
          const response = await fetch(request);
          if (response.ok && response.type === "basic" && !response.redirected) {
            const cache = await caches.open(CACHE);
            await cache.put(request, response.clone());
          }
          return response;
        } catch {
          const cache = await caches.open(CACHE);
          const cached =
            (await cache.match(request, { ignoreSearch: true })) ||
            (await cache.match(PAGE));
          if (cached) return cached;
          return new Response("Offline", {
            status: 503,
            headers: { "Content-Type": "text/plain; charset=utf-8" },
          });
        }
      })()
    );
    return;
  }

  if (RUNTIME_PREFIXES.some(prefix => url.pathname.startsWith(prefix))) {
    event.respondWith(
      (async () => {
        const cache = await caches.open(CACHE);
        const cached = await cache.match(request);
        if (cached) return cached;
        const response = await fetch(request);
        if (response.ok && response.type === "basic") {
          await cache.put(request, response.clone());
        }
        return response;
      })()
    );
  }
});
