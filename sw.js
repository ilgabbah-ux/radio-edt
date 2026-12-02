// Radio EDT: nessuna cache, passa sempre dalla rete (così si aggiorna da sola all'apertura)
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',()=>{});
