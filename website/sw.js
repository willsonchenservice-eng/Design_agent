// Service Worker for Design Gallery Cache
const CACHE_NAME = 'design-gallery-v2';
const CACHEABLE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.css', '.js'];

// 安装 Service Worker 时不预缓存，等待实际请求
self.addEventListener('install', (event) => {
    self.skipWaiting(); // 立即激活新 SW
});

// 激活时清理旧缓存
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.filter((name) => name !== CACHE_NAME).map((name) => caches.delete(name))
            );
        }).then(() => {
            return self.clients.claim(); // 立即控制所有客户端
        })
    );
});

// 拦截网络请求
self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url);

    // 只缓存本站的图片和静态资源
    if (url.origin !== location.origin) return;

    // 检查是否是我们想要缓存的类型
    const isCacheable = CACHEABLE_EXTENSIONS.some(ext => url.pathname.toLowerCase().endsWith(ext));

    if (isCacheable) {
        event.respondWith(
            caches.open(CACHE_NAME).then((cache) => {
                // 先检查缓存
                return cache.match(event.request).then((cachedResponse) => {
                    // 如果有缓存，直接返回缓存，同时后台更新
                    if (cachedResponse) {
                        fetch(event.request).then((response) => {
                            if (response.ok) {
                                cache.put(event.request, response.clone());
                            }
                        }).catch(() => {});
                        return cachedResponse;
                    }
                    // 没有缓存，先请求网络，然后缓存
                    return fetch(event.request).then((response) => {
                        if (!response.ok) return response;
                        cache.put(event.request, response.clone());
                        return response;
                    });
                });
            })
        );
    }
});
