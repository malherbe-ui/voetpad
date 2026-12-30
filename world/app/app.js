{
const APP=!!window.VOETPAD_APP,WORLD=!!window.VOETPAD_WORLD; // the hosted phone version: live map tiles, GPS, weather, photos
/*BASEMAP*/
const $=i=>document.getElementById(i),esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const ic=(n,c='')=>`<svg class="i ${c}" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const wide=()=>innerWidth>=900;
const SRC={SP:'SANParks',SP2:'SANParks',CN:'CapeNature',CT:'City of Cape Town',SF:'SAFCOL',LX:'Linx Africa trail directory',WV:'Wikivoyage',SH:'SA Hikes',KZN:'Visit KwaZulu-Natal',MB:'Magaliesberg Biosphere',OSM:'OpenStreetMap',DOC:'Department of Conservation Te Papa Atawhai',WEB:'Local guide',LP:'Lonely Planet',PC:'Portfolio Collection',WHM:"Women's Health SA",WW:'Wolwespruit',PR:'parkrun South Africa',LC:'Local guides and reviews',U:'Added by a hiker'};
const K={h:['Hiking','trekking'],r:['Running','run'],c:['Cycling','bike'],...(WORLD?{o:['4x4 tracks','car-4wd']}:{}),t:['Camping','tent'],p:['Picnic areas','basket'],...(WORLD?{f:['Fishing','fish'],g:['Hunting','deer']}:{})},TK=WORLD?['h','r','c','o']:['h','r','c'];
const SK={c:'t',p:'p',f:'f',g:'g'},fg=s=>s.k==='f'||s.k==='g'; // point files use their own letters
const CK=[['line','Route drawn on map'],['toilets','Toilets'],['picnic','Picnic spot'],['wheel','Wheelchair friendly'],['free','Free entry'],['calm','No safety alert'],['rep','Has hiker reports'],['closed','Include closed trails']];
const TAGS=['Felt unsafe','Mugging risk','Overgrown path','Poor markers','River flooded','No water','Steep or loose','Snakes','Baboons','Litter','Dirty toilets','Clean toilets','Shade','Good for kids','Dogs seen','Trail closed','Details here are wrong'];
const FAC={toilets:['Toilets','toilet-paper'],parking:['Parking','parking'],water:['Drinking water','droplet'],food:['Restaurant','tools-kitchen-2'],play:['Playground','horse-toy'],picnic:['Picnic spot','basket'],hut:['Overnight hut','building-cottage'],camp:['Camping','tent'],wheel:['Part wheelchair friendly','wheelchair']};
const CFI={'Toilets':'toilet-paper','Showers':'bath','Hot showers':'bath','Drinking water':'droplet','Power points':'plug','Braai':'campfire','Pool':'pool','Caravans':'caravan','Cabins':'building-cottage','Wi-Fi':'wifi','Restaurant':'tools-kitchen-2','Shop':'basket','Dogs allowed':'dog'};
const F={q:'',y:'',p:'',d:'',k:'',t:'',n:'',on:{}};
let T=[],BASE=[],PL=[],PK=[],LN=new class extends Map{get(k){let g=super.get(k);if(g?.raw){const x=g.raw;g=x.l.map(q=>[q[0],dec(q[1])]);g.k=(x.k||[]).map(q=>[q[0],dec(q[1])]);g.b=L.latLngBounds(g.flatMap(q=>q[1]));this.set(k,g)}return g}},SP=[],view=[],shown=40,cur=null,spot=null,only=null,near=null,map,ly={},uid=null,db=null,usr=null,assets=null,dbState='wait',docs=[],reps=new Map(),mine={fav:{},done:{}},names={},draft=null,tab='explore',snap='half',sel=null,here=null,lay={h:1,r:0,c:0,o:0,t:0,p:0,f:0,g:0},CN={},CI=[];
const PRE='voetpad-',cn=o=>CN[o.cc]?.n||'South Africa',ab=o=>o.cc&&o.cc!=='za';
const ls={g(k){try{return JSON.parse(localStorage.getItem(PRE+k))}catch{return null}},s(k,v){try{localStorage.setItem(PRE+k,JSON.stringify(v))}catch{}}};
/* once: bring over what was saved in the separate test version */
if(WORLD&&!ls.g('moved')){const mg=(a,b)=>{if(!b||typeof b!=='object')return a;a=a||{};for(const k in b){const x=a[k],y=b[k];if(x===undefined)a[k]=y;else if(x&&y&&typeof x==='object'&&typeof y==='object'&&!Array.isArray(x))mg(x,y)}return a};
 for(const k of['mine','db']){const w=ls.g('w-'+k);if(w)ls.s(k,mg(ls.g(k),w))}if(!ls.g('layers')&&ls.g('w-layers'))ls.s('layers',ls.g('w-layers'));ls.s('moved',1)}
Object.assign(mine,ls.g('mine')||{});Object.assign(lay,ls.g('layers')||{});
const kms=t=>t.r.map(r=>r[1]).filter(Boolean),diffs=t=>[...new Set([...t.r.map(r=>r[3]),t.hg].filter(Boolean))];
const fk=k=>k>=100?Math.round(k):+k.toFixed(1);
const kl=t=>{const k=kms(t);if(!k.length)return'';const a=Math.min(...k),b=Math.max(...k);return a===b?fk(a)+' km':fk(a)+' to '+fk(b)+' km'};
const dl=t=>{const d=diffs(t);return d.length?(d.length>1?'Mixed':d[0]):''};
const kind=t=>(t.k||'h')[0],isK=(t,k)=>(t.k||'h').includes(k);
const where=t=>[...new Set([t.area,t.near&&(t.area?'near '+t.near:'Near '+t.near),t.p,ab(t)&&cn(t)].filter(Boolean))].join(', ');
const dist=(a,b,c,d)=>{const r=Math.PI/180,x=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 12742*Math.asin(Math.sqrt(x))};
const stale=d=>{const y=(String(d).match(/20\d\d/g)||[]).map(Number);return !y.length||Math.max(...y)<2025};
const fold=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[’']/g,'');
const DN=['Easy','Moderate','Hard',...(WORLD?['Very hard']:[])],dtx=t=>{const d=DN.filter(x=>diffs(t).includes(x));return d.length>1?d[0]+' to '+d.at(-1).toLowerCase():d[0]||''};
const bars=t=>{const m=Math.max(0,...diffs(t).map(d=>DN.indexOf(d)+1));return`<span class="df"><i aria-hidden="true">${(m>3?[1,2,3,4]:[1,2,3]).map(n=>`<u class="${n<=m?'o':''}"></u>`).join('')}</i>${dtx(t)||'Not rated'}</span>`};
const lvl=t=>t.chk?.[0]||'';
const alert=t=>lvl(t)==='warn'||(reps.get(t.id)||[]).some(r=>r.g?.includes?.('Mugging risk')&&Date.now()-Date.parse(r.at)<9e9);
const CO=new Intl.Collator('en',{sensitivity:'base'}).compare; // much faster than localeCompare on long lists
const drive=(t,exact)=>`https://www.google.com/maps/dir/?api=1&travelmode=driving&destination=${t.dr?t.dr[0]+','+t.dr[1]:exact?t.lat+','+t.lon:encodeURIComponent([t.n,t.near,cn(t)].filter(Boolean).join(', '))}`;
const say=s=>{const e=$('toast');e.textContent=s;e.hidden=false;clearTimeout(say.t);say.t=setTimeout(()=>e.hidden=true,3200)};
const hasFac=(t,k)=>(t.fa||[]).some(f=>f.replace('~','')===k)||t.f.includes(k);
function dec(s){const o=[];let i=0,a=0,b=0;const n=()=>{let r=0,h=0,c;do{c=s.charCodeAt(i++)-63;r|=(c&31)<<h;h+=5}while(c>=32);return r&1?~(r>>1):r>>1};while(i<s.length){a+=n();b+=n();o.push([a/1e5,b/1e5])}return o}

/* which trails match */
function pass(t){
 if(only)return only.has(t.id);
 if(tab==='saved')return!!(mine.fav[t.id]||mine.done[t.id]);
 if(!TK.some(k=>lay[k]&&isK(t,k)))return false;
 if(F.y&&(t.cc||'za')!==F.y)return false;if(F.p&&t.p!==F.p)return false;
 if(F.d){const d=diffs(t);if(F.d==='none'?d.length:!d.includes(F.d))return false}
 if(F.k){const[a,b]=F.k.split('-').map(Number);if(!kms(t).some(k=>k>=a&&k<b))return false}
 const multi=t.f.includes('multi');
 if(F.t==='multi'&&!multi)return false;if(F.t==='day'&&multi&&!t.r.some(r=>!r[2]))return false;
 const o=F.on;
 if(!o.closed&&t.c&&!F.q)return false;
 if(o.picnic&&!hasFac(t,'picnic'))return false;if(o.toilets&&!hasFac(t,'toilets'))return false;if(o.wheel&&!t.f.includes('wheel'))return false;
 if(o.free&&!/^(Free|Most paths are free)/.test(t.fee?.[0]||''))return false;if(o.calm&&alert(t))return false;
 if(o.line&&!LN.has(t.id)&&!t.ln)return false;if(o.rep&&!reps.get(t.id)?.length)return false;
 return !F.q||(pass.q===F.q?pass.w:(pass.q=F.q,pass.w=fold(F.q).split(/\s+/))).every(w=>t.z.includes(w));
}
const rank=t=>(t.chk?3:0)+(diffs(t).length?3:0)+(kms(t).length?2:0)+(t.pos==='map'?2:0)+(['SP','CN','SF','WW'].includes(t.s)?2:0)+(t.r.length>1?1:0)+(t.h?2:0)-(t.c||t.x?4:0)-(kind(t)==='r'?3:0)+(reps.get(t.id)?.length?2:0);
let base=[],pointList=[],far=false,close=false; // close: the list shows what is nearest to the phone
const kmt=k=>k<1?Math.max(50,Math.round(k*20)*50)+' m':k<10?k.toFixed(1)+' km':Math.round(k)+' km';
function apply(keep){
 near=F.n?PL.find(p=>fold(p[0])===fold(F.n.trim())):null;
 base=T.filter(pass);pins();lines();spots();inView(keep);
 const n=[F.y,F.p,F.d,F.k,F.t,F.n].filter(Boolean).length+Object.values(F.on).filter(Boolean).length;$('fc').hidden=!n;$('fc').textContent=n;
}
/* the list follows the map, unless someone searches */
function seen(){const s=map.getSize(),b=wide()?0:Math.min(sheetH(),s.y*.62),top=wide()?0:110;return L.latLngBounds(map.containerPointToLatLng([0,s.y-b]),map.containerPointToLatLng([s.x,Math.min(top,s.y-b-40)]))}
function inView(keep){
 if(!map)return;
 const me=close&&here&&!only&&!F.q&&!near&&tab==='explore',free=me||only||F.q||near||tab==='saved',B=free?null:seen();
 const bs=B&&{a:B.getSouth(),b:B.getWest(),c:B.getNorth(),d:B.getEast()},in_=o=>o.lat>=bs.a&&o.lat<=bs.c&&o.lon>=bs.b&&o.lon<=bs.d;
 view=B?base.filter(in_):base.slice();
 let ref=near?[near[1],near[2]]:here;const cen=map.getCenter();
 far=false;if(!view.length&&!free&&base.length){far=true;const o=ref||[cen.lat,cen.lng];view=base.map(t=>[dist(o[0],o[1],t.lat,t.lon),t]).sort((a,b)=>a[0]-b[0]).slice(0,15).map(x=>x[1]);ref=o}
 if(ref){for(const t of view)t.km=dist(ref[0],ref[1],t.lat,t.lon)}
 if(near||far||me)view.sort((a,b)=>a.km-b.km);
 else if(F.q){const s=fold(F.q);view.sort((a,b)=>fold(b.n).startsWith(s)-fold(a.n).startsWith(s)||rank(b)-rank(a))}
 else{const m=new Map(view.map(t=>[t,rank(t)]));view.sort((a,b)=>m.get(b)-m.get(a)||CO(a.n,b.n))}
 const c=map.getCenter(),pk=k=>lay[SK[k]]&&tab==='explore'&&!only;
 const tk=TK.some(k=>lay[k]),qf=F.q&&fold(F.q),qw=qf&&qf.split(/\s+/);
 pointList=SP.filter(s=>pk(s.k)&&(me||F.q||B&&in_(s))&&(!F.y||(s.cc||'za')===F.y)&&(me||(F.q?(fg(s)?qw.every(w=>s.z.includes(w)):s.z.includes(qf)):fg(s)||!view.length||!tk)));
 for(const s of pointList)s.km=dist(...(ref||[c.lat,c.lng]),s.lat,s.lon);pointList.sort((a,b)=>!me&&!ref&&!F.q&&(b.top||0)-(a.top||0)||a.km-b.km);
 rows.mix=!me&&!only&&view.length&&pointList.some(fg);if(rows.mix&&!ref)for(const t of view)t.km=dist(c.lat,c.lng,t.lat,t.lon);
 rows.me=me;if(!keep)shown=40;rows();
}
const TH=new Map();
function thumb(t){
 const l=LN.get(t.id);if(!l)return ic(K[kind(t)][1]);if(TH.has(t.id))return TH.get(t.id);
 let p=l.map(x=>x[1]),f=p.flat(),a=Math.min(...f.map(q=>q[0])),b=Math.max(...f.map(q=>q[0])),c=Math.min(...f.map(q=>q[1])),d=Math.max(...f.map(q=>q[1])),k=Math.cos(a*Math.PI/180),s=44/Math.max(b-a,(d-c)*k,1e-5),ox=(50-(d-c)*k*s)/2,oy=(50-(b-a)*s)/2;
 const h=`<svg class="l" viewBox="0 0 50 50" aria-hidden="true"><path d="${p.map(l=>{const st=Math.max(1,Math.floor(l.length/40));return'M'+l.filter((_,i)=>i%st===0||i===l.length-1).map(q=>((q[1]-c)*k*s+ox).toFixed(1)+' '+((b-q[0])*s+oy).toFixed(1)).join('L')}).join('')}"/></svg>`;TH.set(t.id,h);return h;
}
const kv=k=>`--k:var(--${k});--kx:var(--${k}x,var(--${k}))`;
function rows(){
 const n=view.length,p=pointList.length,act=only||F.q||F.y||F.p||F.d||F.k||F.t||F.n||Object.values(F.on).some(Boolean),kinds=TK.filter(k=>lay[k]);
 $('clr').hidden=!act||tab==='saved';
 if(tab==='saved'){$('cnt').textContent=n?'Your trails':'No saved trails yet';$('sub').textContent=n?`${Object.keys(mine.fav).length} saved, ${Object.keys(mine.done).length} hiked`:'Tap the heart on a trail to keep it here.'}
 else{const w=kinds.length===1?{h:['hike','hikes'],r:['run','runs'],c:['cycle route','cycle routes'],o:['4x4 track','4x4 tracks']}[kinds[0]]:['trail','trails'];
  $('cnt').textContent=rows.me?'Closest to you':far?'Closest '+w[1]:n&&near?w[1][0].toUpperCase()+w[1].slice(1)+' closest to '+near[0]:n?n.toLocaleString('en-ZA')+' '+w[n===1?0:1]+(only?' at this spot':F.q?' found':' in this area'):p?p.toLocaleString('en-ZA')+(pointList.every(s=>s.k==='f')?' fishing':pointList.every(s=>s.k==='g')?' hunting':'')+(p===1?' place':' places')+(F.q?' found':' in this area'):F.q||act?'Nothing matches':'Nothing here yet';
  $('sub').textContent=rows.me?'Straight-line distance, updates as you move':n||p?(n&&p?`and ${p} other ${p===1?'place':'places'}`:far?'None start in this part of the map':near||F.q||only?'':'Move the map to change the list'):act?'Try fewer filters or another spelling.':'Zoom out, or switch on another layer above.'}
 const tr=t=>`<li><button data-id="${esc(t.id)}" style="${kv(kind(t))}"><span class="th">${thumb(t)}</span><span><span class="n">${esc(t.n)}</span><span class="w">${near||here||far?(t.pos==='map'?'':'About ')+kmt(t.km)+' away, ':''}${esc(where(t))}</span><span class="me">${kl(t)?`<span>${esc(kl(t))}</span>`:''}${kind(t)==='r'?'<span>Free</span>':bars(t)}${alert(t)?`<span class="al">${ic('alert-triangle')}Safety alert</span>`:''}${t.c?'<span class="al">Listed as closed</span>':''}</span></span></button></li>`,
  sp=s=>`<li><button data-sp="${SP.indexOf(s)}" style="${kv(SK[s.k])}"><span class="th">${ic(K[SK[s.k]][1])}</span><span><span class="n">${esc(s.n||'Picnic spot')}</span><span class="w">${esc(s.ty||K[SK[s.k]][0].replace(/s$/,''))}${s.ty&&(s.pl||s.near)?', '+esc(s.pl||'near '+s.near):''}${near||here?', '+kmt(s.km)+' away':''}</span>${s.fa||s.sp?`<span class="me" style="font-weight:500">${esc((s.fa||s.sp).slice(0,4).join(', '))}</span>`:''}</span></button></li>`;
 $('rows').innerHTML=rows.me||rows.mix?[...view.slice(0,shown).map(t=>[t.km,tr,t]),...pointList.slice(0,shown).map(s=>[s.km,sp,s])].sort((a,b)=>a[0]-b[0]).slice(0,shown).map(x=>x[1](x[2])).join(''):view.slice(0,shown).map(tr).join('')
  +(n<=shown?pointList.slice(0,Math.max(20,shown-n)).map(sp).join(''):'');
 $('more').hidden=n+p<=shown;
}

/* map */
const PAPER={land:'#eef0da',sea:'#a9cfdc',nb:'#e3e4d6',line:'#8b5f7d',river:'#4f9cc0',hwy:'#c8553d',road:'#b98a4e'};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
let KC={};const HOME=WORLD?[[-34.9,12],[-16,40]]:[[-34.9,16.4],[-22.1,32.9]];
function initMap(){
 for(const k in K)KC[k]=css('--'+k);
 map=L.map('map',{preferCanvas:true,minZoom:WORLD?2:4,maxZoom:17,zoomControl:false,attributionControl:true,maxBounds:WORLD?[[-75,-200],[80,240]]:[[-64,-12],[2,62]],zoomSnap:matchMedia('(pointer:coarse)').matches?0:.5,wheelPxPerZoomLevel:90});
 map.attributionControl.setPrefix(false).setPosition(wide()?'bottomright':'bottomleft');
 L.control.scale({imperial:false,position:'bottomleft'}).addTo(map);
 for(const[p,z]of[['under',150],['world',180],['tiles',190],['base',200],['lines',420],['spots',430],['text',425],['pins',450]]){const e=map.createPane(p);e.style.zIndex=z;if(p==='text'||p==='under')e.style.pointerEvents='none'}
 for(const p of['base','lines','spots'])ly['r'+p]=L.canvas({pane:p,padding:.3,tolerance:8});
 for(const k of['l','s','m','t','sel'])ly[k]=L.layerGroup().addTo(map);
 ly.base=BM.layer().addTo(map);BM.onlabels=()=>{clearTimeout(BM.t);BM.t=setTimeout(labels,60)};
 fitTo(HOME,{animate:false});
 if(APP)tiles();if(WORLD)worldMap();
 let mt,mf;const idle=self.requestIdleCallback?f=>requestIdleCallback(f,{timeout:700}):f=>setTimeout(f,60);
 map.on('movestart zoomstart',()=>{clearTimeout(mt);cancelAnimationFrame(mf)});
 map.on('moveend',()=>{cancelAnimationFrame(mf);mf=requestAnimationFrame(()=>{pins();spots();lines()});clearTimeout(mt);mt=setTimeout(()=>idle(()=>{if(WORLD)need();labels();if(!cur&&!spot&&tab==='explore')inView()}),160)});fade();labels();
}
const pad=()=>wide()?{paddingTopLeft:[20,20],paddingBottomRight:[20,20]}:{paddingTopLeft:[16,122],paddingBottomRight:[62,Math.min(sheetH(),innerHeight*.56)+14]};
const fitTo=(b,o)=>map.fitBounds(b,{...pad(),...o});
const LS={1:'t1',2:'t2',3:'t3',4:'t4',5:'t4',g:'tg',w:'tr',r:'tr',n:'tn'};
function fade(){}
function labels(){
 if(!map)return;const z=map.getZoom(),live=ly.gl||APP&&ly.tile&&map.hasLayer(ly.tile);ly.t.clearLayers();if(live)return;
 const B=map.getBounds().pad(-.01),used=[...document.querySelectorAll('#map .leaflet-pins-pane .leaflet-marker-icon')].map(e=>{const q=map.layerPointToContainerPoint(L.DomUtil.getPosition(e)),w=e.offsetWidth/2;return[q.x-w,q.y-w,2*w,2*w]}),free=(x,y,w,h)=>!used.some(u=>x<u[0]+u[2]&&u[0]<x+w&&y<u[1]+u[3]&&u[1]<y+h);
 const rank=e=>{const k=e[0],p=+e[4]||0;if(k==='1')return 9e6+p;if(k==='2')return 4e6+p;if(k==='3')return z>=9.5?2e6+p:-1;if(k==='g')return z<8?-1:p>(z<9?200:z<10?25:z<11?6:z<12?1.5:0)?1e6+p*1e3:-1;if(k==='w')return p>(z<9?60:z<10?12:z<11?4:z<12.5?1:.2)?9e5+p:-1;if(k==='n')return z>=8.5&&(p>1||z>=10)?8e5+p:-1;if(k==='r')return z>=10?6e5+p:-1;return k==='4'?z>=12?5e5+p:-1:z>=12.5?4e5+p:-1};
 const min=z<5.5?9e5:z<6.5?28e4:z<7.5?6e4:z<8.5?12e3:0,a=BM.labels(z,map.getBounds()).filter(e=>B.contains([e[2],e[3]])&&!(e[0]==='1'&&+e[4]<min&&z<6)&&!(e[0]==='2'&&+e[4]<min)).map(e=>[rank(e),e]).filter(e=>e[0]>0).sort((x,y)=>y[0]-x[0]);
 let n=0;const max=wide()?70:34,put=(la,lo,txt,cls,w,h,dx)=>{const q=map.latLngToContainerPoint([la,lo]),x=q.x-(dx?-6:w/2),y=q.y-h/2;if(!free(x-3,y-1,w+6,h+2))return;used.push([x,y,w,h]);n++;const s=document.createElement('span');s.textContent=txt;s.style.width=cls==='tg'?w+'px':'';L.marker([la,lo],{interactive:false,keyboard:false,pane:'text',icon:L.divIcon({className:'tw '+cls,html:s,iconSize:[w,h],iconAnchor:[dx?-6:w/2,h/2]})}).addTo(ly.t);return 1};
 for(const[,e]of a){if(n>=max)break;const c=LS[e[0]],long=c==='tg'&&e[1].length>14,w=long?86:e[1].length*(c==='t1'?8.2:c==='t2'?7.2:6.1)+6;put(e[2],e[3],e[1],c,w,long?Math.ceil(e[1].length/13)*13:16)}
 if(z>=9){let m=0;for(const p of PK){if(m>=(z<11?8:20))break;if(!B.contains([p[1],p[2]]))continue;if(put(p[1],p[2],p[0]+' '+p[3]+' m','pkl',p[0].length*5.8+44,14,1))m++}}
}
/* Fast map drawing. Positions are worked out once per place, and only what changed on the screen is touched. */
const WP=o=>{if(o.X==null){const s=Math.sin(Math.max(-85,Math.min(85,o.lat))*Math.PI/180);o.X=(o.lon+180)/360*256;o.Y=(.5-Math.log((1+s)/(1-s))/(4*Math.PI))*256}return o};
const frame=(m=0)=>{const z=map.getZoom(),k=2**z,b=map.getPixelBounds(),px=b.max.x-b.min.x,py=b.max.y-b.min.y;return{z,k,a:(b.min.x-m*px)/k,b:(b.min.y-m*py)/k,c:(b.max.x+m*px)/k,d:(b.max.y+m*py)/k}};
const inF=(o,f)=>{if(o.X==null)WP(o);return o.X>=f.a&&o.X<=f.c&&o.Y>=f.b&&o.Y<=f.d};
const group=(a,S)=>{const f=frame(.12),q=f.k/S,g=new Map();for(const t of a){if(!inF(t,f))continue;const k=Math.floor(t.X*q)*1e6+Math.floor(t.Y*q),l=g.get(k);l?l.push(t):g.set(k,[t])}return g.values()};
/* keep the markers that stay, add the new ones, drop the rest */
const KEEP={m:new Map(),s:new Map(),l:new Map()};
function sync(k,want){const old=KEEP[k],L_=ly[k];for(const[i,m]of old)if(!want.has(i)){L_.removeLayer(m);old.delete(i)}for(const[i,f]of want)if(!old.has(i)){const m=f();old.set(i,m);L_.addLayer(m)}}
function pins(){
 if(!map)return;const z=map.getZoom(),W=new Map();
 for(const a of group(base,z>=13?30:52)){
  const one=a.length===1?a[0]:cur&&z>=11&&a.includes(cur)?cur:null;
  if(one){const t=one,on=t===cur,k=kind(t),al=alert(t),s=on?38:30;
   W.set('p'+t.id+(on?1:0)+(al?1:0)+k,()=>L.marker([t.lat,t.lon],{pane:'pins',title:t.n,riseOnHover:true,zIndexOffset:on?900:0,icon:L.divIcon({className:`pin${t.pos==='map'?'':' ap'}${al?' al':''}${on?' on':''}`,html:ic(K[k][1]),iconSize:[s,s]})}).on('add',e=>e.target._icon.style.setProperty('--k',KC[k])).on('click',()=>go(t.id)));continue}
  let la=0,lo=0;for(const t of a){la+=t.lat;lo+=t.lon}la/=a.length;lo/=a.length;const r=a.length>99?46:a.length>9?39:33;
  W.set('c'+a.length+'_'+la.toFixed(5)+lo.toFixed(5),()=>L.marker([la,lo],{pane:'pins',title:a.length+' trails',icon:L.divIcon({className:'cl',html:a.length>999?(a.length/1000).toFixed(1)+'k':String(a.length),iconSize:[r,r]})}).on('click',()=>{
   const z=map.getZoom(),b=L.latLngBounds(a.map(t=>[t.lat,t.lon])),same=b.getNorth()-b.getSouth()<.004&&b.getEast()-b.getWest()<.004;
   if(same||z>=15){only=new Set(a.map(t=>t.id));back();apply();top_();if(snap==='peek')setSnap('half')}else fitTo(b.pad(.1),{maxZoom:Math.max(z+2,9)})}))}
 sync('m',W);
}
function lines(){
 if(!map)return;const W=new Map();if(map.getZoom()>=9.5){const f=frame(),B=map.getBounds();let n=0;
  for(const t of base){if(n>120)break;if(t.id===cur?.id||!LN.has(t.id))continue;WP(t);
   const m=(Math.max(3,t.km_||(t.km_=Math.max(3,...kms(t),t.h?.d||0)*1.3)))/156.5/Math.cos(t.lat*Math.PI/180);if(t.X<f.a-m||t.X>f.c+m||t.Y<f.b-m||t.Y>f.d+m)continue;
   const l=LN.get(t.id);if(!B.intersects(l.b))continue;n++;
   W.set(t.id,()=>{const g=l.map(x=>x[1]).concat((l.k||[]).map(x=>x[1]));return L.layerGroup([L.polyline(g,{renderer:ly.rlines,weight:5,color:'#fff',opacity:.75,interactive:false,smoothFactor:1.6}),L.polyline(g,{renderer:ly.rlines,weight:2.6,color:KC[kind(t)],opacity:.95,smoothFactor:1.6}).on('click',()=>go(t.id))])})}}
 sync('l',W);
}
/* many small dots as one drawing, instead of one map object each */
const Dots=L.Path.extend({options:{interactive:true,fill:true},initialize(o){L.setOptions(this,o);this.d=[]},
 set(d){this.d=d;if(this._map){this._reset()}},getBounds(){return this._map.getBounds()},
 _project(){const m=this._map,z=m.getZoom(),k=2**z,o=m.getPixelOrigin(),b=[],sz=m.getSize();for(const s of this.d){WP(s);b.push([s.X*k-o.x,s.Y*k-o.y,s])}this.q=b;const a=m.containerPointToLayerPoint([-sz.x,-sz.y]),c=m.containerPointToLayerPoint([2*sz.x,2*sz.y]);this._pxBounds=L.bounds(a,c)},
 _update(){if(this._map)this._renderer._dots(this)},_updatePath(){this._renderer._dots(this)},
 _containsPoint(p){return!!this.near(p)},near(p){let m=null,b=196;for(const q of this.q||[]){const d=(q[0]-p.x)**2+(q[1]-p.y)**2;if(d<b){b=d;m=q[2]}}return m}});
L.Canvas.include({_dots(l){if(!this._drawing||!l.q)return;const g=this._ctx,z=l._map.getZoom(),r=z<7?3.2:4.6,by=new Map();for(const q of l.q){const k=q[2].k;(by.get(k)||by.set(k,[]).get(k)).push(q)}g.globalAlpha=1;g.strokeStyle='#fff';g.lineWidth=1.2;for(const[k,a]of by){g.fillStyle=KC[SK[k]];g.beginPath();for(const q of a){g.moveTo(q[0]+r,q[1]);g.arc(q[0],q[1],r,0,6.283)}g.fill();g.stroke()}}});
function spots(){
 if(!map)return;const W=new Map(),z=map.getZoom(),on=tab==='explore'||spot,a=on?SP.filter(s=>lay[SK[s.k]]||s===spot):[],few=z>=9.5||a.length<=60;
 if(!ly.dots){ly.dots=new Dots({renderer:ly.rspots});ly.dots.on('click',e=>{const s=ly.dots.near(map.latLngToLayerPoint(e.latlng));if(s)goSpot(s)})}
 if(few){if(map.hasLayer(ly.dots))map.removeLayer(ly.dots)}else{const f=frame(.15),v=a.filter(s=>s!==spot&&inF(s,f));if(!map.hasLayer(ly.dots))map.addLayer(ly.dots);ly.dots.set(v)}
 for(const g of group(few?a:a.filter(s=>s===spot),z>=13?24:34)){const s=g.includes(spot)?spot:g[0],k=SK[s.k],me=s===spot,many=g.length>1&&!me;
  W.set(s.lat+','+s.lon+k+(me?1:0)+(many?'+':''),()=>L.marker([s.lat,s.lon],{pane:'spots',title:s.n||K[k][0],icon:L.divIcon({className:'pin sp'+(me?' on':''),html:ic(K[k][1]),iconSize:me?[36,36]:[27,27]})}).on('add',e=>e.target._icon.style.setProperty('--k',KC[k])).on('click',()=>many&&map.getZoom()<13?map.setView([s.lat,s.lon],Math.min(17,map.getZoom()+2)):goSpot(s)))}
 sync('s',W);
}
function pick(t,move=true){
 ly.sel.clearLayers();const l=LN.get(t.id);
 if(l){const on=sel!=null&&l.some(x=>x[0]===sel)?l.filter(x=>x[0]===sel):l,rest=l.filter(x=>!on.includes(x));
  if(rest.length)L.polyline(rest.map(x=>x[1]),{renderer:ly.rlines,weight:3,color:'#5b5b45',opacity:.7,interactive:false}).addTo(ly.sel);
  const kk=(l.k||[]).filter(x=>on===l||x[0]===sel).map(x=>x[1]),g=on.map(x=>x[1]).concat(kk);L.polyline(g,{renderer:ly.rlines,weight:9,color:'#1b1f12',interactive:false}).addTo(ly.sel);L.polyline(g,{renderer:ly.rlines,weight:5,color:'#ffc61a',interactive:false}).addTo(ly.sel);
  if(move)fitTo(L.latLngBounds(g.flat()).pad(.06),{maxZoom:15.5})}
 else if(move)fitTo(L.latLng(t.lat,t.lon).toBounds(t.pos==='map'?3000:26000));
}

/* sheet */
const H=()=>innerHeight,hs={peek:()=>62+66+8,half:()=>Math.round(H()*.53),full:()=>H()-122};
let shH=0,shF=0;const sheetH=()=>wide()?0:shH||hs.half();
function setH(px){shH=px;if(!shF)shF=requestAnimationFrame(()=>{shF=0;paintH()});}
function paintH(){const px=shH;document.body.classList.toggle('full',!wide()&&px>H()*.72);for(const e of[$('sheet'),$('fab'),document.querySelector('#map .leaflet-control-container')])e?.style.setProperty('--sheet',px+'px');$('fab').style.opacity=px>H()*.72&&!wide()?0:1;$('fab').style.pointerEvents=px>H()*.72&&!wide()?'none':''}
function setSnap(s){snap=s;setH(hs[s]())}
{const g=$('grab'),s=$('sheet');let y0,h0,mv=0,t0;
 g.onpointerdown=e=>{if(wide())return;y0=e.clientY;h0=sheetH();mv=0;t0=e.timeStamp;try{g.setPointerCapture(e.pointerId)}catch{}s.classList.add('drag')};
 g.onpointermove=e=>{if(y0==null)return;const d=y0-e.clientY;if(Math.abs(d)>6)mv=d;if(mv)setH(Math.max(100,Math.min(hs.full(),h0+d)))};
 const end=e=>{if(y0==null)return;y0=null;s.classList.remove('drag');const h=sheetH(),v=mv/Math.max(1,e.timeStamp-t0),o=['peek','half','full'];
  if(!mv)return;if(Math.abs(v)>.55){const i=o.reduce((a,k,j)=>Math.abs(hs[k]()-h0)<Math.abs(hs[o[a]]()-h0)?j:a,0);setSnap(o[Math.max(0,Math.min(2,i+Math.sign(v)))])}
  else setSnap(o.reduce((a,k)=>Math.abs(hs[k]()-h)<Math.abs(hs[a]()-h)?k:a));if(!cur&&!spot)inView(1)};
 g.onpointerup=end;g.onpointercancel=end;
 g.onclick=()=>{if(wide()||mv){mv=0;return}setSnap(snap==='half'?'full':'half')}}
addEventListener('resize',()=>{setSnap(snap);topH();map?.invalidateSize()});
const topH=()=>document.documentElement.style.setProperty('--toph',$('top').offsetHeight+8+'px');
const top_=()=>$('sc').scrollTop=0;

/* pages inside the sheet */
let sc=0;
function show(w){$('list').hidden=w!=='list';$('det').hidden=w!=='det';$('pane').hidden=w!=='pane';$('grab').querySelector('b').hidden=$('grab').querySelector('span').hidden=w!=='list';$('tabs').hidden=w==='det';$('actb').hidden=w!=='det'}
function go(id){if(location.hash==='#t-'+id)route();else location.hash='t-'+id}
function goSpot(s){spot=s;cur=null;if(location.hash.startsWith('#t-'))history.replaceState(null,'',location.pathname+location.search+'#place');ly.sel.clearLayers();spotPage()}
function back(){if(location.hash.startsWith('#t-')||location.hash==='#place')history.replaceState(null,'',location.pathname+location.search+'#trails');route()}
function route(){
 const id=location.hash.startsWith('#t-')?location.hash.slice(3):null,t=id&&T.find(x=>x.id===id);
 if(!t){const was=cur||spot;cur=spot=null;sel=null;ly.sel?.clearLayers();if(was){show(tab==='safety'||tab==='add'?'pane':'list');pins();lines();spots();if(!$('list').hidden)inView(1);$('sc').scrollTop=sc}return}
 if(!cur&&!spot)sc=$('sc').scrollTop;if(cur?.id!==t.id){draft=null;sel=null}spot=null;cur=t;show('det');if(!wide())setSnap('half');detail();pick(t);pins();lines();spots();top_();if(WORLD)loadLine(t.id);
}
function bar(t,exact){
 $('actb').innerHTML=`<a class="b p" href="${esc(drive(t,exact))}" target="_blank" rel="noopener">${ic('navigation')}Drive there</a>`+(t.r?`<button class="b" id="fv" aria-pressed="${!!mine.fav[t.id]}" aria-label="Save trail">${ic('heart')}</button><button class="b" id="tr">Report</button>`:'');
 if(!t.r)return;
 $('fv').onclick=()=>{mine.fav[t.id]?delete mine.fav[t.id]:mine.fav[t.id]=1;saveMine();const y=!!mine.fav[t.id];$('fv').ariaPressed=y;say(y?'Saved to your trails':'Removed from your trails')};
 $('tr').onclick=()=>{if(!wide())setSnap('full');setTimeout(()=>$('rep').scrollIntoView({block:'start'}),280)};
}
const note=(lv,icn,h,b)=>`<div class="nt ${lv}">${ic(icn)}<b>${h}</b><div>${b}</div></div>`;
const link=(u,s)=>/^https:/.test(u||'')?`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(s)}</a>`:esc(s);
const mo=new Date().getMonth(); // fire seasons: Cape in the dry summer, the rest in the dry winter
function fire(p,t){if(ab(t))return'';const wc=p==='Western Cape';if(wc?(mo>=9||mo<=3):(mo>=4&&mo<=9))return note('care','flame','Fire season now',`<p>${wc?'Veld burns most in the dry Cape summer.':'Grass burns most in the dry winter months.'} Do not make open fires, and leave at once if you see smoke. <a href="https://www.weathersa.co.za" target="_blank" rel="noopener">Check the fire danger rating</a>.</p>`);return''}
function hours(t){if(t.r.length>1||t.r[0][2]||kind(t)!=='h'||!t.r[0][1]||!t.h||Math.abs(t.h.d-t.r[0][1])>2)return'';const h=t.r[0][1]/4+t.h.u/600;return h<1?Math.max(10,Math.round(h*12)*5)+' min':(Math.round(h*2)/2)+' h'}
function detail(){
 const t=cur,k=kind(t),mx=Math.max(...kms(t),0),exact=t.pos==='map',c=t.chk,hr=hours(t),days=Math.max(...t.r.map(r=>r[2]||0)),L0=LN.get(t.id);
 const fa=new Map();for(const f of t.fa||[]){const n=f.replace('~','');fa.set(n,f.endsWith('~')?'Mapped within 600 m':'Reported by visitors')}
 for(const f of t.f)if(FAC[f]&&!fa.has(f))fa.set(f,f==='picnic'&&t.pk!=null?(t.pk<.2?'At the trail':t.pk+' km away'):'');
 const camps=SP.filter(s=>s.k==='c'&&Math.abs(s.lat-t.lat)<.25&&Math.abs(s.lon-t.lon)<.3).map(s=>[dist(t.lat,t.lon,s.lat,s.lon),s]).filter(x=>x[0]<20).sort((a,b)=>a[0]-b[0]).slice(0,4);
 const pos=exact?'':t.pos==='area'?'The pin shows the general area, not the start. Google Maps will search for the trail by name.':'The start is not mapped yet, so the pin is on the nearest town. Google Maps will search for the trail by name.';
 const st=[[kl(t)||'Not listed','Distance']];if(t.h&&t.h.l===''&&(!t.r[0][1]||Math.abs(t.h.d-t.r[0][1])<.25*t.r[0][1]+1))st.push([t.h.u+' m','Climb']);if(days>1)st.push([days+' days','Time']);else if(t.tm)st.push([esc(t.tm),'Time']);else if(hr)st.push(['± '+hr,'Walking']);if(k!=='r')st.push([dtx(t)||'Not rated','Difficulty']);else st.push(['Saturdays','Every week']);
 $('det').innerHTML=`<div class="hd"><button class="ib" id="bk" aria-label="Back to the list">${ic('arrow-left')}</button><div><h2>${esc(t.n)}</h2><p class="mut" style="margin:3px 0 0">${esc(where(t))}</p>${alert(t)&&t.chk?`<button class="hal" id="hal">${ic('alert-triangle')}Safety alert</button>`:''}</div><button class="ib" id="shr" aria-label="Share this trail">${ic('share-2')}</button></div>
 <div class="pad" style="${kv(k)}">
 <div class="st">${st.map(s=>`<div><b>${esc(s[0])}</b><span>${s[1]}</span></div>`).join('')}</div>
 ${WORLD?quick(t):''}
 ${t.c?note('warn','alert-triangle','Listed as closed','<p>The trail directory lists this one as closed. Contact the owner before planning a trip.</p>'):''}${t.x?note('warn','alert-triangle','Notice',`<p>${esc(t.x)}</p>`):''}
 ${t.gap?note('no','route','Route in parts',`<p>The public map shows this trail in ${t.gap} separate parts. Ask locally how they connect.</p>`):''}${t.wild?note('warn','alert-triangle',k==='o'?'Dangerous animals':'Wildlife area',k==='o'?'<p>This track runs through land where lion, elephant or buffalo may roam. Stay in your vehicle except at marked camps and picnic sites, and pay the park or concession fee first.</p>':'<p>Large wild animals may roam here. Do not walk without a guide from the reserve.</p>'):''}
 ${k==='r'?'':c?note(c[0],{warn:'alert-triangle',care:'shield',ok:'shield-check'}[c[0]],{warn:'Safety alert',care:'Take care here',ok:'What visitors report'}[c[0]],`<p>${esc(c[1])}</p>${stale(c[2])?'<p><b>Older information.</b> Things may have changed, so ask before you go.</p>':''}<small>${esc(c[2][0].toUpperCase()+c[2].slice(1))}, ${link(c[4],c[3])}</small>`):t.s==='DOC'?note('no','info-circle','Check for alerts today',`<p>The Department of Conservation shows closures, slips and storm damage on the page of this track. ${link(t.u,'Open the official page')}</p>`):note('no','info-circle','No recent safety report found',`<p>That does not mean it is safe. Ask ${k==='o'?'at the gate or a local 4x4 club':'the owner or a local hiking club'}, and leave a report after your visit.</p>`)}
 ${pos?note('no','map-2','Approximate position',`<p>${pos}</p>`):''}
 ${exact&&k!=='r'?`<p class="mut">${!t.dr&&WORLD?'Drive there takes you to the pin, which is where the line on the map starts.':t.dr?.[2]==='p'?'Drive there takes you to the parking area closest to the trail.':'Drive there takes you to the road closest to the trail. No parking area is mapped.'} ${k==='o'||t.s==='DOC'?'':'Check with the owner which gate to use.'}</p>`:''}${here?`<p class="mut" id="kmh"></p>`:''}
 <div id="wx"></div>${fire(t.p,t)}<div id="gal"></div>${WORLD?contact(t):''}
 <h3>${t.r.length>1?t.r.length+' routes':'Route'}</h3>
 ${L0&&t.r.length>1&&L0.some(x=>x[0]>=0)?'<p class="mut">Tap a route to see it on the map.</p>':''}
 <ul class="rt">${t.r.map((r,i)=>{const on=L0?.some(x=>x[0]===i)&&t.r.length>1,b=`<span class="n">${esc(r[0])}</span><span class="d">${r[1]?fk(r[1])+' km':'Length not listed'}</span><small>${[r[2]&&r[2]+(r[2]>1?' days':' day'),k!=='r'&&(r[3]||'Not rated')].filter(Boolean).join(', ')}</small>${r[1]&&t.r.length>1?`<div class="bw"><i style="width:${Math.max(3,r[1]/mx*100)}%"></i></div>`:''}`;return`<li>${on?`<button data-r="${i}" aria-pressed="false">${b}</button>`:`<div class="o">${b}</div>`}</li>`}).join('')}</ul>
 ${t.sh?`<p class="mut">Layout: ${esc({Loop:'circular, ends where it starts'}[t.sh]||t.sh.toLowerCase())}.</p>`:''}
 ${t.dh?'<p class="mut">The difficulty is that of the hardest mapped section.</p>':''}${t.hg?`<p class="mut">Officially graded from ${esc(t.r[0][3].toLowerCase())} to ${esc(t.hg.toLowerCase())}. It depends on the section and the season.</p>`:''}${t.s==='DOC'?'<p class="mut">Distance is the length of the line on the map, usually one way.</p>':''}
 ${t.s==='OSM'&&/^Mapped/.test(t.r[0][0])?'<p class="mut">Distance is the length of the mapped path. The full outing may be longer.</p>':''}
${t.part?`<p class="mut">Only ${t.part} km of this trail is on the public map so far, so the line is not the full route.</p>`:''}${L0?.k?.length?'<p class="mut">Short gaps in the mapped route were joined along the nearest mapped path. Follow the signs on the trail.</p>':''}
 ${L0?'':t.ln?'<p class="mut">Loading the line.</p>':'<p class="mut">No public map has the exact line of this trail yet.</p>'}
 ${k==='o'?four(t):''}${t.see0?`<h3>About this trail</h3><p>${esc(t.see0)}</p>`:''}
 <div id="ht"></div>
 ${t.note||t.f.some(f=>['book','guided','private'].includes(f))?`<h3>Good to know</h3>${t.note?`<p>${esc(t.note)}</p>`:''}${t.f.includes('book')?'<p>You need a booking or permit.</p>':''}${t.f.includes('guided')?'<p>Guided walks, or guides are required.</p>':''}${t.f.includes('private')?'<p>On private land. Contact the owner first.</p>':''}`:''}
 ${t.see?`<h3>Along the way</h3><p>${t.see.map(x=>esc(x[0])+({waterfall:' (waterfall)',cave_entrance:' (cave)',viewpoint:' (viewpoint)'}[x[1]]||'')).join(', ')}.</p>`:''}
 <h3>Facilities</h3>${fa.size?`<ul class="fc">${[...fa].map(([f,s])=>`<li>${ic(FAC[f][1])}<span>${FAC[f][0]}${s?`<small>${s}</small>`:''}</span></li>`).join('')}</ul>`:`<p>${exact?'None recorded nearby. Bring your own water and do not count on toilets.':'Not recorded yet. Ask the owner what is there.'}</p>`}
 <h3>Entry fee</h3>${t.fee?`<p>${esc(t.fee[0])}</p><p class="mut">Valid ${esc(t.fee[1])}. ${link(t.fee[2],'See the source')}.</p>`:`<p>${t.f.includes('fee')?'A daily fee applies. ':''}Not found. Ask ${k==='o'?'at the gate':'the owner'}, and carry both cash and a card.</p>`}
 ${camps.length&&k!=='r'?`<h3>Camping nearby</h3>${camps.map(([d,s])=>`<button class="near" data-sp="${SP.indexOf(s)}"><b>${esc(s.n)}</b><span>${d<1?'Under 1':Math.round(d)} km</span><small>${esc(s.fa?.join(', ')||'Facilities not recorded')}</small></button>`).join('')}${exact?'':'<p class="mut">Measured from the approximate pin.</p>'}`:''}
 ${WORLD?outdoors(t,k):''}<h3 id="rep">Hiker reports</h3><div id="rp"></div><div id="rf"></div>
 <p class="mut" style="margin-top:22px">Trail details: ${link(t.u,SRC[t.s])}. Trails change, so check with the owner before you travel. Emergency: ${(CN[t.cc]?.em||[['','112']]).slice(0,3).map(e=>`${esc(e[0])} <a href="tel:${e[1]}">${e[1]}</a>`).join(', ')}.</p></div>`;
 $('hal')&&($('hal').onclick=()=>$('det').querySelector('.nt.warn')?.scrollIntoView({behavior:'smooth',block:'center'}));$('bk').onclick=back;$('shr').onclick=async()=>{const u=location.href;try{if(navigator.share)return await navigator.share({title:t.n,url:u});await navigator.clipboard.writeText(u);say('Link copied')}catch(e){if(e.name!=='AbortError')say('Copy the link from the address bar')}};
 if($('dn'))$('dn').onclick=()=>{mine.done[t.id]?delete mine.done[t.id]:mine.done[t.id]=1;saveMine();const y=!!mine.done[t.id];$('dn').ariaPressed=y;say(y?'Marked as done. You find it under Saved':'No longer marked as done')};
 for(const b of $('det').querySelectorAll('[data-r]'))b.onclick=()=>{sel=sel===+b.dataset.r?null:+b.dataset.r;for(const x of $('det').querySelectorAll('[data-r]'))x.ariaPressed=sel===+x.dataset.r;if(!wide())setSnap('half');pick(t)};
 for(const b of $('det').querySelectorAll('[data-sp]'))b.onclick=()=>goSpot(SP[+b.dataset.sp]);
 bar(t,exact);height(t.h);reports();form();if(APP)extras(t);
}
/* what a driver needs to know */
function four(t){
 if(t.venue)return'<h3>4x4 venue</h3><p>A place with its own 4x4 route. Phone or check the website for the difficulty, the price and whether you must book.</p>';
 const d=dtx(t),v=t.chk&&/Tracks4Africa|Conservation|iOverlander|Portal|Umhambi/.test(t.chk[3]);
 return`<h3>For drivers</h3><ul class="fc">${[t.sf&&['layers-subtract','Surface',t.sf.map(x=>x.replace(/_/g,' ')).join(', ')],t.ford&&['ripple','Water crossings',`${t.ford} mapped. Walk through first if you may, and turn back when it runs strongly.`],t.gx&&['mountain','Hardest part',t.gx],['info-circle','Grade',d?v?'From reports named above':'Worked out from map tags, not checked by a driver':'Nobody has recorded one yet. Ask before you go.']].filter(Boolean).map(x=>`<li>${ic(x[0])}<span>${x[1]}<small>${esc(x[2])}</small></span></li>`).join('')}</ul>
 ${d==='Easy'?'<p class="mut">Easy: usually no trouble in dry weather. A 4x4 is still recommended.</p>':d==='Moderate'?'<p class="mut">Moderate: you need a 4x4 with good clearance. Expect sand, rock or ruts.</p>':d==='Hard'?'<p class="mut">Hard: low range, recovery gear and experience. Go with a second vehicle.</p>':d==='Very hard'?'<p class="mut">Very hard: damage to the vehicle is likely. Experienced drivers in convoy only.</p>':''}
 <p class="mut">Rain can change any grade in an hour. Tell someone your route, carry water and fuel for a day more than you plan, and let your tyres down for sand.</p>`}
function spotPage(){
 const s=spot,k=SK[s.k];if(fg(s))return placePage(s,k);show('det');if(!wide())setSnap('half');
 const nt=T.filter(t=>t.pos==='map'&&kind(t)!=='r'&&Math.abs(t.lat-s.lat)<.2&&Math.abs(t.lon-s.lon)<.25).map(t=>[dist(s.lat,s.lon,t.lat,t.lon),t]).filter(x=>x[0]<15).sort((a,b)=>a[0]-b[0]).slice(0,5);
 $('det').innerHTML=`<div class="hd"><button class="ib" id="bk" aria-label="Back to the list">${ic('arrow-left')}</button><div><h2>${esc(s.n||'Picnic spot')}</h2><p class="mut" style="margin:3px 0 0">${{t:'Campsite',p:'Picnic area'}[k]}${s.pl?', '+esc(s.pl):''}${ab(s)?', '+cn(s):''}</p>${s.nt?.[0]==='warn'?`<span class="hal">${ic('alert-triangle')}${esc(s.nt[1])}</span>`:''}</div></div><div class="pad" style="${kv(k)}">
 ${quick(s)}${s.nt?note(s.nt[0],{warn:'alert-triangle',care:'shield',ok:'shield-check'}[s.nt[0]],esc(s.nt[1]),`<p>${esc(s.nt[2])}</p><small>${esc(s.nt[3])}, ${link(s.nt[5],s.nt[4])}</small>`):''}
 ${`<h3 style="margin-top:14px">Facilities</h3>${s.fa?`<ul class="fc">${s.fa.map(f=>`<li>${ic(CFI[f]||'circle-check')}<span>${esc(f)}</span></li>`).join('')}</ul>`:'<p>Not recorded. Phone ahead and ask about water, toilets and security.</p>'}`}${s.x?`<h3>About this site</h3><p>${esc(s.x)}</p>`:''}${s.ex?`<p>${s.ex.map(esc).join('. ')}.</p>`:''}${s.wild?note('warn','alert-triangle','Wildlife area','<p>Large wild animals may walk through the camp. Most sites have no fence. Stay close to your vehicle or tent after dark and pack all food away.</p>'):''}
 ${k==='t'&&s.s!=='DOC'&&!s.nt?note('no','info-circle','No safety report checked','<p>We have not checked reviews for this campsite. Read recent reviews on Google Maps before you book, and ask about access control at night.</p>'):''}
 ${WORLD?contact(s):''}
 ${nt.length?`<h3>Trails nearby</h3>${nt.map(([d,t])=>`<button class="near" data-t="${esc(t.id)}"><b>${esc(t.n)}</b><span>${d<1?'Under 1':Math.round(d)} km</span><small>${esc([kl(t),dtx(t)].filter(Boolean).join(', ')||'Length not listed')}</small></button>`).join('')}`:''}
 <p class="mut" style="margin-top:20px">Position and facilities: ${s.s==='DOC'?'Department of Conservation Te Papa Atawhai, CC BY':'OpenStreetMap'}.</p></div>`;
 $('bk').onclick=back;for(const b of $('det').querySelectorAll('[data-t]'))b.onclick=()=>go(b.dataset.t);
 bar({...s,near:''},true);fitTo(L.latLng(s.lat,s.lon).toBounds(5000));spots();top_();
}

/* height profile */
function height(h){
 const e=$('ht');if(!e)return;if(!h){e.innerHTML='';return}
 const W=360,Ht=150,l=40,r=6,t=16,b=24,v=h.e,mn=Math.min(...v),mx=Math.max(...v),sp=Math.max(mx-mn,60),lo=mn-(sp-(mx-mn))/2,X=i=>l+i/(v.length-1)*(W-l-r),Y=a=>t+(1-(a-lo)/sp)*(Ht-t-b),p=v.map((a,i)=>X(i).toFixed(1)+' '+Y(a).toFixed(1)).join('L');
 e.innerHTML=`<h3>Height profile</h3><p class="mut">${h.l?esc(h.l)+', ':''}${h.d} km. Climbs ${h.u} m and drops ${h.v} m. Lowest ${mn} m, highest ${mx} m.</p><svg id="hp" viewBox="0 0 ${W} ${Ht}" preserveAspectRatio="none" role="img" aria-label="Height along the trail, from ${mn} to ${mx} metres"><path d="M${l} ${Ht-b}L${p}L${W-r} ${Ht-b}Z" fill="var(--k)" opacity=".16"/><path d="M${p}" fill="none" stroke="var(--k)" stroke-width="2.5" stroke-linejoin="round" vector-effect="non-scaling-stroke"/><path d="M${l} ${Ht-b}H${W-r}" stroke="var(--line)"/><g id="hc" visibility="hidden"><path d="M0 ${t}V${Ht-b}" stroke="var(--ink)" stroke-width="1"/><circle r="4.5" fill="var(--y)" stroke="#1b1f12" stroke-width="1.5"/></g><text x="${l-5}" y="${Y(mx)+4}" text-anchor="end">${mx}</text><text x="${l-5}" y="${Y(mn)+4}" text-anchor="end">${mn}</text><text x="${l}" y="${Ht-7}">0 km</text><text x="${W-r}" y="${Ht-7}" text-anchor="end">${h.d} km</text><text id="hx" x="${W/2}" y="${Ht-7}" text-anchor="middle" style="fill:var(--ink)"></text></svg><p class="mut">Heights come from satellite data, so sharp peaks read low.</p>`;
 const s=$('hp');s.onpointermove=s.onpointerdown=q=>{const x=s.getBoundingClientRect(),i=Math.max(0,Math.min(v.length-1,Math.round(((q.clientX-x.left)/x.width*W-l)/(W-l-r)*(v.length-1))));$('hc').setAttribute('visibility','visible');$('hc').firstChild.setAttribute('transform',`translate(${X(i)})`);$('hc').lastChild.setAttribute('cx',X(i));$('hc').lastChild.setAttribute('cy',Y(v[i]));$('hx').textContent=`${v[i]} m at ${(h.d*i/(v.length-1)).toFixed(1)} km`};
}

/* reports */
const avg=(a,k)=>{const v=a.map(x=>x[k]).filter(Boolean);return v.length?(v.reduce((x,y)=>x+y)/v.length).toFixed(1):null};
const pics=x=>(Array.isArray(x.ph)?x.ph:[]).filter(i=>typeof i==='string'&&/^[\w.-]+$/.test(i)).slice(0,4);
function reports(){
 if(!cur||!$('rp'))return;const a=reps.get(cur.id)||[],s=avg(a,'s'),c=avg(a,'c');
 $('rp').innerHTML=(a.length?`<div class="sg"><div><b>${s||'–'}</b>Safety out of 5</div><div><b>${c||'–'}</b>Cleanliness out of 5</div></div>`:`<p>${dbState==='wait'?'Loading reports.':guest()?'No reports yet.':'No reports yet. Yours would be the first.'}</p>`)+a.map(x=>`<div class="cm"><b>${esc(names[x.u]?.name||'A hiker')}</b> <span class="mut">${esc(x.w?'visited '+x.w:String(x.at).slice(0,10))}</span><p class="mut">${[x.s&&'Safety '+x.s,x.c&&'Cleanliness '+x.c,x.d&&'Felt '+x.d.toLowerCase()].filter(Boolean).map(esc).join(', ')}</p>${Array.isArray(x.g)&&x.g.length?`<p><b>${x.g.map(esc).join(', ')}</b></p>`:''}${x.x?`<p>${esc(x.x)}</p>`:''}${pics(x).length?`<div class="ph">${pics(x).map(i=>`<img data-ph="${esc(i)}" ${APP?'':`src="/_blob/${esc(i)}"`} alt="Photo from this report" loading="lazy">`).join('')}</div>`:''}${x.u===uid?`<button class="link" data-del="${esc(x.id)}">Delete my report</button>`:''}</div>`).join('');
 if(APP)for(const i of $('rp').querySelectorAll('[data-ph]'))photoDB.get(i.dataset.ph).then(b=>b&&(i.src=URL.createObjectURL(b))).catch(()=>{});
 for(const b of $('rp').querySelectorAll('[data-del]'))b.onclick=async()=>{if(b.dataset.ok){b.disabled=true;try{await write({posts:{[b.dataset.del]:{x:1,ph:[],gone:true}}})}catch{b.disabled=false;b.textContent='Could not delete. Try again'}}else{b.dataset.ok=1;b.textContent='Tap again to delete'}};
}
async function small(f){const b=await createImageBitmap(f),k=Math.min(1,1600/Math.max(b.width,b.height)),c=document.createElement('canvas');c.width=b.width*k;c.height=b.height*k;c.getContext('2d').drawImage(b,0,0,c.width,c.height);return new Promise((y,n)=>c.toBlob(x=>x?y(x):n(Error('photo')),'image/jpeg',.82))}
const guest=()=>dbState!=='ok'&&!APP;
/* visitors cannot save into the page, so their feedback goes out as a WhatsApp message */
const waBtn=(id,l)=>`<a class="b p" id="${id}" target="_blank" rel="noopener" href="https://wa.me/">${ic('share-2')}${l}</a>`;
function wa(e,m,txt){const a=e.currentTarget;if(!txt){e.preventDefault();return}a.href='https://wa.me/?text='+encodeURIComponent(txt);m.innerHTML='WhatsApp should open so that you can choose a chat. If it does not, copy this text:<textarea readonly rows="6" aria-label="Your message"></textarea>';m.querySelector('textarea').value=txt;m.querySelector('textarea').onfocus=e=>e.target.select()}
const repText=(d,t)=>[`Voetpad report: ${t.n}`,[t.near,t.p].filter(Boolean).join(', '),d.w&&`Visited: ${d.w}`,d.s&&`Safety: ${d.s} out of 5`,d.c&&`Cleanliness: ${d.c} out of 5`,d.d&&`Difficulty: ${d.d}`,d.g.length&&`Found: ${d.g.join(', ')}`,(d.x||'').trim()&&`Comment: ${d.x.trim()}`].filter(Boolean).join('\n');
function form(){
 if(!cur||!$('rf'))return;
 if(dbState==='wait'){$('rf').innerHTML='';return}
 draft=draft||{g:[],w:new Date().toLocaleDateString('en-CA')};
 const five=(k,l,a,b)=>`<fieldset><legend>${l}</legend><div class="r5" data-k="${k}">${[1,2,3,4,5].map(n=>`<button type="button" data-v="${n}" aria-pressed="${draft[k]===n}">${n}</button>`).join('')}</div><span class="mut">1 is ${a}, 5 is ${b}</span></fieldset>`;
 $('rf').innerHTML=`<form id="rform">${five('s','How safe did it feel?','unsafe','very safe')}${five('c','How clean was it?','dirty','spotless')}
 <label>How hard was it?<select id="rd"><option value="">Choose</option>${['Easy','Moderate','Hard'].map(d=>`<option${draft.d===d?' selected':''}>${d}</option>`).join('')}</select></label>
 <fieldset><legend>What did you find?</legend><div class="tg">${TAGS.map(g=>`<button type="button" aria-pressed="${draft.g.includes(g)}">${g}</button>`).join('')}</div></fieldset>
 <label>Date of your visit<input type="date" id="rw" value="${esc(draft.w)}"></label>
 <label>Comment<textarea id="rx" rows="4" maxlength="1500" placeholder="Path condition, water, toilets, litter, anything unsafe">${esc(draft.x||'')}</textarea></label>
 ${assets&&!guest()?'<label>Photos, up to 4<input type="file" id="rph" accept="image/*" multiple></label>':''}
 <div>${guest()?waBtn('rs','Send on WhatsApp'):`<button class="b p" id="rs">${APP?'Save report':'Post report'}</button>${APP?' '+waBtn('ws','Send on WhatsApp').replace('b p','b'):''}`}</div><div id="rm" role="status"></div><span class="mut">${guest()?'Send it to the person who shared this app with you. You can add photos in WhatsApp.':APP?'Save keeps the report on this phone only. Send it on WhatsApp too, so that we get your feedback.':'Everyone who can open this page sees your name, report and photos.'}</span></form>`;
 const f=$('rform');
 for(const d of f.querySelectorAll('.r5'))d.onclick=e=>{const b=e.target.closest('button');if(!b)return;const v=+b.dataset.v;draft[d.dataset.k]=draft[d.dataset.k]===v?0:v;for(const x of d.children)x.ariaPressed=+x.dataset.v===draft[d.dataset.k]};
 f.querySelector('.tg').onclick=e=>{const b=e.target.closest('button');if(!b)return;const g=b.textContent,i=draft.g.indexOf(g);i<0?draft.g.push(g):draft.g.splice(i,1);b.ariaPressed=i<0};
 $('rd').onchange=e=>draft.d=e.target.value;$('rw').onchange=e=>draft.w=e.target.value;$('rx').oninput=e=>draft.x=e.target.value;
 if(APP)$('ws').onclick=e=>{const d=draft;if(!d.s&&!d.c&&!d.g.length&&!(d.x||'').trim()){e.preventDefault();$('rm').textContent='Add a rating, a tag or a comment first.';return}wa(e,$('rm'),repText(d,cur))};
 if(guest()){f.onsubmit=e=>e.preventDefault();$('rs').onclick=e=>{const d=draft;if(!d.s&&!d.c&&!d.g.length&&!(d.x||'').trim()){e.preventDefault();$('rm').textContent='Add a rating, a tag or a comment first.';return}wa(e,$('rm'),repText(d,cur))};return}
 f.onsubmit=async e=>{e.preventDefault();const d=draft,t=cur,fs=[...($('rph')?.files||[])].slice(0,4);if(!d.s&&!d.c&&!d.g.length&&!(d.x||'').trim()&&!fs.length){$('rm').textContent='Add a rating, a tag, a photo or a comment first.';return}
  $('rs').disabled=true;$('rm').textContent=fs.length?'Uploading photos':'Posting';
  try{const ph=[];for(const x of fs){let b;try{b=await small(x)}catch{throw{photo:'One photo could not be read. Choose a JPG or PNG.'}}try{ph.push((await assets.upload(b)).id)}catch(er){throw{photo:er?.message||'The photo did not upload.'}}}
   const id='p'+Date.now().toString(36)+Math.random().toString(36).slice(2,6);await write({posts:{[id]:{t:t.id,s:d.s||0,c:d.c||0,d:d.d||'',g:d.g,w:d.w||'',x:(d.x||'').trim(),ph,at:new Date().toISOString(),gone:false}}});draft=null;if(cur===t){form();$('rm').textContent='Posted. Thank you.'}}
  catch(er){if(!$('rs'))return;$('rs').disabled=false;$('rm').textContent=er?.photo||(er?.code==='invalid_argument'?'':'That did not save. Check your signal and try again.');if(er?.code==='invalid_argument'||er?.code==='permission_denied'){dbState='read';form();$('rm').textContent='You cannot save here, but you can send your report on WhatsApp.'}}};
}

/* shared data: one document per hiker in "reviews" */
let chain=Promise.resolve();
function write(patch){const run=async()=>{const r=db.doc('reviews/'+uid),s=await r.get();if(s.exists)return r.update(patch);if(s.metadata.fromCache)throw{code:'unavailable'};return r.set({posts:{},adds:{},...patch})};chain=chain.catch(()=>{}).then(run);return chain}
async function saveMine(){ls.s('mine',mine);if(!db||!uid)return;try{await db.doc('data/users/'+uid+'/mine').set({fav:mine.fav,done:mine.done})}catch{}}
const AKA=[[/faerie/,'fairy fairie'],[/wolwespruit/,'wolvespruit wolwe spruit'],[/gqeberha|port elizabeth/,'gqeberha port elizabeth pe'],[/paarl mountain/,'paarlberg paarl rock bretagne'],[/moreleta/,'moreletakloof moreletta'],[/klapperkop/,'fort klapperkop'],[/tswaing/,'pretoria saltpan crater soutpan'],[/johannesburg botanical/,'emmarentia dam'],[/lower tokai/,'tokai forest'],[/seven dams/,'7 dams'],[/st georges|saint georges/,'st georges saint georges'],[/kirstenbosch/,'botanical garden'],[/settlers park/,'baakens valley']];
const z=t=>{t.z=fold([t.n,t.area,t.near,t.p,WORLD?cn(t):'',isK(t,'o')?'4x4 4wd':'',...t.r.map(r=>r[0])].join(' '));for(const[r,x]of AKA)if(r.test(t.z))t.z+=' '+x;return t};
function merge(){
 reps=new Map();const add=[];
 for(const s of docs){const d=s.data()||{};
  for(const[id,p]of Object.entries(d.posts||{})){if(!p||p.gone||!p.t)continue;(reps.get(p.t)||reps.set(p.t,[]).get(p.t)).push({...p,id,u:s.id})}
  for(const[id,a]of Object.entries(d.adds||{})){if(!a||typeof a.n!=='string')continue;const p=PL.find(p=>p[0]===a.t);if(!p)continue;add.push({id:'u-'+id.replace(/[^a-z0-9-]/gi,''),n:a.n,lat:p[1],lon:p[2],p:a.p||'',near:p[0],area:'',k:['h','r','c'].includes(a.y)?a.y:'h',r:[['Full trail',+a.k||null,null,['Easy','Moderate','Hard'].includes(a.d)?a.d:'']],s:'U',pos:'town',sh:'',f:[],u:'',note:String(a.o||'')})}}
 for(const a of reps.values())a.sort((x,y)=>String(y.at).localeCompare(String(x.at)));
 T=T.filter(t=>t.s!=='U').concat(add.map(z)).sort((a,b)=>CO(a.n,b.n));
}
async function live(){
 const c=APP?{use:async n=>n==='db'?localDB:n==='assets'?photoDB:{id:async()=>'me',can:async()=>true,canEdit:async()=>true,profiles:async()=>({me:{name:'You'}})}}:self.claude;
 if(!c?.use){dbState='off';reports();form();return}
 const gave=setTimeout(()=>{if(dbState==='wait'){dbState='off';reports();form()}},6000);
 c.use('assets').then(a=>{assets=a;if(a)form()}).catch(()=>{});
 [db,usr]=await Promise.all([c.use('db'),c.use('user')]);
 uid=usr?await usr.id():null;clearTimeout(gave);
 if(!db){dbState='off';reports();form();return}
 const can=usr?await usr.can('data.write').catch(()=>null):null;
 dbState=uid?'ok':'read';if(can===false&&!(await usr.canEdit()))dbState='ok';
 db.collection('reviews').onSnapshot(async s=>{docs=s.docs;merge();if(cur)cur=T.find(t=>t.id===cur.id)||cur;apply(1);reports();try{const p=await usr?.profiles(docs.map(d=>d.id));if(p){names=p;reports()}}catch{}},()=>{dbState='off';reports();form()});
 if(uid)try{const s=await db.doc('data/users/'+uid+'/mine').get();if(s.exists){const d=s.data();mine={fav:{...d.fav,...mine.fav},done:{...d.done,...mine.done}};ls.s('mine',mine);if(tab==='saved')apply(1)}}catch{}
 form();if(!cur&&!spot)route();
}

/* tabs */
const TABS=[['explore','Explore','map-2'],['saved','Saved','heart'],['safety','Safety','shield'],['add','Add','plus']];
$('tabs').innerHTML=TABS.map(t=>`<button data-tab="${t[0]}">${ic(t[2])}${t[1]}</button>`).join('');
$('tabs').onclick=e=>{const b=e.target.closest('button');if(b)setTab(b.dataset.tab)};
function setTab(t){
 tab=t;only=null;if(location.hash.startsWith('#t-')||location.hash==='#place')history.replaceState(null,'',location.pathname+location.search+'#trails');cur=spot=null;ly.sel?.clearLayers();
 for(const b of $('tabs').children)b.dataset.tab===t?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current');
 if(t==='safety'||t==='add'){show('pane');t==='safety'?safety():add();if(!wide())setSnap('full')}else{show('list');if(!wide()&&snap!=='half')setSnap('half');apply();if(t==='saved'&&base.length)fitTo(L.latLngBounds(base.map(t=>[t.lat,t.lon])).pad(.1),{maxZoom:11})}
 top_();
}
function safety(){
 if(WORLD)return worldSafety();
 const w=T.filter(t=>lvl(t)==='warn');
 $('pane').innerHTML=`<div class="pad"><h2>Safety</h2>
 ${note('warn','alert-triangle','Festive season warning','<p>On 22 December 2026 SANParks asked visitors to national parks to be extra careful of muggings and car break-ins. It named Lion\'s Head and The Glen in Cape Town. Hike in a group, carry few electronics, and lock your car in a marked parking area.</p><small><a href="https://za.headtopics.com/news/south-african-national-parks-warn-visitors-of-rising-crime-90945895" target="_blank" rel="noopener">The Citizen, via Head Topics</a></small>')}
 <h3>In an emergency</h3><dl>${[['Any cellphone','112','112'],['Ambulance and rescue','10177','10177'],['Police','10111','10111'],['Mountain rescue, Western Cape','021 937 0300','0219370300'],['Table Mountain National Park','086 110 6417','0861106417'],['Crime on Table Mountain','021 480 7700','0214807700'],['Mountain rescue, KwaZulu-Natal','0800 205 334','0800205334'],['Mountain rescue, Gauteng','074 125 1385','0741251385'],['Mountain rescue, Eastern Cape','041 585 1555','0415851555']].map(r=>`<dt>${r[0]}</dt><dd><a href="tel:${r[2]}">${r[1]}</a></dd>`).join('')}</dl>
 <p class="mut">Rescue numbers from the Mountain Club of South Africa, January 2026. Say it is a mountain rescue emergency.</p>
 <h3>Trails with a safety alert</h3>${w.map(t=>`<button class="near" data-t="${esc(t.id)}"><b>${esc(t.n)}</b><small>${esc(where(t))}</small></button>`).join('')}
 <h3>Before you go</h3><p>Hike in a group of at least four. Tell someone your route and when you will be back. Take water, a warm layer, a charged phone and a torch. Stay off quiet city trails at dawn, dusk and night. Turn back if the weather changes.</p>
 <h3>Fire season</h3><p>In the Western Cape veld burns mostly in the dry summer, from about October to March and now often longer. In the summer-rainfall provinces it burns mostly in the dry winter. Red and orange days on the fire danger rating mean no open fires at all.</p><p><a class="b" href="https://www.weathersa.co.za" target="_blank" rel="noopener">${ic('flame')}Weather warnings and fire danger</a></p>
 <h3>How safety notes are checked</h3><p>We read news, park notices and recent visitor reviews for the busiest places, and show the date and source on each trail. Most trails have no note yet. Your reports help to fill that gap.</p></div>`;
 for(const b of $('pane').querySelectorAll('[data-t]'))b.onclick=()=>{tab='explore';for(const x of $('tabs').children)x.dataset.tab===tab?x.setAttribute('aria-current','page'):x.removeAttribute('aria-current');apply();go(b.dataset.t)};
}
function add(){
 $('pane').innerHTML=`<div class="pad"><h2>Add a missing trail</h2><p class="mut">${guest()?'Send us the details and we will look at adding it to the map.':`It appears on the map for everyone who uses this ${APP?'phone':'page'}.`}</p>
 <form id="add"><label>Trail name<input id="an" maxlength="80" required></label><label>Type<select id="ay"><option value="h">Hiking or walking</option><option value="r">Running</option><option value="c">Cycling</option>${WORLD?'<option value="o">4x4 track</option>':''}</select></label>
 <label>Nearest town<input id="at" list="towns" required autocomplete="off"></label><label>Distance in km<input id="ak" type="number" min="0.1" max="1000" step="0.1" inputmode="decimal"></label>
 <label>Difficulty<select id="ad"><option value="">Not sure</option><option>Easy</option><option>Moderate</option><option>Hard</option>${WORLD?'<option>Very hard</option>':''}</select></label>
 <label>Anything people should know<textarea id="ao" rows="3" maxlength="600"></textarea></label><div>${guest()?waBtn('as','Send on WhatsApp'):'<button class="b p">Save trail</button>'+(APP?' '+waBtn('as','Send on WhatsApp').replace('b p','b'):'')}</div><div id="am" role="status"></div></form>
 <h3>Tell us what you think</h3><p class="mut">What works, what does not, and what is missing? Tell us which phone you use too.</p><form id="fb"><label>Your feedback<textarea id="fx" rows="4" maxlength="1500"></textarea></label><div>${waBtn('fs','Send on WhatsApp')}</div><div id="fm" role="status"></div></form>
 <h3>Reading the map</h3><p>A green circle groups several trails: tap it to zoom in. A filled pin has a mapped position. A white pin with a coloured edge is approximate, placed on the nearest town or reserve. A red dot on a pin means there is a safety alert. Yellow lines show the trail you opened. Peaks show their height in metres. Small dashed lines are other mapped paths.</p>
 <h3>Where the information comes from</h3><p class="mut">Trail lines, campsites, picnic spots, roads, reserves, toilets, water points and peaks come from OpenStreetMap contributors (ODbL). Other facts come from SANParks, CapeNature, SAFCOL, the City of Cape Town, the Magaliesberg Biosphere, Wolwespruit, parkrun and trail directories, checked in December 2026. Safety notes name their own source. Height profiles use Waymarked Trails. Hill shading from Natural Earth.${WORLD?' Outside South Africa: trails, 4x4 tracks and campsites from OpenStreetMap contributors. Fishing and hunting places come from the same public map, and the well-known waters from the guides named on each page. New Zealand walks, bike tracks, campsites, 4WD roads, hunting areas and the Taupō fishery: Crown Copyright, Department of Conservation Te Papa Atawhai, 2026 (CC BY). World map: OpenFreeMap, OpenMapTiles and OpenStreetMap contributors. Heights: Terrain Tiles on AWS (Mapzen, SRTM, LINZ and others).':''} Icons by Tabler. Trails change and close, so confirm with the owner before you travel.</p></div>`;
 $('fb').onsubmit=e=>e.preventDefault();$('fs').onclick=e=>{const x=$('fx').value.trim();if(!x){e.preventDefault();$('fm').textContent='Write something first.';return}wa(e,$('fm'),'Voetpad feedback:\n'+x)};
 if(guest()||APP)$('as').onclick=e=>{const n=$('an').value.trim(),w=$('at').value.trim();if(!n||!w){e.preventDefault();$('am').textContent='Fill in the trail name and the nearest town.';return}wa(e,$('am'),['Voetpad, missing trail: '+n,'Type: '+$('ay').selectedOptions[0].textContent,'Nearest town: '+w,$('ak').value&&'Distance: '+$('ak').value+' km',$('ad').value&&'Difficulty: '+$('ad').value,$('ao').value.trim()&&'Notes: '+$('ao').value.trim()].filter(Boolean).join('\n'))};
 $('add').onsubmit=async e=>{e.preventDefault();const p=PL.find(p=>fold(p[0])===fold($('at').value.trim()));
  if(!p){$('am').textContent='Choose a town from the list.';return}
  if(guest())return;
  const c=T.filter(t=>t.s!=='U').reduce((a,t)=>{const d=dist(p[1],p[2],t.lat,t.lon);return d<a[0]?[d,t.p]:a},[1e9,'']);$('am').textContent='Saving';
  try{await write({adds:{['a'+Date.now().toString(36)]:{n:$('an').value.trim(),t:p[0],p:c[1],y:$('ay').value,k:+$('ak').value||0,d:$('ad').value,o:$('ao').value.trim(),at:new Date().toISOString()}}});e.target.reset();$('am').textContent='Saved. It is now on the map.'}catch{$('am').textContent='That did not save. Check your signal and try again.'}};
}

/* layers, search and filters */
function layers(){
 $('lay').innerHTML=Object.entries(K).map(([k,v])=>`<button class="ch" data-k="${k}" aria-pressed="${!!lay[k]}" style="${kv(k)}">${ic(v[1])}${v[0]}</button>`).join('');
 $('lay').onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.k;lay[k]=lay[k]?0:1;b.ariaPressed=!!lay[k];self.nearLay?.(k,lay[k]);ls.s('layers',lay);only=null;if(tab!=='explore'||cur||spot)setTab('explore');else apply()};
}
let qt;$('q').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>{F.q=e.target.value.trim();only=null;if(tab!=='explore'||cur||spot)setTab('explore');else apply();top_();if(F.q&&view.length+pointList.length&&view.length<250)fit()},240)};
$('q').onkeydown=e=>{if(e.key==='Enter')e.target.blur()};
function fit(){const a=near?view.slice(0,12):base.length?base:pointList.slice(0,60);if(a.length)fitTo(L.latLngBounds(a.map(t=>[t.lat,t.lon])).pad(.06),{maxZoom:12})}
function filters(){
 const f=$('fd'),opt=(id,l,k,o)=>`<label>${l}<select id="${id}">${o.map(x=>`<option value="${esc(x[0])}"${F[k]===x[0]?' selected':''}>${esc(x[1])}</option>`).join('')}</select></label>`;
 f.innerHTML=`<div class="fl" role="dialog" aria-label="Filters"><div class="fh"><h2>Filters</h2><button class="ib" id="fx" aria-label="Close filters">${ic('x')}</button></div><div class="bd">
 <fieldset><legend>Difficulty</legend><div class="tg" id="ddx">${[['','Any'],['Easy','Easy'],['Moderate','Moderate'],['Hard','Hard'],...(WORLD?[['Very hard','Very hard']]:[])].map(d=>`<button type="button" data-v="${d[0]}" aria-pressed="${F.d===d[0]}">${d[1]}</button>`).join('')}</div></fieldset>
 ${opt('fk','Distance','k',[['','Any distance'],['0-5','Under 5 km'],['5-10','5 to 10 km'],['10-20','10 to 20 km'],['20-9999','Over 20 km']])}${opt('ft','Time','t',[['','Any'],['day','Day trails'],['multi','Overnight trails']])}
 ${WORLD?opt('fy','Country','y',[['','All countries'],...CI.map(c=>[c.cc,c.n])]):''}${opt('fp',WORLD?'Province or region':'Province','p',[['',WORLD?'All':'All provinces'],...[...new Set(T.filter(t=>!F.y||(t.cc||'za')===F.y).map(t=>t.p))].filter(Boolean).sort().map(p=>[p,p])])}<label>Closest to<input id="fn" list="towns" placeholder="Type a town" autocomplete="off" value="${esc(F.n)}"></label>
 <fieldset><legend>Must have</legend><div class="tg" id="ck">${CK.map(c=>`<button type="button" data-k="${c[0]}" aria-pressed="${!!F.on[c[0]]}">${c[1]}</button>`).join('')}</div></fieldset></div>
 <div class="ft"><button class="b" id="fz">Clear</button><button class="b p" id="fg"></button></div></div>`;f.hidden=false;
 const count=()=>{near=F.n?PL.find(p=>fold(p[0])===fold(F.n.trim())):null;const n=T.filter(pass).length;$('fg').textContent=n?`Show ${n.toLocaleString('en-ZA')} trails`:'No trails match'};
 const close=()=>{f.hidden=true;f.innerHTML='';only=null;if(tab!=='explore'||cur||spot)setTab('explore');else apply();top_();if(F.p||near)fit();else if(F.y)fitTo(cbox(F.y));else if(!F.q)inView()};
 $('ddx').onclick=e=>{const b=e.target.closest('button');if(!b)return;F.d=b.dataset.v;for(const x of $('ddx').children)x.ariaPressed=x===b;count()};
 $('ck').onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.k;F.on[k]=!F.on[k];b.ariaPressed=!!F.on[k];count()};
 for(const[i,k]of[['fp','p'],['fk','k'],['ft','t'],['fn','n']])$(i).oninput=e=>{F[k]=e.target.value;count()};
 if(WORLD)$('fy').oninput=e=>{F.y=e.target.value;F.p='';if(F.y)Promise.resolve(list(F.y)).then(()=>{if(!$('fy'))return;filters()});else filters()};
 $('fz').onclick=()=>{wipe(1);filters()};$('fx').onclick=$('fg').onclick=close;f.onclick=e=>{if(e.target===f)close()};f.onkeydown=e=>{if(e.key==='Escape')close()};tab==='explore'||(tab='explore',setTab('explore'));count();$('fx').focus();
}
$('fb').onclick=filters;
function wipe(q){Object.assign(F,{y:'',p:'',d:'',k:'',t:'',n:'',on:{}});if(!q){F.q='';$('q').value=''}only=null;near=null}
$('clr').onclick=()=>{wipe();apply()};
$('home').onclick=()=>{wipe();self.nearOff?.();setTab('explore');fitTo(HOME)};
$('rows').onclick=e=>{const b=e.target.closest('button');if(!b)return;b.dataset.id?go(b.dataset.id):(sc=$('sc').scrollTop,goSpot(SP[+b.dataset.sp]))};
$('more').onclick=()=>{shown+=60;rows()};
addEventListener('hashchange',route);
addEventListener('claude:export',e=>e.detail.setRows('#rows',view.map(t=>({Trail:t.n,Type:K[kind(t)][0],Where:where(t),Distance:kl(t),Difficulty:dtx(t)||'Not rated',Safety:t.chk?.[1]||'',Fee:t.fee?.[0]||'',Source:t.u}))));
/*APPCODE*/
/*WORLDCODE*/
async function start(st){
 const get=async f=>{const r=await fetch(f);if(!r.ok)throw Error(f);return r.json()};
 layers();topH();setSnap('half');show('list');
 try{[T,PL]=await(WORLD?worldStart(get):Promise.all(['trails.json','places.json'].map(get)))}catch(e){console.warn('load',e);$('cnt').textContent='The trails could not load';$('sub').textContent='Check your signal and reload.';return}
 T.forEach(z);$('towns').innerHTML=PL.map(p=>`<option value="${esc(p[0])}">`).join('');
 if(st?.F){Object.assign(F,st.F);$('q').value=F.q||''}
 initMap();paintH();for(const b of $('tabs').children)if(b.dataset.tab==='explore')b.setAttribute('aria-current','page');
 $('fab').innerHTML=APP?`${WORLD?`<button class="ib" id="wc" aria-label="Choose a country">${ic('world')}</button>`:''}<button class="ib" id="tl" aria-label="Change map style" aria-pressed="false">${ic('stack-2')}</button><button class="nm" id="gps" aria-pressed="false">${ic('current-location')}<span>Near me</span></button>`:`<button class="ib" id="zi" aria-label="Zoom in">${ic('plus')}</button><button class="ib" id="zo" aria-label="Zoom out">${ic('minus')}</button>`;
 if(APP)appStart();else{$('zi').onclick=()=>map.zoomIn(1);$('zo').onclick=()=>map.zoomOut(1)}
 apply();
 if(WORLD)worldReady();else Promise.all([get('lines.json'),get('spots.json'),get('peaks.json')]).then(([l,s,p])=>{for(const x of l){const g=x.l.map(q=>[q[0],dec(q[1])]);g.k=(x.k||[]).map(q=>[q[0],dec(q[1])]);g.b=L.latLngBounds(g.flatMap(q=>q[1]));LN.set(x.id,g)}SP=s;for(const x of SP)x.z=fold(x.n||'picnic');PK=p;labels();if(cur){detail();pick(cur)}else apply(1);lines()}).catch(()=>say('Some map layers did not load'));
 route();if(st?.draft&&cur){draft=st.draft;form()}
 live().catch(()=>{dbState='off';reports();form()});
}
const hot=self.claude?.hot;hot?.snapshot?.(()=>({F,draft}));
hot?.ready?hot.ready(start):start(hot?.data);
}
