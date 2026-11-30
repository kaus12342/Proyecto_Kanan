/* Kanán — service worker.
   Estrategia:
   - Shell y estáticos: cache-first (carga instantánea, bajo consumo de datos).
   - Navegaciones y API: stale-while-revalidate (sirve lo guardado y actualiza
     en segundo plano cuando hay red).
   - Sin red y sin página guardada: se muestra /sin-conexion/.
   El contenido completo lo descarga la propia app en kanan-pages-v1. */

importScripts("/static/core/js/config.js");

const CONFIG = self.KANAN_CONFIG || {
  version: "kanan-v1",
  shellCache: "kanan-shell-v1",
  pagesCache: "kanan-pages-v1",
};

const SHELL_CACHE = CONFIG.shellCache;
const PAGES_CACHE = CONFIG.pagesCache;
const OFFLINE_URL = "/sin-conexion/";
const OFFLINE_HUB = "/offline/";

const SHELL_ASSETS = [
  "/",
  "/guias/",
  "/directorio/",
  OFFLINE_HUB,
  OFFLINE_URL,
  "/manifest.webmanifest",
  "/static/core/css/app.css",
  "/static/core/fonts/montserrat-latin.woff2",
  "/static/core/img/logo-mark.svg",
  "/static/core/js/config.js",
  "/static/core/js/app.js",
  "/static/core/img/favicon.svg",
  "/static/core/img/icon-192.png",
  "/static/core/img/icon-512.png",
  "/static/core/img/icon-maskable-512.png",
  "/static/core/img/apple-touch-icon.png",
];

const BYPASS_PREFIXES = ["/admin/", "/sw.js"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(SHELL_CACHE);
      // addAll falla completo si un recurso falla; guardamos uno por uno.
      await Promise.all(
        SHELL_ASSETS.map(async (url) => {
          try {
            const response = await fetch(url, { cache: "reload", credentials: "same-origin" });
            if (response && response.ok) await cache.put(url, response);
          } catch (error) {
            /* un recurso faltante no debe impedir la instalación */
          }
        })
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(
        keys
          .filter((key) => key.startsWith("kanan-") && key !== SHELL_CACHE && key !== PAGES_CACHE)
          .map((key) => caches.delete(key))
      );
      await self.clients.claim();
    })()
  );
});

async function staleWhileRevalidate(cacheName, request) {
  const cache = await caches.open(cacheName);
  const cached = await cache.match(request, { ignoreSearch: true });

  const network = fetch(request)
    .then(async (response) => {
      if (response && response.ok && response.type === "basic") {
        await cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => null);

  if (cached) {
    network.catch(() => {});
    return cached;
  }

  const fresh = await network;
  if (fresh) return fresh;

  return null;
}

async function handleNavigation(request) {
  const cache = await caches.open(PAGES_CACHE);
  const cached = await cache.match(request, { ignoreSearch: true });

  const network = fetch(request)
    .then(async (response) => {
      // 502/503/504 suelen venir de un proxy o de una red que se cayó:
      // es mejor mostrar el contenido guardado que una pantalla de error.
      if (response && [502, 503, 504].includes(response.status)) return null;
      if (response && response.ok) {
        await cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => null);

  if (cached) {
    network.catch(() => {});
    return cached;
  }

  const fresh = await network;
  if (fresh) return fresh;

  const shell = await caches.open(SHELL_CACHE);
  return (
    (await shell.match(OFFLINE_URL)) ||
    (await shell.match(OFFLINE_HUB)) ||
    (await cache.match("/")) ||
    new Response("<h1>Sin conexión</h1><p>Abre Kanán con internet una vez para guardar el contenido.</p>", {
      status: 503,
      headers: { "Content-Type": "text/html; charset=utf-8" },
    })
  );
}

async function handleStatic(request) {
  const cache = await caches.open(SHELL_CACHE);
  const cached = await cache.match(request);
  if (cached) return cached;

  try {
    const response = await fetch(request);
    if (response && response.ok) {
      try {
        await cache.put(request, response.clone());
      } catch (error) {
        /* una escritura fallida no debe romper la respuesta */
      }
    }
    return response;
  } catch (error) {
    return new Response("", { status: 504, statusText: "Sin conexión" });
  }
}

async function handleApi(request) {
  const cached = await staleWhileRevalidate(PAGES_CACHE, request);
  if (cached) return cached;

  try {
    return await fetch(request);
  } catch (error) {
    return new Response(
      JSON.stringify({ offline: true, guides: [] }),
      { status: 503, headers: { "Content-Type": "application/json" } }
    );
  }
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (BYPASS_PREFIXES.some((prefix) => url.pathname.startsWith(prefix))) return;

  if (request.mode === "navigate") {
    event.respondWith(handleNavigation(request));
    return;
  }

  if (url.pathname.startsWith("/api/")) {
    event.respondWith(handleApi(request));
    return;
  }

  if (url.pathname.startsWith("/static/") || url.pathname === "/manifest.webmanifest") {
    event.respondWith(handleStatic(request));
    return;
  }
});

/* Permite que la página pida una actualización inmediata tras una descarga. */
self.addEventListener("message", (event) => {
  if (event.data === "SKIP_WAITING") self.skipWaiting();
});
