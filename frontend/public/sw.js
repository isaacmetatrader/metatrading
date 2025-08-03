// Trading Robot PWA Service Worker v2.0
const CACHE_NAME = 'trading-robot-v2.0';
const STATIC_CACHE = 'trading-robot-static-v2.0';
const API_CACHE = 'trading-robot-api-v2.0';

// Archivos estáticos para cachear
const STATIC_FILES = [
  '/',
  '/static/js/bundle.js',
  '/static/css/main.css',
  '/manifest.json',
  '/icons/icon-192x192.png',
  '/icons/icon-512x512.png'
];

// URLs de API que se pueden cachear temporalmente
const API_URLS = [
  '/api/status',
  '/api/account',
  '/api/leverage/settings'
];

// Instalar Service Worker
self.addEventListener('install', (event) => {
  console.log('🚀 Trading Robot SW: Installing...');
  
  event.waitUntil(
    Promise.all([
      // Cache archivos estáticos
      caches.open(STATIC_CACHE).then((cache) => {
        console.log('💾 Caching static files');
        return cache.addAll(STATIC_FILES.filter(url => url)); // Filter out any undefined URLs
      }),
      
      // Cache inicial de API (opcional)
      caches.open(API_CACHE).then((cache) => {
        console.log('📡 Preparing API cache');
        return Promise.resolve(); // Don't pre-cache API calls
      })
    ]).then(() => {
      console.log('✅ Trading Robot SW: Installation complete');
      return self.skipWaiting(); // Activar inmediatamente
    })
  );
});

// Activar Service Worker
self.addEventListener('activate', (event) => {
  console.log('🔄 Trading Robot SW: Activating...');
  
  event.waitUntil(
    Promise.all([
      // Limpiar caches viejos
      caches.keys().then((cacheNames) => {
        return Promise.all(
          cacheNames.map((cacheName) => {
            if (cacheName !== STATIC_CACHE && cacheName !== API_CACHE) {
              console.log('🗑️ Deleting old cache:', cacheName);
              return caches.delete(cacheName);
            }
          })
        );
      }),
      
      // Tomar control inmediatamente
      self.clients.claim()
    ]).then(() => {
      console.log('✅ Trading Robot SW: Activation complete');
    })
  );
});

// Interceptar peticiones (Fetch Event)
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);
  
  // Solo manejar peticiones del mismo origen
  if (url.origin !== location.origin) {
    return;
  }
  
  // Estrategia para archivos estáticos: Cache First
  if (request.destination === 'script' || 
      request.destination === 'style' || 
      request.destination === 'image' ||
      request.url.includes('/static/')) {
    
    event.respondWith(
      caches.match(request).then((cachedResponse) => {
        if (cachedResponse) {
          return cachedResponse;
        }
        
        return fetch(request).then((response) => {
          // Solo cachear respuestas exitosas
          if (response.status === 200) {
            const responseClone = response.clone();
            caches.open(STATIC_CACHE).then((cache) => {
              cache.put(request, responseClone);
            });
          }
          return response;
        });
      })
    );
    return;
  }
  
  // Estrategia para API de trading: Network First (datos en tiempo real)
  if (request.url.includes('/api/')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          // Si la respuesta es exitosa, actualizamos cache para algunas APIs
          if (response.status === 200 && 
              (request.url.includes('/api/status') || 
               request.url.includes('/api/account') ||
               request.url.includes('/api/leverage/settings'))) {
            
            const responseClone = response.clone();
            caches.open(API_CACHE).then((cache) => {
              cache.put(request, responseClone);
            });
          }
          return response;
        })
        .catch(() => {
          // Si falla la red, intentar servir desde cache
          return caches.match(request).then((cachedResponse) => {
            if (cachedResponse) {
              console.log('📦 Serving from cache (offline):', request.url);
              return cachedResponse;
            }
            
            // Si no hay cache, retornar respuesta offline
            if (request.url.includes('/api/')) {
              return new Response(
                JSON.stringify({
                  error: 'No hay conexión a internet',
                  offline: true,
                  message: 'Datos en caché no disponibles. Verifica tu conexión.'
                }),
                {
                  status: 503,
                  statusText: 'Service Unavailable',
                  headers: { 'Content-Type': 'application/json' }
                }
              );
            }
            
            // Para HTML, mostrar página offline
            return caches.match('/').then((offlinePage) => {
              return offlinePage || new Response(
                '<h1>⚠️ Sin Conexión</h1><p>El Trading Robot necesita conexión a internet.</p>',
                { headers: { 'Content-Type': 'text/html' } }
              );
            });
          });
        })
    );
    return;
  }
  
  // Para todo lo demás: Network First con fallback a cache
  event.respondWith(
    fetch(request).catch(() => {
      return caches.match(request);
    })
  );
});

// Manejo de notificaciones push
self.addEventListener('push', (event) => {
  console.log('🔔 Push notification received');
  
  if (event.data) {
    const data = event.data.json();
    const options = {
      body: data.body || 'Alerta del Trading Robot',
      icon: '/icons/icon-192x192.png',
      badge: '/icons/icon-72x72.png',
      vibrate: [200, 100, 200],
      data: data,
      actions: [
        {
          action: 'view',
          title: 'Ver Dashboard',
          icon: '/icons/icon-96x96.png'
        },
        {
          action: 'dismiss',
          title: 'Cerrar',
          icon: '/icons/icon-96x96.png'
        }
      ],
      tag: 'trading-alert',
      renotify: true,
      requireInteraction: data.critical || false
    };
    
    event.waitUntil(
      self.registration.showNotification(
        data.title || '🤖 Trading Robot Alert',
        options
      )
    );
  }
});

// Manejo de clicks en notificaciones
self.addEventListener('notificationclick', (event) => {
  console.log('🔔 Notification clicked');
  
  event.notification.close();
  
  if (event.action === 'view' || !event.action) {
    // Abrir o enfocar la aplicación
    event.waitUntil(
      clients.matchAll({ type: 'window' }).then((clientList) => {
        // Si ya hay una ventana abierta, enfocarla
        for (const client of clientList) {
          if (client.url.includes(location.origin) && 'focus' in client) {
            return client.focus();
          }
        }
        
        // Si no hay ventana abierta, abrir una nueva
        if (clients.openWindow) {
          return clients.openWindow('/');
        }
      })
    );
  }
});

// Sincronización en background
self.addEventListener('sync', (event) => {
  console.log('🔄 Background sync triggered:', event.tag);
  
  if (event.tag === 'trading-data-sync') {
    event.waitUntil(
      // Sincronizar datos críticos cuando se recupere la conexión
      fetch('/api/status')
        .then(response => response.json())
        .then(data => {
          console.log('✅ Background sync completed');
        })
        .catch(error => {
          console.error('❌ Background sync failed:', error);
        })
    );
  }
});

// Manejo de mensajes desde la aplicación
self.addEventListener('message', (event) => {
  console.log('📨 Message received:', event.data);
  
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
  
  if (event.data && event.data.type === 'CACHE_URLS') {
    const { urls } = event.data;
    event.waitUntil(
      caches.open(STATIC_CACHE).then((cache) => {
        return cache.addAll(urls);
      })
    );
  }
});

console.log('🤖 Trading Robot Service Worker v2.0 loaded successfully');