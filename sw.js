/* sw.js — 探索大阪 PWA Service Worker */

const CACHE_VERSION = "v1";
const APP_SHELL_CACHE = `osaka-app-shell-${CACHE_VERSION}`;
const RUNTIME_CACHE = `osaka-runtime-${CACHE_VERSION}`;

// 需要在安裝階段預先快取的「應用程式殼層」檔案（同源檔案）
const APP_SHELL_FILES = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icons/icon-72.png",
  "./icons/icon-96.png",
  "./icons/icon-128.png",
  "./icons/icon-144.png",
  "./icons/icon-152.png",
  "./icons/icon-192.png",
  "./icons/icon-384.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-192.png",
  "./icons/icon-maskable-512.png",
];

// ---- Install：預先快取 app shell ----
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(APP_SHELL_CACHE)
      .then((cache) => cache.addAll(APP_SHELL_FILES))
      .then(() => self.skipWaiting())
  );
});

// ---- Activate：清除舊版本快取 ----
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter(
              (key) => key !== APP_SHELL_CACHE && key !== RUNTIME_CACHE
            )
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

// ---- Fetch：依請求類型採用不同快取策略 ----
self.addEventListener("fetch", (event) => {
  const { request } = event;

  // 只處理 GET 請求，其餘（POST 等）直接放行
  if (request.method !== "GET") {
    return;
  }

  const url = new URL(request.url);
  const isSameOrigin = url.origin === self.location.origin;

  if (isSameOrigin) {
    // 同源檔案（HTML / manifest / icons）：Cache First，並於背景更新
    event.respondWith(cacheFirstWithRefresh(request));
  } else {
    // 跨網域資源（Tailwind CDN、Google Fonts、Unsplash 圖片等）：
    // Stale-While-Revalidate，離線時仍可顯示先前快取的內容
    event.respondWith(staleWhileRevalidate(request));
  }
});

// Cache First：先回傳快取，沒有快取才發網路請求，並更新快取
async function cacheFirstWithRefresh(request) {
  const cache = await caches.open(APP_SHELL_CACHE);
  const cached = await cache.match(request);

  const networkFetch = fetch(request)
    .then((response) => {
      if (response && response.status === 200) {
        cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => null);

  if (cached) {
    // 有快取先回應，網路請求在背景更新快取（不阻塞畫面）
    networkFetch;
    return cached;
  }

  const networkResponse = await networkFetch;
  if (networkResponse) {
    return networkResponse;
  }

  // 同源導覽請求離線時，回退到首頁快取
  if (request.mode === "navigate") {
    const fallback = await cache.match("./index.html");
    if (fallback) return fallback;
  }

  return new Response("離線中，且無可用快取資料。", {
    status: 503,
    statusText: "Service Unavailable",
  });
}

// Stale-While-Revalidate：立即回傳快取（若有），同時在背景更新
async function staleWhileRevalidate(request) {
  const cache = await caches.open(RUNTIME_CACHE);
  const cached = await cache.match(request);

  const networkFetch = fetch(request)
    .then((response) => {
      if (response && response.status === 200) {
        cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => null);

  return cached || (await networkFetch) || Response.error();
}
