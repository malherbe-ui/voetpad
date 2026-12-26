// The test version moved to the main address. This worker removes itself.
addEventListener('install',()=>skipWaiting());
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('voetpad-world-')).map(x=>caches.delete(x)))).then(()=>registration.unregister())));
