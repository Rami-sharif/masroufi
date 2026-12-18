const name='masroufi-1'
self.oninstall=e=>e.waitUntil(caches.open(name).then(c=>c.addAll(['./','./app.webmanifest'])).then(()=>self.skipWaiting()))
self.onactivate=e=>e.waitUntil(self.clients.claim())
self.onfetch=e=>{
 const r=e.request
 if(r.method!=='GET'||!r.url.startsWith(self.registration.scope))return
 const k=r.mode==='navigate'?new URL('./',self.registration.scope).href:r.url
 e.respondWith(caches.open(name).then(async c=>{
 try{const a=await fetch(r);if(a.ok)await c.put(k,a.clone());return a.ok?a:(await c.match(k)||a)}
 catch{return await c.match(k)||Response.error()}
 }))
}
