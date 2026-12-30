/* hosted phone version only */
const localDB=APP&&(()=>{const D=ls.g('db')||{},S=[],snap=p=>({id:p.split('/').pop(),exists:!!D[p],data:()=>D[p],metadata:{fromCache:false}}),mrg=(a,b)=>{for(const k in b)a[k]&&typeof a[k]=='object'&&!Array.isArray(a[k])&&typeof b[k]=='object'&&!Array.isArray(b[k])?mrg(a[k],b[k]):a[k]=b[k];return a},fire=()=>{ls.s('db',D);S.forEach(f=>f({docs:Object.keys(D).filter(k=>k.startsWith('reviews/')).map(snap)}))};
 return{doc:p=>({get:async()=>snap(p),set:async d=>{D[p]=structuredClone(d);fire()},update:async d=>{D[p]=mrg(structuredClone(D[p]),d);fire()}}),collection:()=>({onSnapshot:f=>{S.push(f);setTimeout(fire,0)}})}})();
const photoDB=APP&&(()=>{const o=()=>new Promise((y,n)=>{const r=indexedDB.open('voetpad',1);r.onupgradeneeded=()=>r.result.createObjectStore('ph');r.onsuccess=()=>y(r.result);r.onerror=()=>n(r.error)}),tx=async(m,f)=>{const d=await o();return new Promise((y,n)=>{const t=d.transaction('ph',m),r=f(t.objectStore('ph'));t.oncomplete=()=>y(r.result);t.onerror=()=>n(t.error)})};
 return{get:i=>tx('readonly',s=>s.get(i)),upload:async b=>{const id='f'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);await tx('readwrite',s=>s.put(b,id));return{id}},put:(b,id)=>tx('readwrite',s=>s.put(b,id))}})();
/* once: photos saved in the separate test version */
if(APP&&WORLD&&!ls.g('movedph')&&indexedDB.databases)indexedDB.databases().then(a=>{if(!a.some(d=>d.name==='voetpad-w'))return ls.s('movedph',1);const r=indexedDB.open('voetpad-w');r.onsuccess=()=>{const d=r.result;if(!d.objectStoreNames.contains('ph'))return;const c=d.transaction('ph').objectStore('ph').openCursor(),L=[];c.onsuccess=()=>{const q=c.result;if(q){L.push([q.value,q.key]);q.continue()}else Promise.all(L.map(x=>photoDB.put(...x))).then(()=>ls.s('movedph',1)).catch(()=>{})}}}).catch(()=>{});
function tiles(){
 ly.tile=L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',{maxZoom:17,maxNativeZoom:17,pane:'tiles',crossOrigin:true,attribution:'Map: © <a href="https://opentopomap.org">OpenTopoMap</a> (CC-BY-SA)'});
 let bad=0;ly.tile.on('tileload',()=>{if(!ly.live){ly.live=1;ly.sync?.();labels()}bad=0}).on('tileerror',()=>{if(++bad===8){if(ly.live){ly.live=0;ly.sync?.();labels()}say(navigator.onLine?'The detailed map is slow. Showing the overview map.':'Offline: showing the overview and any map parts you opened before')}});
}
function appStart(){
 $('tl').onclick=()=>{const on=map.hasLayer(ly.tile);on?map.removeLayer(ly.tile):map.addLayer(ly.tile);$('tl').ariaPressed=!on;fade();labels();say(on?'Light map, works offline':'OpenTopoMap with contour lines, needs signal')};
 /* live position: a blue dot, and the closest trails, campsites and picnic spots first */
 let w=null,dot,ring,was=null,last=null;const G=$('gps'),press=v=>G.ariaPressed=v,
 chips=()=>{for(const b of $('lay').children)b.ariaPressed=!!lay[b.dataset.k]},
 fit=()=>{const a=[...T.filter(pass),...SP.filter(s=>lay[SK[s.k]])].map(t=>[dist(...here,t.lat,t.lon),t]).sort((a,b)=>a[0]-b[0]).slice(0,8),r=Math.min(60,Math.max(1.5,a.at(-1)?.[0]||10));fitTo(L.latLng(here).toBounds(r*2000))},
 on=()=>{close=true;press(true);if(!was){was={...lay};Object.assign(lay,{h:1,r:1,c:1,...(WORLD?{o:1}:{}),t:1,p:1});chips()}wipe();if(tab!=='explore'||cur||spot)setTab('explore');fit();apply()},
 off=()=>{if(!close)return;close=false;press(false);if(was){Object.assign(lay,was);was=null;chips()}},
 stop=()=>{if(w!=null)navigator.geolocation.clearWatch(w);w=null;off();here=last=null;dot?.remove();ring?.remove();dot=ring=null},
 away=()=>{const e=$('kmh');if(e&&cur&&here)e.textContent=`${kmt(dist(...here,cur.lat,cur.lon))} from you in a straight line.`};
 self.nearOff=off;self.nearLay=(k,v)=>{if(was)was[k]=v}; // a layer chosen while Near me is on stays on afterwards
 const start=quiet=>{if(!navigator.geolocation){if(!quiet)say('This phone cannot share its position');return}if(!quiet)say('Finding you. Tap Allow if your phone asks.');G.classList.add('busy');let first=true;
  w=navigator.geolocation.watchPosition(p=>{const c=[p.coords.latitude,p.coords.longitude];here=c;G.classList.remove('busy');
   if(!dot){ring=L.circle(c,{radius:p.coords.accuracy,weight:1,color:'#1b5fb0',fillOpacity:.12,interactive:false}).addTo(map);dot=L.circleMarker(c,{radius:9,weight:3,color:'#fff',fillColor:'#1b6fe0',fillOpacity:1,interactive:false,pane:'pins'}).addTo(map)}
   dot.setLatLng(c);ring.setLatLng(c).setRadius(p.coords.accuracy);
   if(first){first=false;last=c;if(!cur&&!spot)on();else apply(1)}
   else if(dist(...last,...c)>.05){last=c;if(!cur&&!spot)inView(1)}
   away()},
   e=>{G.classList.remove('busy');if(e.code===1){stop();say('Location is off. Allow it for this site in your phone settings.')}else if(first){stop();say('No GPS signal yet. Try outside.')}},{enableHighAccuracy:true,maximumAge:5000,timeout:30000})};
 G.onclick=()=>{if(w==null)start();else if(!here)stop();else if(close){stop();apply()}else on()};
 map.on('dragstart',()=>{if(close){close=false;press(false)}});
 addEventListener('hashchange',()=>setTimeout(away,60));
 navigator.permissions?.query({name:'geolocation'}).then(r=>{if(r.state==='granted'&&!location.hash)start(true)}).catch(()=>{});
 addEventListener('offline',()=>say('No signal. The map and trails you opened still work.'));addEventListener('online',()=>say('Back online'));
 if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
}
async function extras(t){
 const j=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u);return r.json()},ok=()=>cur===t;
 j(`https://api.open-meteo.com/v1/forecast?latitude=${t.lat}&longitude=${t.lon}&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_gusts_10m_max&timezone=${WORLD?'auto':'Africa%2FJohannesburg'}&forecast_days=3`).then(d=>{if(!ok())return;d=d.daily;const W=c=>c<2?'Clear':c<4?'Cloudy':c<50?'Fog':c<70?'Rain':c<80?'Snow':c<95?'Showers':'Storms';
  $('wx').innerHTML=`<h3>Weather</h3><div class="wx">${d.time.map((x,i)=>`<div>${i?new Date(x+'T12:00').toLocaleDateString('en-ZA',{weekday:'long'}):'Today'}<b>${Math.round(d.temperature_2m_max[i])}° ${W(d.weather_code[i])}</b>Low ${Math.round(d.temperature_2m_min[i])}°<br>Rain ${d.precipitation_probability_max[i]??0}%<br>Gusts ${Math.round(d.wind_gusts_10m_max[i])} km/h</div>`).join('')}</div>${d.weather_code.some(c=>c>=95)?note('warn','cloud','Thunderstorms forecast','<p>Stay off ridges and peaks, and start early.</p>'):''}<p class="mut">Forecast: Open-Meteo.</p>`}).catch(()=>{});
 if(t.pos==='map')j(`https://commons.wikimedia.org/w/api.php?action=query&generator=geosearch&ggscoord=${t.lat}|${t.lon}&ggsradius=2500&ggslimit=12&ggsnamespace=6&prop=imageinfo&iiprop=url|extmetadata|mime&iiurlheight=300&format=json&origin=*`).then(d=>{if(!ok())return;const p=Object.values(d.query?.pages||{}).filter(x=>/jpe?g/.test(x.imageinfo?.[0]?.mime)).slice(0,8);if(!p.length)return;const tx=h=>new DOMParser().parseFromString(h||'','text/html').body.textContent.trim();
  $('gal').innerHTML=`<h3>Photos taken nearby</h3><div class="ph">${p.map(x=>{const i=x.imageinfo[0],m=i.extmetadata||{};return`<a href="${esc(i.descriptionurl)}" target="_blank" rel="noopener"><img src="${esc(i.thumburl)}" alt="${esc(x.title.replace(/^File:|\.\w+$/g,''))}" loading="lazy" title="${esc(tx(m.Artist?.value)+', '+tx(m.LicenseShortName?.value))}"></a>`}).join('')}</div><p class="mut">Wikimedia Commons. Tap a photo for the photographer and licence.</p>`}).catch(()=>{});
 const l=LN.get(t.id);if(!t.h&&l){const g=l.reduce((a,b)=>b[1].length>a[1].length?b:a)[1],d=[0];for(let i=1;i<g.length;i++)d.push(d[i-1]+dist(...g[i-1],...g[i]));const D=d.at(-1);if(D<.8)return;const N=70,p=[];let k=0;for(let i=0;i<=N;i++){const x=D*i/N;while(k<d.length-2&&d[k+1]<x)k++;const w=(x-d[k])/Math.max(1e-9,d[k+1]-d[k]);p.push([g[k][0]+(g[k+1][0]-g[k][0])*w,g[k][1]+(g[k+1][1]-g[k][1])*w])}
  j(`https://api.open-meteo.com/v1/elevation?latitude=${p.map(q=>q[0].toFixed(5))}&longitude=${p.map(q=>q[1].toFixed(5))}`).then(r=>{if(!ok())return;const e=r.elevation.map(Math.round);let u=0,v=0,f=e[0];for(const x of e)if(x-f>8){u+=x-f;f=x}else if(f-x>8){v+=f-x;f=x}height({d:+D.toFixed(1),e,u:Math.round(u/10)*10,v:Math.round(v/10)*10,l:'Longest mapped section'})}).catch(()=>{})}
}
