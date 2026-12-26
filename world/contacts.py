#!/usr/bin/env python3
"""Phone, email and website for the places in the app, from an OpenStreetMap extract.
usage: contacts.py country.osm.pbf points.json out.json
points.json: [[key,name,lat,lon],...]   out: {own:{key:[name,phone,email,web,metres]}, res:{key:[[name,phone,email,web,operator],...]}, info:[[name,lat,lon,phone,email,web],...]}"""
import sys, json, re, math, time, collections
import osmium
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
PBF, PTS, OUT = sys.argv[1:4]; T0 = time.time(); P = json.load(open(PTS))
PH = ('phone', 'contact:phone', 'contact:mobile', 'mobile', 'phone:mobile', 'contact:whatsapp'); EM = ('email', 'contact:email'); WB = ('website', 'contact:website', 'url')
g = lambda t, K: next((t[a].strip() for a in K if t.get(a)), '')
fold = lambda s: re.sub(r'[^a-z0-9]+', ' ', __import__('unicodedata').normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).strip()
STOP = set('the of and a an campsite camp site camping caravan park resort lodge nature reserve game national trail route hike hiking picnic area spot place farm guest gasteplaas chalets rest holiday mountain bike mtb walk track loop river dam lake beach'.split())
key = lambda s: {w for w in fold(s).split() if w not in STOP and len(w) > 2}
def dist(a, b, c, d): return 6371000 * 2 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))
OUTD = lambda t: t.get('tourism') or t.get('leisure') in ('nature_reserve', 'park', 'resort', 'garden', 'marina', 'horse_riding', 'sports_centre', 'fishing', 'golf_course', 'pitch', 'track') or t.get('boundary') in ('national_park', 'protected_area') or t.get('amenity') in ('ranger_station',) or t.get('club') or t.get('office') in ('tourism', 'travel_agent', 'guide', 'association', 'ngo', 'forestry', 'conservation', 'environment') or t.get('shop') in ('farm', 'wine') or t.get('craft') == 'winery' or t.get('natural') or t.get('landuse') in ('recreation_ground', 'farmyard', 'vineyard') or t.get('route') or t.get('highway') in ('path', 'track', 'trailhead')
C, RES = [], []
def add(t, la, lo):
    c = (g(t, PH), g(t, EM), g(t, WB))
    if any(c) and OUTD(t): C.append((t.get('name') or '', la, lo, *c, t.get('tourism') or t.get('leisure') or ''))
fp = (osmium.FileProcessor(PBF).with_locations('flex_mem').with_areas(osmium.filter.KeyFilter('leisure', 'boundary', 'tourism'))
      .with_filter(osmium.filter.EntityFilter(osmium.osm.NODE | osmium.osm.WAY | osmium.osm.AREA))
      .with_filter(osmium.filter.KeyFilter(*PH, *EM, *WB, 'leisure', 'boundary')))
for o in fp:
    t = o.tags
    if o.is_node(): add(t, o.location.lat, o.location.lon); continue
    if o.is_way():
        if o.is_closed() and 'highway' not in t: continue
        n = [x for x in o.nodes if x.location.valid()]
        if n: add(t, n[len(n) // 2].lat, n[len(n) // 2].lon)
        continue
    r = t.get('name') and (t.get('leisure') in ('nature_reserve', 'park', 'garden', 'resort') or t.get('boundary') in ('national_park', 'protected_area'))
    c = (g(t, PH), g(t, EM), g(t, WB))
    if not r and not any(c): continue
    try:
        ps = [Polygon([(n.lon, n.lat) for n in ou if n.location.valid()]).buffer(0) for ou in o.outer_rings() if len(ou) > 3]; G = unary_union(ps)
    except Exception: continue
    if G.is_empty: continue
    q = G.representative_point(); add(t, q.y, q.x)
    if r: RES.append((G, t.get('name:en') or t['name'], *c, t.get('operator') or '', G.area))
pts = [Point(p[3], p[2]) for p in P]; tree = STRtree(pts); inn = collections.defaultdict(list)
ctree = STRtree([Point(c[2], c[1]) for c in C]) if C else None
for G, n, ph, em, w, op, ar in RES:
    hit = tree.query(G, predicate='contains')
    if not len(hit): continue
    if not (ph or em) and ctree is not None:                      # a gate, office or visitor centre inside it with the same name
        k = key(n)
        for j in ctree.query(G, predicate='contains'):
            c = C[j]
            if k and k & key(c[0]) and (c[3] or c[4]) and c[6] in ('information', 'nature_reserve', 'park', 'attraction', ''): ph, em, w = c[3], c[4], c[5] or w; break
    for i in hit: inn[int(i)].append((ar, [n, ph, em, w, op]))
own = {}
if ctree is not None:
    for i, p in enumerate(P):
        k = key(p[1]); f = fold(p[1]); best = None
        for j in ctree.query(pts[i].buffer(.02)):
            c = C[j]; d = dist(p[2], p[3], c[1], c[2]); same = f and f == fold(c[0]); kk = key(c[0])
            if same and d < 2000 or k and kk and (k <= kk or kk <= k) and d < 800 or d < 40 and c[6] in ('camp_site', 'caravan_site', 'picnic_site') and p[0][0] == 's':
                s = (bool(c[3] or c[4]), same, -d)
                if best is None or s > best[0]: best = (s, [c[0], c[3], c[4], c[5], round(d)])
        if best: own[p[0]] = best[1]
res = {P[i][0]: [x[1] for x in sorted(v, key=lambda x: x[0])][:4] for i, v in inn.items()}
info = [[c[0], round(c[1], 4), round(c[2], 4), c[3], c[4], c[5]] for c in C if c[6] == 'information' and c[0] and (c[3] or c[4])]
json.dump({'built': time.strftime('%Y-%m-%d'), 'own': own, 'res': res, 'info': info}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print(PTS, 'points', len(P), 'own contact', sum(1 for v in own.values() if v[1] or v[2]), 'own website only', sum(1 for v in own.values() if not (v[1] or v[2])), 'in a reserve', len(res), 'reserve with contact', sum(any(x[1] or x[2] for x in v) for v in res.values()), 'info offices', len(info), f'{time.time()-T0:.0f}s', flush=True)
