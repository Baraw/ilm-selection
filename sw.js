// tools/build_pages.py aligne ce numéro sur celui des pages.
const VERSION='5.4';
const PREFIX='ri-selection-';
const CACHE=PREFIX+'v'+VERSION;
const BASE='/selection/';
const CDN='https://unpkg.com/';
const ICONS=CDN+'@material-design-icons/svg@0.14.15/round/';
const CORE=[BASE,BASE+'index.html',BASE+'assets/app.css?v='+VERSION,BASE+'assets/app.js?v='+VERSION,BASE+'data/data.js',BASE+'manifest.webmanifest',BASE+'assets/logo.svg',BASE+'assets/aim.webp'];
// Sans ces fichiers externes, l'interface ne démarre pas hors ligne. Une panne ou une lenteur du CDN ne bloque pas l'installation.
const EXTERNAL=[CDN+'mdui@2/mdui.css',CDN+'mdui@2/mdui.global.js',...['accessibility_new','account_tree','add_link','android','arrow_forward','auto_awesome','balance','chevron_right','close','code','collections_bookmark','construction','dark_mode','expand_less','expand_more','filter_list','folder','format_quote','grid_view','history_edu','home','language','light_mode','local_library','menu','menu_book','open_in_new','phone_iphone','picture_as_pdf','psychology','public','school','search','search_off','smart_toy','text_fields','translate','verified','view_headline','view_list'].map(n=>ICONS+n+'.svg')];
const open=()=>caches.open(CACHE);
const match=req=>open().then(c=>c.match(req));
const store=(req,res)=>{if(res.ok){const copy=res.clone();return open().then(c=>c.put(req,copy)).catch(()=>{})}};
const cacheFirst=(req,key=req)=>match(key).then(hit=>hit||fetch(req).then(res=>{store(key,res);return res}));
self.addEventListener('install',e=>e.waitUntil(open().then(c=>c.addAll(CORE)).then(()=>Promise.allSettled(EXTERNAL.map(u=>fetch(u,{mode:'cors',signal:AbortSignal.timeout(8000)}).then(res=>store(u,res))))).then(()=>self.skipWaiting())));
// Ne supprimer que les anciennes versions de Sélection : les autres sites de ilm.re partagent la même origine.
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const req=e.request;
  if(req.method!=='GET')return;
  const u=new URL(req.url);
  if(req.url.startsWith(CDN)){
    e.respondWith(cacheFirst(req,req.url));
    return;
  }
  if(u.origin!==self.location.origin)return;
  const isNav=req.mode==='navigate';
  const isApp=u.pathname.startsWith(BASE+'assets/')||u.pathname.startsWith(BASE+'data/')||u.pathname===BASE+'index.html';
  if(isNav||isApp){
    e.respondWith(fetch(req).then(res=>{store(req,res);return res}).catch(()=>match(req).then(hit=>hit||(isNav?match(BASE):undefined)).then(hit=>hit||Response.error())));
    return;
  }
  e.respondWith(cacheFirst(req));
});
