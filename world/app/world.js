/* all countries: country packs, world map, country picker */
const LL={},LS_={};let packs=0; // lists and line files already asked for
const box=c=>L.latLngBounds([c.box[0],c.box[1]],[c.box[2],c.box[3]]),cbox=y=>y==='za'?L.latLngBounds([[-34.9,16.4],[-22.1,32.9]]):box(CN[y]);
const wget=async f=>{const r=await fetch(f);if(!r.ok)throw Error(f);return r.json()};
async function worldStart(get){
 CI.push(...await get('data/index.json?v=6'));for(const c of CI)CN[c.cc]=c;
 const[t,p,...o]=await Promise.all([get('trails.json?v=6'),get('places.json'),...CI.filter(c=>c.cc!=='nz').map(c=>get(`data/${c.cc}.json?v=6`).catch(()=>null))]);
 T=t;CI.filter(c=>c.cc!=='nz').forEach((c,i)=>{if(o[i]){LL[c.cc]=Promise.resolve();T=T.concat(o[i].t);pend.push(o[i])}});
 return[T,p.concat(...o.map(x=>x?.pl||[]))];
}
const pend=[];
const CT={}; // who to phone: a list per country
function take(d){const y=(d.t?.[0]||d.s?.[0])?.cc;if(d.ct&&y){CT[y]=d.ct;}for(const x of d.s||[]){if(x.pl)x.pl=x.pl.replace(/^NG\/\d+ /,'');x.z=fold([x.n||(x.k==='p'?'picnic':'campsite'),x.pl,...(fg(x)?[x.ty,x.near,x.p,x.k==='f'?'fishing angling':'hunting',...(x.sp||[])]:[]),cn(x)].join(' '));SP.push(x)}for(const x of d.pk||[])PK.push(x)}
function lineIn(l){for(const x of l)LN.set(x.id,{raw:x});TH.clear()} // a line is unpacked when it is first needed
function redraw(){labels();if(cur){detail();pick(cur,false)}else apply(1);lines()}
/* the list of a country, once */
function list(y){
 if(y==='za'||LL[y])return LL[y];
 return LL[y]=wget(`data/${y}.json?v=6`).then(d=>{T=T.concat(d.t.map(z));PL.push(...d.pl);take(d);const h=location.hash;if(!cur&&!spot&&h.startsWith('#t-'))route();else if(!cur&&!spot)apply(1);else pins()}).catch(e=>{LL[y]=null;say('That country did not load. Check your signal.');throw e});
}
/* the drawn lines of a country, when you zoom in or open one of its trails */
function getLines(y){return LS_[y]=LS_[y]||wget(`data/${y}.lines.json?v=6`).then(l=>{lineIn(l);redraw()}).catch(()=>{LS_[y]=null})}
function loadLine(id){const t=T.find(x=>x.id===id);if(t?.ln&&!LN.has(id))getLines(t.cc).then(()=>{if(cur?.id===id&&LN.has(id))pick(cur)})}
function need(){if(!map||!CI.length)return;const b=map.getBounds(),q=map.getZoom();for(const c of CI){if(!b.intersects(box(c)))continue;if(q>=4.5)list(c.cc)?.catch?.(()=>{});if(q>=9.5)getLines(c.cc)}}
async function worldReady(){
 try{const[l,s,p]=await Promise.all(['lines.json','spots.json?v=6','peaks.json'].map(wget));lineIn(l);for(const x of s)x.z=fold(x.n||'picnic');SP=s;PK=p}catch{say('Some map layers did not load')}
 pend.forEach(take);pend.length=0;redraw();const h=location.hash.match(/^#t-(\w\w)-/);
 $('wc').onclick=countries;if(h&&CN[h[1]])loadLine(location.hash.slice(3));
/* New Zealand is by far the biggest list, so it loads when someone looks at it, searches, or saved a place there */
 const nz=()=>list('nz')?.catch?.(()=>{});if(h?.[1]==='nz'||[...Object.keys(mine.fav),...Object.keys(mine.done)].some(i=>i.startsWith('nz-')))nz();$('q').addEventListener('input',nz,{once:true});$('fb').addEventListener('click',nz,{once:true});
}
function countries(){
 const f=$('fd'),sh=()=>{f.hidden=true;f.innerHTML=''},w=(n,a,b)=>n?`${n.toLocaleString('en-ZA')} ${n===1?a:b}`:'',za=T.filter(t=>!t.cc);
 f.innerHTML=`<div class="fl" role="dialog" aria-label="Countries"><div class="fh"><h2>Countries</h2><button class="ib" id="fx" aria-label="Close">${ic('x')}</button></div><div class="bd">${CI.map(c=>{const k={...c.k};let ca=c.camps;if(c.cc==='za'){for(const t of za)k[kind(t)]=(k[kind(t)]||0)+1;ca=SP.filter(s=>!s.cc&&s.k==='c').length}
  return`<button class="near" data-y="${c.cc}"><b>${esc(c.n)}</b><small>${[w(k.h,'hike','hikes'),w(k.c,'cycle route','cycle routes'),w(k.o,'4x4 track','4x4 tracks'),w(ca,'campsite','campsites'),w(c.fish,'fishing place','fishing places'),w(c.hunt,'hunting place','hunting places')].filter(Boolean).join(', ')}</small></button>`}).join('')}
  <p class="mut" style="margin-top:16px">South Africa was checked by hand. The other countries come from public maps and, for New Zealand, the Department of Conservation. Few of those trails have safety notes yet.</p></div></div>`;f.hidden=false;
 for(const b of f.querySelectorAll('[data-y]'))b.onclick=()=>{const y=b.dataset.y;sh();wipe();self.nearOff?.();if(tab!=='explore'||cur||spot)setTab('explore');fitTo(cbox(y));Promise.resolve(list(y)).then(()=>apply()).catch(()=>{})};
 $('fx').onclick=sh;f.onclick=e=>{if(e.target===f)sh()};f.onkeydown=e=>{if(e.key==='Escape')sh()};$('fx').focus();
}
/* topographic world map in the same light style, drawn on the phone from OpenFreeMap tiles */
const script=u=>new Promise((y,n)=>{const s=document.createElement('script');s.src=u;s.onload=y;s.onerror=()=>n(Error(u));document.head.append(s)});
async function worldMap(){
 const plain=()=>{if(ly.gl||map.hasLayer(ly.tile))return;map.addLayer(ly.tile);$('tl')?.setAttribute('aria-pressed','true')};
 try{
  const c=document.createElement('canvas');if(!(c.getContext('webgl2')||c.getContext('webgl')))throw Error('webgl');
  const l=document.createElement('link');l.rel='stylesheet';l.href='gl/maplibre-gl.css';document.head.append(l);
  await script('gl/maplibre-gl.js');await Promise.all([script('gl/leaflet-maplibre-gl.js'),script('gl/contour.js')]);
  const D=new mlcontour.DemSource({url:'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',encoding:'terrarium',maxzoom:13,worker:true,cacheSize:60,timeoutMs:20000});D.setupMaplibre(maplibregl);
  const g=(L.maplibreGL||MaplibreGLLeaflet.maplibreGL)({style:style(D),pane:'world',interactive:false,padding:.12,attributionControl:{customAttribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> <a href="https://openfreemap.org">OpenFreeMap</a> © <a href="https://openmaptiles.org">OpenMapTiles</a>'},fadeDuration:0,maxTileCacheSize:60,pixelRatio:Math.min(devicePixelRatio||1,2),refreshExpiredTiles:false});
  let off=true;for(const k of['_update','_pinchZoom','_animateZoom']){const f=g[k];g[k]=function(...a){if(!off)return f.apply(this,a)}}g._throttledUpdate=L.Util.throttle(g._update,g.options.updateInterval||32,g);
  g.addTo(map);const pane=map.getPane('world');let ok=false,bad=false,ready_=false;const sync=()=>{const on=navigator.onLine&&!bad,sh=on&&!map.hasLayer(ly.tile);pane.style.display=sh?'':'none';if(sh&&off){off=false;g._update()}off=!sh;ly.gl=on?g:null;/* the simple map underneath is only drawn when it can be seen */const under=!(sh&&ready_||map.hasLayer(ly.tile)&&ly.live);under?map.hasLayer(ly.base)||map.addLayer(ly.base):map.hasLayer(ly.base)&&map.removeLayer(ly.base);pane.style.opacity=ready_||!under?1:0;labels()};
  sync();addEventListener('online',sync);addEventListener('offline',sync);map.on('layeradd layerremove',e=>{if(e.layer===ly.tile)sync()});
  const m=g.getMaplibreMap();ly.sync=sync;const idl=()=>{if(ok&&!ready_){ready_=true;m.off('idle',idl);sync()}};m.on('idle',idl);setTimeout(idl,8000);const lost=()=>{if(ok||bad)return;bad=true;sync();plain()};m.on('sourcedata',e=>{if(e.sourceId==='ofm'&&e.tile&&!ok){ok=true;if(bad){bad=false;map.removeLayer(ly.tile);sync()}}});
  m.on('error',e=>{if(!ok&&/openfreemap/.test(e.error?.message||e.error?.url||''))lost()});setTimeout(()=>navigator.onLine&&lost(),15000);
 }catch(e){console.warn('world map',e.message);plain()}
}
function style(D){
 const n=['coalesce',['get','name:en'],['get','name:latin'],['get','name']],s='ofm',f=(id,sl,flt,paint,x)=>({id,type:'fill',source:s,'source-layer':sl,...(flt?{filter:flt}:{}),paint,...x}),
 ln=(id,sl,flt,paint,x)=>({id,type:'line',source:s,'source-layer':sl,...(flt?{filter:flt}:{}),layout:{'line-cap':'round','line-join':'round'},paint,...x}),is=(k,...v)=>['match',['get',k],v,true,false],Z=(...a)=>['interpolate',['exponential',1.5],['zoom'],...a],
 tx=(id,sl,flt,layout,paint,x)=>({id,type:'symbol',source:s,'source-layer':sl,...(flt?{filter:flt}:{}),layout:{'text-field':n,'text-font':['Noto Sans Regular'],'text-max-width':8,...layout},paint:{'text-halo-color':'rgba(255,255,255,.9)','text-halo-width':1.3,...paint},...x}),
 road=(id,cls,col,cas,mz,w)=>[ln(id+'c','transportation',['all',is('class',...cls),['!=',['get','brunnel'],'tunnel']],{'line-color':cas,'line-width':Z(...w.map((v,i)=>i%2?v+1.4:v))},{minzoom:Math.max(mz,11)}),ln(id,'transportation',is('class',...cls),{'line-color':['step',['zoom'],cas,11,col],'line-width':Z(...w)},{minzoom:mz})];
 return{version:8,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',sources:{ofm:{type:'vector',url:'https://tiles.openfreemap.org/planet'},dem:{type:'raster-dem',encoding:'terrarium',tiles:[D.sharedDemProtocolUrl],maxzoom:13,tileSize:256},ct:{type:'vector',tiles:[D.contourProtocolUrl({thresholds:{11:[100,500],12:[50,250],13:[20,100],15:[10,50]},elevationKey:'ele',levelKey:'level',contourLayer:'contours'})],maxzoom:15}},layers:[
 {id:'bg',type:'background',paint:{'background-color':'#fdfdfb'}},
 f('lc','landcover',null,{'fill-color':['match',['get','class'],'wood','#dfecc9','grass','#edf3e1','sand','#f6efdc','wetland','#e3f0ee','ice','#ffffff','farmland','#f8f8f1','rock','#f1f0ec','#fdfdfb'],'fill-antialias':false}),
 f('lu','landuse',is('class','residential','suburb','neighbourhood','commercial','industrial','retail'),{'fill-color':'#e9e9e6'}),
 f('pk','park',null,{'fill-color':'#dcebc4','fill-opacity':.55}),
 {id:'hs',type:'hillshade',source:'dem',paint:{'hillshade-exaggeration':['interpolate',['linear'],['zoom'],4,.38,10,.32,14,.18],'hillshade-shadow-color':'#5d6b62','hillshade-highlight-color':'#ffffff','hillshade-accent-color':'#8b958c'}},
 ln('pl','park',null,{'line-color':'#a9c383','line-width':Z(6,.5,14,1.4)}),
 {id:'cm',type:'line',source:'ct','source-layer':'contours',minzoom:11,filter:['==',['get','level'],0],paint:{'line-color':'#b99b74','line-width':.5,'line-opacity':.55}},
 {id:'cM',type:'line',source:'ct','source-layer':'contours',minzoom:11,filter:['>',['get','level'],0],paint:{'line-color':'#a88455','line-width':1,'line-opacity':.65}},
 f('wa','water',['!=',['get','brunnel'],'tunnel'],{'fill-color':['match',['get','class'],'ocean','#cfe8f7','#bee3fb']}),
 ln('ww','waterway',null,{'line-color':'#86c5cf','line-width':Z(8,.5,12,1.1,16,3)},{minzoom:7}),
 ln('b4','boundary',['all',['==',['get','admin_level'],4],['!=',['get','maritime'],1]],{'line-color':'#a9a9a9','line-width':1,'line-dasharray':[4,3]},{minzoom:4}),
 ln('b2','boundary',['all',['==',['get','admin_level'],2],['!=',['get','maritime'],1]],{'line-color':'#7d7d7d','line-width':Z(3,.8,8,1.6),'line-dasharray':[6,2,1.5,2]}),
 ln('rl','transportation',is('class','rail'),{'line-color':'#a9a4a4','line-width':1,'line-dasharray':[5,3]},{minzoom:10}),
 ln('pa','transportation',is('class','path'),{'line-color':'#b98f5a','line-width':Z(12,.7,16,1.6),'line-dasharray':[2.5,2]},{minzoom:12.5}),
 ln('tr','transportation',is('class','track'),{'line-color':'#a98b62','line-width':Z(11,.6,16,2),'line-dasharray':[5,2]},{minzoom:11}),
 ...road('mi',['minor','service'],'#ffffff','#cdcdca',12,[12,.5,14,2,16,6]),...road('te',['tertiary'],'#ffffff','#c2c2bf',9,[9,.6,12,1.6,14,3.6,16,8]),...road('se',['secondary'],'#ffffff','#b7b9ba',8,[8,.6,12,2,14,4,16,9]),...road('pr',['primary'],'#f4f4f2','#a3a6a8',6,[6,.6,10,1.6,14,5,16,11]),...road('mo',['motorway','trunk'],'#dfe0e1','#8a8d90',5,[5,.8,10,2.2,14,6,16,13]),
 {id:'ctx',type:'symbol',source:'ct','source-layer':'contours',minzoom:12.5,filter:['>',['get','level'],0],layout:{'symbol-placement':'line','text-size':9.5,'text-field':['to-string',['get','ele']],'text-font':['Noto Sans Regular']},paint:{'text-color':'#96744a','text-halo-color':'rgba(255,255,255,.85)','text-halo-width':1.2}},
 tx('wn','waterway',null,{'symbol-placement':'line','text-size':11,'text-font':['Noto Sans Italic']},{'text-color':'#3f7f95'},{minzoom:11}),
 tx('wl','water_name',null,{'text-size':11.5,'text-font':['Noto Sans Italic']},{'text-color':'#3f7f95'}),
 tx('rn','transportation_name',null,{'symbol-placement':'line','text-size':10.5},{'text-color':'#5b5d5f'},{minzoom:13.5}),
 tx('pn','park',['==',['geometry-type'],'Point'],{'text-size':11,'text-font':['Noto Sans Italic']},{'text-color':'#4c7431'},{minzoom:8}),
 tx('pe','mountain_peak',['has','name'],{'text-size':10.5,'text-field':['concat','▲ ',n,['case',['has','ele'],['concat',' ',['to-string',['get','ele']],' m'],'']],'text-anchor':'left','text-offset':[0,0]},{'text-color':'#6d4f2c'},{minzoom:10}),
 tx('p4','place',is('class','village','hamlet','suburb'),{'text-size':Z(9,10,14,13)},{'text-color':'#4a4c4e'},{minzoom:9.5}),
 tx('p3','place',is('class','town'),{'text-size':Z(7,10.5,14,15)},{'text-color':'#2f3133'},{minzoom:7}),
 tx('p2','place',is('class','city'),{'text-size':Z(4,10.5,12,18),'text-font':['Noto Sans Bold']},{'text-color':'#222426'},{minzoom:4}),
 tx('p1','place',is('class','country'),{'text-size':Z(2,10,6,15),'text-font':['Noto Sans Bold'],'text-letter-spacing':.06},{'text-color':'#5a5c5e'},{maxzoom:7.5})]};
}
function worldSafety(){
 const m=map.getCenter(),here_=F.y||[...CI].sort((a,b)=>{const g=c=>{const q=cbox(c.cc);return q.contains(m)?0:dist(m.lat,m.lng,q.getCenter().lat,q.getCenter().lng)};return g(a)-g(b)})[0]?.cc,w=T.filter(t=>lvl(t)==='warn'&&(t.cc||'za')===here_).slice(0,40);
 $('pane').innerHTML=`<div class="pad"><h2>Safety</h2>
 ${note('warn','alert-triangle','Lion, elephant and buffalo country','<p>In parks and reserves with big game you may not walk without an armed ranger or guide. We left out paths inside those areas and hunting land. Do not follow other dashed lines on the map there.</p>')}
 ${note('care','deer','Hunting season','<p>Hunters use some of the same land as walkers. Ask the reserve or farm whether a hunt is on, stay on the marked trail, wear bright clothes and keep dogs on a lead. Switch on Hunting above the map to see the places we know of. Most private hunting farms are not on any public map.</p>')}
 <h3>Emergency numbers and local advice</h3>${CI.map(c=>`<details class="ct"${c.cc===here_?' open':''}><summary>${esc(c.n)}</summary><dl>${c.em.map(e=>`<dt>${esc(e[0])}</dt><dd><a href="tel:${e[1].replace(/ /g,'')}">${esc(e[1])}</a></dd>`).join('')}</dl>${c.adv.map(a=>`<p>${esc(a)}</p>`).join('')}<p class="mut">${link(c.src[1],c.src[0])}, checked ${esc(c.src[2])}.</p></details>`).join('')}
 ${w.length?`<h3>Safety alerts in ${esc(CN[here_].n)}</h3>${w.map(t=>`<button class="near" data-t="${esc(t.id)}"><b>${esc(t.n)}</b><small>${esc(where(t))}</small></button>`).join('')}`:''}
 <h3>Fishing and hunting rules</h3>${CI.map(c=>`<details class="ct"${c.cc===here_?' open':''}><summary>${esc(c.n)}</summary>${['f','g'].map(k=>`<h4>${K[k][0]}</h4>${rules(c.cc,k)}`).join('')}</details>`).join('')}
 <h3>On foot</h3><p>Hike in a group of at least four. Tell someone your route and when you will be back. Take water, a warm layer, a charged phone and a torch. Most of these places have no cellphone signal, so carry a paper map or a downloaded one. Turn back if the weather changes.</p>
 <h3>On 4x4 tracks</h3><p>Drive with a second vehicle in remote areas. Carry two spare tyres, a compressor, recovery gear, and fuel and water for a day more than you need. Never cross a river that runs strongly. If you get stuck, stay with the vehicle.</p>
 <h3>How notes are checked</h3><p>South African trails were checked against news, park notices and reviews in December 2026. In the other countries only the best-known trails and drives have a note so far. Each note shows its date and source. No note does not mean safe.</p></div>`;
 for(const b of $('pane').querySelectorAll('[data-t]'))b.onclick=()=>{tab='explore';for(const x of $('tabs').children)x.dataset.tab===tab?x.setAttribute('aria-current','page'):x.removeAttribute('aria-current');apply();go(b.dataset.t)};
}

/* fishing and hunting */
const MN=['January','February','March','April','May','June','July','August','September','October','November','December'],mlist=a=>{const n=a.map(m=>MN[m-1]);return n.length<3?n.join(' and '):n[0]+' to '+n.at(-1)};
function rules(cc,k){const r=CN[cc]?.fh?.[k];if(!r)return'';return`<ul class="ru">${r[0].map(x=>`<li>${esc(x)}</li>`).join('')}</ul><p class="mut">${r[1].length?`Sources: ${r[1].map(x=>link(x[1],x[0])).join(', ')}. `:''}Checked 25 December 2026. Rules and prices change, so confirm before you go.</p>${k==='g'&&CN[cc].more?`<p><b>More hunting farms</b><br>We do not have every farm yet. These lists have more: ${CN[cc].more.map(x=>link(x[1],x[0])).join(', ')}.</p>`:''}`}
function shutNote(s,k){const m=new Date().getMonth()+1,own=s.shut,c=CN[s.cc||'za']?.fh?.[k+'s'],a=own?.includes(m)?own:c?.includes(m)?c:null;return a?note('warn','calendar-off','Closed season now',`<p>${k==='f'?'Fishing':'Trophy hunting'} ${own?'here':'in '+esc(cn(s))} is closed ${a.length>2?'from':'in'} ${mlist(a)}.</p>`):''}
function placePage(s,k){
 show('det');if(!wide())setSnap('half');const cc=s.cc||'za',f=k==='f',doc=s.s==='DOC',km2=s.ha?s.ha/100:0,q=encodeURIComponent(s.n+' '+s.lat+','+s.lon);
 const nb=SP.filter(x=>x!==s&&(x.k===s.k||x.k==='c')&&Math.abs(x.lat-s.lat)<.3&&Math.abs(x.lon-s.lon)<.4).map(x=>[dist(s.lat,s.lon,x.lat,x.lon),x]).filter(x=>x[0]<25).sort((a,b)=>a[0]-b[0]),li=(h,a)=>a.length?`<h3>${h}</h3>${a.slice(0,4).map(([d,x])=>`<button class="near" data-sp="${SP.indexOf(x)}"><b>${esc(x.n)}</b><span>${d<1?'Under 1':Math.round(d)} km</span><small>${esc(x.ty||x.fa?.slice(0,4).join(', ')||'Facilities not recorded')}</small></button>`).join('')}`:'';
 const facts=[f&&['fish','Fish',s.sp?s.sp.join(', '):'Not recorded. Ask locally or at a tackle shop.'],!f&&s.ha&&['map-2','Size',km2>=10?Math.round(km2).toLocaleString('en-ZA')+' km²':km2>=1?km2.toFixed(1)+' km²':Math.max(1,Math.round(s.ha))+' ha'],s.near&&['map-pin','Closest town',s.near]].filter(Boolean);
 $('det').innerHTML=`<div class="hd"><button class="ib" id="bk" aria-label="Back to the list">${ic('arrow-left')}</button><div><h2>${esc(s.n)}</h2><p class="mut" style="margin:3px 0 0">${esc([s.ty,s.pl,cn(s)].filter(Boolean).join(', '))}</p></div></div><div class="pad" style="${kv(k)}">
 ${quick(s)}${shutNote(s,k)}${s.wild?note('warn','alert-triangle','Dangerous animals',`<p>Lion, elephant, buffalo, hippo or crocodile may live here. ${f?'Go with a local guide.':'Never walk here without the operator or an armed guide.'}</p>`):''}
 ${s.x?`<p style="margin-top:12px">${esc(s.x)}</p>`:''}${s.sr?`<p class="mut">${link(s.sr[1],s.sr[0])}</p>`:''}
 <ul class="fc">${facts.map(x=>`<li>${ic(x[0])}<span>${x[1]}<small>${esc(x[2])}</small></span></li>`).join('')}</ul>
 ${s.ex?.length?`<h3>${doc?'Conditions':'Good to know'}</h3><ul class="ru">${s.ex.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''}
 ${doc&&!f?note('no','info-circle','Check the official page first',`<p>${s.ty.startsWith('Open')?'You need the free open permit.':'You need a permit for this block, and it may be booked or drawn by ballot.'} Dates and limits change.${s.yr?` The department last updated this entry in ${esc(s.yr)}.`:''}</p>`):!s.top?note('no','info-circle','Not confirmed',`<p>${f?'Someone marked this place on the public map. We have not checked that anyone may fish here. Ask the owner first.':'This comes from the public map. We have not checked that it is open, or registered. Ask for the permit papers before you pay.'}</p>`):''}
 ${s.ap?`<p class="mut">The pin is a rough position near ${esc(s.near)}. Get directions from the farm.</p>`:s.wt?'<p class="mut">The pin marks the water, not a gate. Drive there searches for it by name.</p>':!f&&s.ha>200?`<p class="mut">The pin is in the middle of the area, not at the entrance.${doc?'':' Drive there searches for it by name.'}</p>`:''}${contact(s)}
 <h3>${f?'Licence and seasons':'Permits and seasons'}, ${esc(cn(s))}</h3>${rules(cc,k)}
 ${li('Camping nearby',nb.filter(x=>x[1].k==='c'))}${li(f?'More fishing nearby':'More hunting nearby',nb.filter(x=>x[1].k===s.k))}
 <p class="mut" style="margin-top:20px">${s.by?'Details: named by a Voetpad user, position from an official district map. Not checked yet.':s.top===2?`Details: the farm’s own page${s.sr?' or the official list above':''}, December 2026. We have not checked its permits.`:`Position: ${doc?'Department of Conservation Te Papa Atawhai, CC BY':'OpenStreetMap'}.`}</p></div>`;
 $('bk').onclick=back;for(const b of $('det').querySelectorAll('[data-sp]'))b.onclick=()=>goSpot(SP[+b.dataset.sp]);
 bar({...s,near:s.p||s.near},!(s.wt||s.ap||s.ha>200&&!doc));fitTo(L.latLng(s.lat,s.lon).toBounds(Math.max(5000,Math.min(60000,Math.sqrt(s.ha||0)*160))));spots();top_();
}
/* on a trail page: fishing close by, and hunting land the trail may touch */
function outdoors(t,k){
 if(k==='r'||t.pos!=='map')return'';const N=(q,r)=>SP.filter(s=>s.k===q&&Math.abs(s.lat-t.lat)<.6&&Math.abs(s.lon-t.lon)<.8).map(s=>[dist(t.lat,t.lon,s.lat,s.lon),s]).filter(([d,s])=>d<r(s)).sort((a,b)=>a[0]-b[0]),f=N('f',()=>12).slice(0,3),g=N('g',s=>/association/.test(s.ty)?0:2+Math.sqrt((s.ha||0)/314)).slice(0,2);
 return(g.length&&k!=='o'?note('no','deer','Hunting land close by',`<p>${g.map(x=>esc(x[1].n)).join(' and ')}. Ask whether hunters are out, stay on the trail and wear bright clothes.</p>`):'')+(f.length?`<h3>Fishing nearby</h3>${f.map(([d,s])=>`<button class="near" data-sp="${SP.indexOf(s)}"><b>${esc(s.n)}</b><span>${d<1?'Under 1':Math.round(d)} km</span><small>${esc(s.sp?.join(', ')||s.ty)}</small></button>`).join('')}`:'')
}

/* who to phone or email before you go */
const CKIND={o:'',r:'Runs the area',b:'Office in charge',i:'Closest tourist office',w:'Park or reserve around it'},OWNSITE={SP:1,SP2:1,CN:1,CT:1,SF:1,PR:1,WW:1,DOC:1};
const who=x=>(x.ci||[]).map(i=>CT[x.cc||'za']?.[i]).filter(Boolean),telh=p=>'tel:'+p.replace(/[^+\d]/g,''),web=u=>/^https?:/.test(u||''),dom=u=>{try{const l=new URL(u),p=l.pathname.replace(/\/$/,'');return l.hostname.replace(/^www\./,'')+(p.length>1&&p.length<34?p:'')}catch{return u}};
/* the best page for this very place, or else for the park it lies in */
const site=x=>web(x.w)?x.w:who(x).find(c=>c[0]!=='i'&&web(c[4]))?.[4]||(x.r&&OWNSITE[x.s]&&web(x.u)?x.u:'');
const gmap=x=>'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(x.r?[x.n,x.near,cn(x)].filter(Boolean).join(', '):(x.n?x.n+' ':'')+x.lat+','+x.lon);
/* icons used by name below: ic('mail') ic('star') ic('search') ic('cloud') ic('photo') ic('phone') ic('world') */
function quick(x){
 const a=who(x),p=a.find(c=>c[2]),m=a.find(c=>c[3]),u=site(x),nm=x.n||'Picnic spot',q=(h,i,l,c='')=>`<a class="${c}" href="${esc(h)}"${/^(tel|mailto)/.test(h)?'':' target="_blank" rel="noopener"'}><i>${ic(i)}</i>${l}</a>`;
 return`<div class="qa">${u?q(u,'world','Website','m'):q('https://www.google.com/search?q='+encodeURIComponent([nm,x.near||x.pl,cn(x)].filter(Boolean).join(' ')),'search','Find website')}${p?q(telh(p[2]),'phone','Call'):''}${m?q(`mailto:${m[3]}?subject=${encodeURIComponent('Question about '+nm)}`,'mail','Email'):''}${q(gmap(x),'star','Reviews')}${q('https://www.google.com/search?tbm=isch&q='+encodeURIComponent([nm,x.near||x.pl,cn(x)].filter(Boolean).join(' ')),'photo','Photos')}${q(`https://www.yr.no/en/forecast/daily-table/${x.lat.toFixed(3)},${x.lon.toFixed(3)}`,'cloud','Weather')}${x.r?`<button id="dn" aria-label="Mark as done" aria-pressed="${!!mine.done[x.id]}"><i>${ic('circle-check','nf')}</i><span>Done</span></button>`:''}</div>`;
}
function contact(x){
 const a=who(x),nm=x.n||'Picnic spot',ph=a.some(c=>c[2]||c[3]),own=web(x.w)?x.w:'',
 msg=encodeURIComponent(`Voetpad, contact details for ${nm}${x.near||x.pl?', '+(x.near||x.pl):''} (${cn(x)})\nPhone: \nEmail: \nWebsite: `),
 row=(i,h,t)=>`<a class="cl_" href="${esc(h)}"${/^(tel|mailto)/.test(h)?'':' target="_blank" rel="noopener"'}>${ic(i)}<span>${esc(t)}</span></a>`,seen=new Set([own]);
 return`<h3>Contact and websites</h3>${own&&!a.some(c=>c[0]==='o')?`<div class="cx"><b>${esc(nm)}</b>${row('world',own,dom(own))}</div>`:''}${a.map(c=>{const u=c[0]==='o'&&own?own:web(c[4])&&!seen.has(c[4])?c[4]:'';seen.add(u);return`<div class="cx"><b>${esc(c[1])}</b>${CKIND[c[0]]?`<small>${CKIND[c[0]]}</small>`:''}${c[2]?row('phone',telh(c[2]),c[2]):''}${c[3]?row('mail',`mailto:${c[3]}?subject=${encodeURIComponent('Question about '+nm)}`,c[3]):''}${u?row('world',u,dom(u)):''}</div>`}).join('')}${x.r&&web(x.u)&&!seen.has(x.u)?`<div class="cx"><b>${OWNSITE[x.s]?'Official page':'Where we found this trail'}</b>${row('world',x.u,dom(x.u))}</div>`:''}
 ${ph?'':`<p>We have no phone number or email for this place yet. ${link('https://www.google.com/search?q='+encodeURIComponent([nm,x.near||x.pl,cn(x),'contact number'].filter(Boolean).join(' ')),'Search Google for it')}.</p>`}<p class="mut">${ph?'Collected in December 2026. Numbers can change. ':''}<a href="https://wa.me/?text=${msg}" target="_blank" rel="noopener">${ph?'Something wrong? Tell us on WhatsApp':'Know the number? Tell us on WhatsApp'}</a>.</p>`;
}
