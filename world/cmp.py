import json,glob,re,collections,random,math
A=[t for f in glob.glob('out/za/c_*') for t in json.load(open(f))['t']];L={k:v for f in glob.glob('out/za/l_*') for k,v in json.load(open(f)).items()}
B=[t for t in json.load(open('../site/trails.json')) if t.get('k','h')!='r'];HL={x['id'] for x in json.load(open('../site/lines.json'))}
nz=lambda s:re.sub(r'\W+',' ',re.sub(r"\b(hiking|trails?|walks?|nature reserve|the|hike|national park|route|day)\b",' ',s.lower())).strip()
D=lambda a,b:math.hypot((a['lat']-b['lat'])*111,(a['lon']-b['lon'])*111*math.cos(math.radians(a['lat'])))
hit=0;miss=[];mapd=0
for b in B:
    w=set(nz(b['n']).split())|set(nz(b.get('area','')).split());near=[a for a in A if D(a,b)<25]
    ok=any((set(nz(a['n']).split())&set(nz(b['n']).split())) and D(a,b)<25 for a in near) or any(nz(a['n'])==nz(b.get('area','')) and nz(a['n']) for a in near) or any(D(a,b)<.4 for a in near)
    hit+=ok
    if not ok: miss.append(b['n'])
print('hand app',len(B),'found by builder',hit,round(hit/len(B)*100),'%; with chk in hand app',sum('chk' in b for b in B),'fee',sum('fee' in b for b in B),'difficulty',sum(any(len(r)>3 and r[3] for r in b['r']) for b in B))
random.seed(1);print('missed e.g.',random.sample(miss,14))
new=[a for a in A if not any(D(a,b)<3 for b in B)];print('new in builder, >3 km from anything in the app:',len(new));print(random.sample([(a['n'],a['nr'],a['km']) for a in new],30))
for p in 'rwa': g=[a for a in A if a['id'][0]==p];print(p,len(g),'whole',sum('pc' not in a for a in g))
print('junk check',collections.Counter(a['n'] for a in A).most_common(12));print(sorted(((a['km'],a['n']) for a in A),reverse=True)[:12])
