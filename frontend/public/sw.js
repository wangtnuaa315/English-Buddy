// English Buddy Service Worker
// 局域网离线缓存策略：缓存 App Shell，API 请求直连

const CACHE_NAME = 'english-buddy-v1';

// 需要离线缓存的静态资源（App Shell）
const STATIC_ASSETS = [
  '/',
  '/index.html',
  '/manifest.json',
  '/icon-192x192.png',
  '/icon-512x512.png',
];

// ===== 安装阶段：预缓存静态资源 =====
self.addEventListener('install', (event) => {
  console.log('[SW] Installing...');
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      console.log('[SW] Pre-caching static assets');
      return cache.addAll(STATIC_ASSETS);
    })
  );
  self.skipWaiting();
});

// ===== 激活阶段：清理旧缓存 =====
self.addEventListener('activate', (event) => {
  console.log('[SW] Activating...');
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key !== CACHE_NAME)
          .map((key) => {
            console.log('[SW] Deleting old cache:', key);
            return caches.delete(key);
          })
      )
    )
  );
  self.clients.claim();
});

// ===== 请求拦截：网络优先策略 =====
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);

  // API 请求（后端接口）：直接走网络，不缓存
  if (url.pathname.startsWith('/api/')) {
    return;
  }

  // 音频文件（TTS）：直接走网络
  if (url.pathname.endsWith('.mp3')) {
    return;
  }

  // 静态资源：网络优先，离线时回退缓存
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        // 成功则更新缓存
        if (response.ok) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
        }
        return response;
      })
      .catch(() => {
        // 网络失败时从缓存读取
        return caches.match(event.request).then(
          (cached) => cached || caches.match('/index.html')
        );
      })
  );
});
