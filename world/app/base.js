/* light topographic base map, drawn from OpenStreetMap data packed in m/ */
/* the drawing itself, which runs in a background worker when the phone can, so the map stays smooth */
const BMcore=(BP,onl)=>{
 const C={land:'#fdfdfb',nb:'#f4f4f1',sea:'#cfe8f7',w:'#bee3fb',wl:'#8cc6e8',riv:'#86c5cf',u:'#e4e4e2',k:'#dfecc9',g:'#e4efd0',gl:'#b9cf98',f:'#edf3e1',s:'#f6efdc',v:'#e3f0ee',b4:'#8d8d8d',b6:'#b4b4b4',r1:'#8a8d90',r2:'#a3a6a8',r3:'#b7b9ba',r4:'#cbc8c2',r5:'#dad8d4',path:'#b98f5a'};
 let O=null,shade=null;const cache=new Map(),labs=new Map();
 const DEC=(s,ring)=>{const o=[];for(const f of s.split('#')){if(!f)continue;const rs=[];let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const q of (ring?f.split(' '):[f])){const p=[];let i=0,x=0,y=0;const n=()=>{let r=0,h=0,c;do{c=q.charCodeAt(i++);c=(c===33?92:c)-63;r|=(c&31)<<h;h+=5}while(c>=32);return r&1?~(r>>1):r>>1};while(i<q.length){x+=n();y+=n();p.push(x,y);if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>d)d=y}rs.push(p)}rs.b=[a,b,c,d];o.push(rs)}return o};
 const RING='lzwugkfsv';
 const parse=(j,ox,oy,res)=>{const o={ox,oy,res,L:{}};for(const k in j){if(k==='t'||k==='i'||k==='o')continue;o.L[k]=j[k]===1?1:DEC(j[k],RING.includes(k)&&k.length===1)}return o};
 const get=u=>fetch(u).then(r=>{if(!r.ok)throw Error(u);return r.json()});
 const load=(u,ox,oy,res,lk)=>{let p=cache.get(u);if(p){cache.delete(u);cache.set(u,p);return p}p=get(u).then(j=>{if(lk&&j.t){labs.set(lk,j.t);onl()}return parse(j,ox,oy,res)});p.catch(()=>cache.delete(u));cache.set(u,p);if(cache.size>42){const k=cache.keys().next().value;cache.delete(k)}return p};
 const ready=Promise.all([get(BP+'m/o.json').then(j=>{labs.set('o',j.t);O=parse(j,...j.o);O.i=j.i;onl()}),new Promise(y=>{fetch(BP+'shade.jpg').then(r=>r.blob()).then(b=>createImageBitmap(b)).then(i=>{shade=i;y()},()=>y())})]);
 const mx=l=>(l+180)/360*256,my=l=>(1-Math.asinh(Math.tan(l*Math.PI/180))/Math.PI)/2*256,SB=[mx(15),my(-21.5),mx(35),my(-35.5)];
 function draw(g,z,X,Y,srcs){ // tile origin in z8 units
  const n=2**(z-8),px=256*n,x0=X/n,y0=Y/n,w=1/n;
  const T=s=>({k:px/s.res,dx:(s.ox-x0)*px,dy:(s.oy-y0)*px,a:(x0-s.ox-.02*w)*s.res,b:(y0-s.oy-.02*w)*s.res,c:(x0+w*1.02-s.ox)*s.res,d:(y0+w*1.02-s.oy)*s.res});
  const path=(ks,close)=>{let any=false;g.beginPath();for(const s of srcs){const t=T(s);for(const k of ks){const F=s.L[k];if(!F||F===1)continue;for(const f of F){const b=f.b;if(b[2]<t.a||b[0]>t.c||b[3]<t.b||b[1]>t.d)continue;any=true;for(const p of f){g.moveTo(p[0]*t.k+t.dx,p[1]*t.k+t.dy);for(let i=2;i<p.length;i+=2)g.lineTo(p[i]*t.k+t.dx,p[i+1]*t.k+t.dy);if(close)g.closePath()}}}}return any};
  const fill=(k,c)=>{if(path(k,1)){g.fillStyle=c;g.fill('evenodd')}},line=(k,c,wd,dash)=>{if(path(k,RING.includes(k[0])&&k[0].length===1)){g.strokeStyle=c;g.lineWidth=wd;g.setLineDash(dash||[]);g.stroke();g.setLineDash([])}};
  g.lineJoin=g.lineCap='round';g.fillStyle=C.sea;g.fillRect(0,0,256,256);
  const full=srcs.some(s=>s.L.l===1);g.save();
  if(full){g.fillStyle=C.land;g.fillRect(0,0,256,256)}else if(path(['l'],1)){g.fillStyle=C.land;g.fill('evenodd');g.clip('evenodd')}
  fill(['f'],C.f);fill(['g'],C.g);fill(['k'],C.k);fill(['s'],C.s);fill(['v'],C.v);
  if(z>8)line(['g'],C.gl,z<11?.8:1.1);fill(['u'],C.u);
  if(shade&&z<13){const q=2**z/256*256,k=shade.width/(SB[2]-SB[0]),gx=X*256/ (2**z)*1,gy=Y*256/(2**z),gw=256/(2**z);g.globalCompositeOperation='multiply';g.globalAlpha=z<8?1:z<9?.95:z<10?.85:z<11?.65:z<12?.45:.25;g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
   const sx=(gx-SB[0])*k,sy=(gy-SB[1])*k,sw=gw*k,cx=Math.max(0,sx),cy=Math.max(0,sy),ex=Math.min(shade.width,sx+sw),ey=Math.min(shade.height,sy+sw);if(ex>cx&&ey>cy)g.drawImage(shade,cx,cy,ex-cx,ey-cy,(cx-sx)/sw*256,(cy-sy)/sw*256,(ex-cx)/sw*256,(ey-cy)/sw*256);g.globalCompositeOperation='source-over';g.globalAlpha=1}
  fill(['z'],C.nb);g.restore();
  if(z>=12){line(['q'],C.riv,z<14?.6:.9);line(['c'],C.wl,z<14?.8:1.2)}
  if(z>=7)line(['r'],C.riv,z<9?.7:z<11?1:z<13?1.5:2.2);fill(['w'],C.w);if(z>=12)line(['w'],C.wl,.7);
  if(z>=8)line(['b6'],C.b6,.9,[6,4]);line(['b4'],C.b4,z<8?.9:1.2,[8,3,2,3]);
  if(z>=10)line(['9'],'#a9a4a4',1,z>=12?[7,4]:[]);
  if(z>=15)line(['x'],'#b39c80',1);
  if(z>=12.5){line(['7'],C.path,z<14?.6:1,[5,3]);line(['8'],C.path,z<14?.8:1.3,[3,2.5])}
  const W={5:[10,.6,.9,1.5,2.6,5,8],4:[9,.7,1.1,1.9,3.4,6,9],3:[7,.7,1.4,2.3,4,7,11],2:[6,.8,1.7,2.8,5,8,12],1:[5,1.1,2.4,3.6,6,9,14]},wd=k=>{const a=W[k];return z<=9?z<a[0]?0:a[1]+(z>7?.3:0):z<=11?a[2]:z===12?a[3]*.85:z===13?a[3]:z===14?a[4]:z===15?a[5]:a[6]};
  if(z>=13){const r=z===13?.9:z===14?2.2:z===15?4:7;if(z>=14){line(['6'],'#cfcfcd',r+1.2);line(['6'],'#fff',r)}else line(['6'],'#cdcdca',r)}
  const cased=z>=14;for(const k of[5,4,3,2,1]){const v=wd(k);if(!v)continue;if(cased)line([''+k],k<3?'#8f9294':'#c2c2bf',v+1.4);line([''+k],cased?(k===1?'#d9dadb':k===2?'#ececec':'#fff'):C['r'+k],v)}
 }

 const tile=async(g,c)=>{await ready;const z=c.z,n=2**(z-8);let srcs=[O];
   if(z>=9){const a=Math.floor(c.x/n),b=Math.floor(c.y/n),id=a+'_'+b;srcs=[];if(id in O.i){srcs.push(await load(`${BP}m/m${id}.json`,a,b,8192,id).catch(()=>O));const k=O.i[id];if(k&&z>=12){const i=Math.floor((c.x/n-a)*k),j=Math.floor((c.y/n-b)*k);await load(`${BP}m/d${id}_${i}_${j}.json`,a,b,32768).then(s=>srcs.push(s),()=>{})}}else srcs=[{...O,L:{l:O.L.l,z:O.L.z}}]}
   draw(g,z,c.x,c.y,srcs)};
 return{tile,labs,ready}};
const BM=(()=>{
 let W=null,main=null,n=0;const jobs=new Map(),labs=new Map(),onl=()=>BM.onlabels?.(),base=new URL('.',location.href).href;
 const local=()=>main||(main=BMcore('',()=>{for(const[k,v]of main.labs)labs.set(k,v);onl()}));
 try{if(self.OffscreenCanvas&&self.Worker&&new OffscreenCanvas(1,1).getContext('2d')){
  W=new Worker(URL.createObjectURL(new Blob(['const B=('+BMcore+")("+JSON.stringify(base)+",()=>{postMessage({l:[...B.labs]})});onmessage=async e=>{const[i,c,d]=e.data;try{const o=new OffscreenCanvas(256*d,256*d),g=o.getContext('2d');g.scale(d,d);await B.tile(g,c);const b=o.transferToImageBitmap();postMessage({i,b},[b])}catch(x){postMessage({i,x:String(x)})}}"],{type:'text/javascript'})));
  W.onmessage=e=>{const m=e.data;if(m.l){for(const[k,v]of m.l)labs.set(k,v);return onl()}jobs.get(m.i)?.(m);jobs.delete(m.i)};
  W.onerror=()=>{W=null;for(const f of jobs.values())f({x:'worker'});jobs.clear()}}}catch{W=null}
 const Lay=L.GridLayer.extend({createTile(c,done){const e=document.createElement('canvas'),d=Math.min(1.75,Math.max(1.25,devicePixelRatio||1));e.width=e.height=256*d;
  const here=()=>{const g=e.getContext('2d');g.scale(d,d);local().tile(g,c).then(()=>done(null,e),x=>done(x,e))};
  if(!W)here();else{const i=++n;jobs.set(i,m=>{if(m.x)return here();const g=e.getContext('2d');g.drawImage(m.b,0,0);m.b.close();done(null,e)});W.postMessage([i,{x:c.x,y:c.y,z:c.z},d])}return e}});
 return{layer:()=>new Lay({maxZoom:17,minZoom:3,tileSize:256,keepBuffer:1,updateWhenZooming:false,updateWhenIdle:true,pane:'under',attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}),
  labels(z,B){if(z<9)return labs.get('o')||[];const o=[],n=B.getNorthWest(),s=B.getSouthEast(),mx=l=>(l+180)/360*256,my=l=>(1-Math.asinh(Math.tan(l*Math.PI/180))/Math.PI)/2*256,t=(l,f)=>Math.floor(f(l));for(let x=t(n.lng,l=>mx(l));x<=t(s.lng,l=>mx(l));x++)for(let y=t(n.lat,l=>my(l));y<=t(s.lat,l=>my(l));y++){const a=labs.get(x+'_'+y);if(a)o.push(...a)}return o}};
})();
