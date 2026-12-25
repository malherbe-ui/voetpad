#!/usr/bin/env python3
"""Turn an OpenStreetMap extract of any country into Voetpad data.

usage: build.py country.osm.pbf outdir code

Out: outdir/<code>.json         trails, 4x4 tracks, campsites, picnic spots and towns
     outdir/<code>.stats.json   counts and quality figures
Data: (c) OpenStreetMap contributors, ODbL.
"""
import sys, json, time, re, math, os, collections, heapq
import osmium, numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import linemerge, unary_union
from shapely.prepared import prep

PBF, OUT, CC = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
def log(*a): print(f'{time.time()-T0:6.0f}s', *a, flush=True)

ROUTE = {'hiking': 'h', 'foot': 'h', 'walking': 'h', 'running': 'r', 'fitness_trail': 'r', 'bicycle': 'c', 'mtb': 'm'}
WALK = {'path', 'footway', 'bridleway', 'steps', 'track'}
RIDE = WALK | {'cycleway'}
ROAD = {'unclassified', 'residential', 'service', 'tertiary', 'living_street', 'pedestrian', 'road', 'secondary'}
COST = {'track': 1.05, 'steps': 1.1, 'pedestrian': 1.1, 'service': 1.3, 'living_street': 1.4, 'road': 1.4, 'unclassified': 1.5, 'residential': 1.6, 'tertiary': 2.2, 'secondary': 3}
X4 = re.compile(r"\b(4 ?[x\u00d7*] ?4|4 ?wd|jeep (track|trail|route)|off-?road (track|trail|route)|eco[- ](trail|route))\b", re.I)
SMOOTH = {'very_bad': 2, 'horrible': 3, 'very_horrible': 4, 'impassable': 4}
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'famous4.json')
_w = json.load(open(_f)).get(CC, []) if os.path.exists(_f) else []
FAM = re.compile(r'\b(' + '|'.join(_w) + ')', re.I) if _w else None      # well-known drives, kept even when the map has no 4x4 tag
NO4 = re.compile(r"\b(no 4x4|2x4 only|management|unused|private|closed|geslote|privaat|hiking|hike|foot ?path|single ?track|mtb)\b", re.I)
STR = re.compile(r'\b(street|str|straat|avenue|drive|close|crescent|camping|cottages?|lodge)\b', re.I)
def grade4(t):
    """0 = not a 4x4 track; otherwise (difficulty 0-4, evidence): 1 easy, 2 moderate, 3 hard, 4 very hard, difficulty 0 = unknown
    evidence 3 = tagged for 4x4, 2 = 4x4 in the name, 1 = well-known drive"""
    if t.get('access') in ('private', 'no') or t.get('motor_vehicle') in ('private', 'no', 'agricultural', 'forestry') or t.get('motorcar') in ('no', 'private'): return 0
    n = t.get('name') or ''; w = t.get('4wd_only'); s_ = SMOOTH.get(t.get('smoothness'), 0)
    if NO4.search(n): return 0
    ev = 3 if w in ('yes', 'recommended', 'extreme') else 2 if X4.search(n) else 1 if FAM and t.get('highway') not in ('path', 'residential', 'living_street', 'pedestrian') and FAM.search(n) and not STR.search(n) and t.get('surface') not in ('asphalt', 'paved', 'concrete') else 0
    if not ev: return 0
    if ev == 3 and t.get('highway') == 'path' and (t.get('mtb:scale') or t.get('sac_scale')): return 0
    g = {'yes': 2, 'recommended': 1, 'extreme': 4}.get(w, 1 if ev == 2 else 0)
    if s_ > 2 or (s_ == 2 and g < 2): g = max(g, s_)
    if g and t.get('tracktype') == 'grade5': g = max(g, 2)
    return g, ev
# words that mark a named way as a trail, in the languages that cover most of the world
TRAIL = re.compile(r"\b(trails?|trek|hik\w+|walk(way)?|track|circuit|loop|nature trail|roete|wandelpad|voetpad|staproete|"
                   r"sentier|randonn\w+|boucle|gr ?\d+|sender[oa]s?|ruta|caminho|trilha|percurso|sentiero|anello|"
                   r"wanderweg|rundweg|h[öo]henweg|lehrpfad|steig|wandelroute|ommetje|vandringsled|leden|tursti|sti|polku|szlak|"
                   r"poteca|traseu|ruta|cami|bidea|patika|yolu)\b", re.I)
FAC = [('toilets', 'toilets'), ('drinking_water', 'water'), ('shower', 'showers'), ('power_supply', 'power'),
       ('bbq', 'braai'), ('fireplace', 'braai'), ('swimming_pool', 'pool'), ('internet_access', 'wifi'),
       ('tents', 'tents'), ('caravans', 'caravans'), ('dog', 'dogs'), ('wheelchair', 'wheel'), ('picnic_table', 'tables'),
       ('covered', 'shelter'), ('shelter', 'shelter')]
SAC = ['hiking', 'mountain_hiking', 'demanding_mountain_hiking', 'alpine_hiking', 'demanding_alpine_hiking', 'difficult_alpine_hiking']

def venue4(t):
    n = t.get('name') or ''
    if not X4.search(n) or NO4.search(n) or re.match(r'(P ?\d+|start|end|km ?\d+|entr\w*|trail camp)\b', n, re.I): return False
    if any(k in t for k in ('shop', 'craft', 'office', 'highway', 'barrier', 'place', 'industrial', 'waterway')): return False
    if t.get('amenity') in ('car_rental', 'car_repair', 'car_wash', 'fuel', 'vehicle_inspection'): return False
    return any(k in t for k in ('leisure', 'sport', 'attraction', 'club')) or t.get('tourism') in ('camp_site', 'attraction', 'caravan_site', 'chalet', 'guest_house', 'theme_park', 'apartment') or t.get('information') == 'office'
def web(t):
    for a in ('website', 'contact:website', 'url'):
        if (t.get(a) or '').startswith('http'): return t[a]

# ---------- pass 1: route relations ----------
R = {}
for o in osmium.FileProcessor(PBF, osmium.osm.RELATION).with_filter(osmium.filter.KeyFilter('route')):
    k = ROUTE.get(o.tags.get('route'))
    if k and o.tags.get('type') in ('route', 'superroute'):
        R[o.id] = (k, dict(o.tags), [(m.type, m.ref, m.role) for m in o.members])
def ways_of(r, depth=0):
    out = []
    for t, i, role in R.get(r, (0, 0, []))[2]:
        if role in ('alternative', 'excursion', 'approach', 'connection'): continue
        if t == 'w': out.append(i)
        elif t == 'r' and depth < 4: out += ways_of(i, depth + 1)
    return out
RW = {r: ways_of(r) for r in R}
need = {w for v in RW.values() for w in v}
log('routes', len(R), 'ways needed', len(need))

# ---------- pass 2: ways, areas, places ----------
G = {}                       # way id -> int32 [n,2] (1e-5 deg)
Wm, Wg, Wi = [], [], []      # walkable ways: (class, name, sac, access), geometry, id
AR, SP, PO, TW = [], [], collections.defaultdict(list), []
ISO = {'swaziland': 'SZ', 'lesotho': 'LS', 'botswana': 'BW', 'namibia': 'NA', 'zimbabwe': 'ZW', 'mozambique': 'MZ', 'new-zealand': 'NZ', 'south-africa': 'ZA'}.get(CC); LAND = []; SEE = []
F4, RD, PR, V4 = [], [], [], []      # 4x4 ways, roads for joining trails, provinces, 4x4 venues
def co(nodes):
    return np.array([(round(n.lat * 1e5), round(n.lon * 1e5)) for n in nodes if n.location.valid()], dtype=np.int32).reshape(-1, 2)
KEYS = ('highway', 'tourism', 'leisure', 'boundary', 'amenity', 'place')
def spot(t, la, lo, oid):
    k = t.get('tourism')
    if k not in ('camp_site', 'caravan_site', 'picnic_site') or t.get('access') in ('private', 'no'): return
    fa = sorted({f for a, f in FAC if t.get(a) and t.get(a) not in ('no', 'none')})
    s = {'k': 'p' if k == 'picnic_site' else 't', 'n': t.get('name') or '', 'lat': la, 'lon': lo, 'id': oid}
    if fa: s['fa'] = fa
    if t.get('fee') in ('yes', 'no'): s['fee'] = t['fee']
    for a in ('website', 'contact:website', 'url'):
        if t.get(a, '').startswith('http'): s['w'] = t[a]; break
    SP.append(s)
def poi(t, la, lo):
    a = t.get('amenity')
    if a in ('parking', 'toilets', 'drinking_water') and t.get('access') not in ('private', 'no', 'customers'): PO[a].append((la, lo))
def isarea(t):
    if t.get('leisure') == 'nature_reserve' or t.get('boundary') == 'national_park': return 'res'
    if t.get('boundary') == 'protected_area': return 'res'
    if t.get('leisure') == 'park': return 'park'
    if t.get('leisure') == 'garden' and (t.get('garden:type') == 'botanical' or re.search('botanic|botaniq|botanis', t.get('name', ''), re.I)): return 'park'

fp = (osmium.FileProcessor(PBF).with_locations('flex_mem')
      .with_areas(osmium.filter.KeyFilter('leisure', 'boundary'))
      .with_filter(osmium.filter.EntityFilter(osmium.osm.NODE | osmium.osm.WAY | osmium.osm.AREA)))
n = 0
for o in fp:
    if o.is_node():
        if not len(o.tags): continue
        t = o.tags
        if t.get('name'):
            sk = 'peak' if t.get('natural') == 'peak' else 'waterfall' if t.get('waterway') == 'waterfall' or t.get('natural') == 'waterfall' else 'cave' if t.get('natural') == 'cave_entrance' else 'view' if t.get('tourism') == 'viewpoint' else 'sight' if t.get('tourism') == 'attraction' or t.get('historic') == 'archaeological_site' else ''
            if sk: SEE.append([t.get('name:en') or t['name'], sk, round(o.location.lat, 5), round(o.location.lon, 5), t.get('ele') or ''])
        if t.get('name') and venue4(t): V4.append((t['name'], round(o.location.lat * 1e5), round(o.location.lon * 1e5), web(t) or '', 'n%d' % o.id))
        if 'tourism' in t: spot(dict(t), round(o.location.lat, 5), round(o.location.lon, 5), 'n%d' % o.id)
        elif 'amenity' in t: poi(t, round(o.location.lat * 1e5), round(o.location.lon * 1e5))
        elif t.get('place') in ('city', 'town', 'village', 'suburb') and t.get('name'):
            TW.append((round(o.location.lat * 1e5), round(o.location.lon * 1e5), t.get('name:en') or t['name'], t['place']))
    elif o.is_way():
        t = o.tags; h = t.get('highway'); nd = o.id in need
        if h in ('track', 'path', 'primary', 'trunk') or h in ROAD:
            g4 = grade4(t)
            if g4:
                g = co(o.nodes)
                if len(g) > 1: F4.append((o.id, t.get('name:en') or t.get('name') or (t.get('ref') if re.fullmatch('[A-Z]{1,3} ?\\d{2,4}', t.get('ref') or '') else '') or '', g4[0], t.get('surface') or '', g, t.get('ford') in ('yes', 'stepping_stones'), g4[1]))
        if h in ROAD and not nd and t.get('access') not in ('private', 'no'):
            g = co(o.nodes)
            if len(g) > 1: RD.append((h, g))
        if nd or h in RIDE:
            if not nd and (t.get('footway') in ('sidewalk', 'crossing') or t.get('access') in ('private', 'no')): continue
            g = co(o.nodes)
            if len(g) < 2: continue
            if nd: G[o.id] = (g, t.get('sac_scale'))
            if t.get('motor_vehicle') == 'only': continue
            if h in RIDE: Wm.append((h, t.get('name') or '', t.get('sac_scale'))); Wg.append(g); Wi.append(o.id)
        elif 'tourism' in t or 'amenity' in t:
            g = co(o.nodes)
            if len(g):
                a, b = g.mean(0)
                if 'tourism' in t: spot(dict(t), round(a / 1e5, 5), round(b / 1e5, 5), 'w%d' % o.id)
                else: poi(t, int(a), int(b))
    elif o.is_area():
        t = o.tags; k = isarea(t); nme = t.get('name')
        if not nme: continue
        if t.get('boundary') == 'administrative' and t.get('admin_level') == '4': k = 'prov'
        elif t.get('boundary') == 'administrative' and t.get('admin_level') == '2' and ISO and ISO in (t.get('ISO3166-1'), t.get('ISO3166-1:alpha2')): k = 'land'
        elif not k and venue4(t):
            try: q = co(next(iter(o.outer_rings()))).mean(0); V4.append((nme, int(q[0]), int(q[1]), web(t) or '', ('w' if o.from_way() else 'r') + str(o.orig_id())))
            except Exception: pass
            continue
        if not k: continue
        rs = []
        try:
            for ou in o.outer_rings(): rs.append(co(ou))
        except Exception: continue
        if rs and k == 'land': LAND.extend(rs); continue
        if rs and k == 'prov': PR.append((t.get('name:en') or nme, rs)); continue
        if rs: AR.append((k, ('w' if o.from_way() else 'r') + str(o.orig_id()), t.get('name:en') or nme, nme, rs, t.get('website') or '', t.get('access') or ''))
log('4x4 ways', len(F4), 'venues', len(V4), 'provinces', len(PR), 'roads', len(RD))
log('ways', len(Wg), 'route ways', len(G), 'areas', len(AR), 'spots', len(SP), 'towns', len(TW))

# ---------- helpers ----------
def km(g):
    g = np.asarray(g, float); d = np.diff(g, axis=0)
    return float(np.hypot(d[:, 0] * 1.112, d[:, 1] * 1.112 * np.cos(np.radians(g[:-1, 0] / 1e5))).sum()) / 1000
def merge(gs, gap=60):
    """join ways into as few lines as possible; bridge gaps smaller than `gap` metres"""
    m = linemerge([LineString(g) for g in gs if len(g) > 1])
    L = [list(map(tuple, l.coords)) for l in (m.geoms if m.geom_type == 'MultiLineString' else [m])]
    dist = lambda a, b: math.hypot((a[0] - b[0]) * 1.112, (a[1] - b[1]) * 1.112 * math.cos(math.radians(a[0] / 1e5)))
    if 1 < len(L) <= 400:
        go = True
        while go and len(L) > 1:
            go = False; best = None
            ends = [(l[0], i, 0) for i, l in enumerate(L)] + [(l[-1], i, 1) for i, l in enumerate(L)]
            xy = np.array([[e[0][0] * 1.112, e[0][1] * 1.112 * math.cos(math.radians(e[0][0] / 1e5))] for e in ends])
            for a, b in cKDTree(xy).query_pairs(gap):
                if ends[a][1] == ends[b][1]: continue
                d = dist(ends[a][0], ends[b][0])
                if best is None or d < best[0]: best = (d, ends[a], ends[b])
            if best:
                _, (_, i, x), (_, j, y) = best
                A = L[i] if x else L[i][::-1]; B = L[j][::-1] if y else L[j]
                L = [l for q, l in enumerate(L) if q not in (i, j)] + [A + B]; go = True
    return L
CS = 2000; IDX = collections.defaultdict(list)
def geo(i): return (Wm[i][0], Wg[i]) if i < len(Wg) else RD[i - len(Wg)]
for i in range(len(Wg) + len(RD)):
    for c in set(map(tuple, (geo(i)[1] // CS).tolist())): IDX[c].append(i)
def dm(a, b): return math.hypot((a[0] - b[0]) * 1.112, (a[1] - b[1]) * 1.112 * math.cos(math.radians(a[0] / 1e5)))
def bridge(L, maxgap):
    """join separate parts of a trail along other mapped paths and roads, at most `maxgap` metres each. returns the joining bits"""
    if not 1 < len(L) <= 60: return []
    cs = {(int(p[0]) // CS + a, int(p[1]) // CS + b) for l in L for p in (l[0], l[-1]) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    adj = collections.defaultdict(list)
    for i in {i for c in cs for i in IDX.get(c, ())}:
        h, g = geo(i); c = COST.get(h, 1); g = list(map(tuple, g.tolist()))
        for a, b in zip(g, g[1:]): d = dm(a, b); adj[a].append((b, d * c)); adj[b].append((a, d * c))
    G2 = [set((int(a), int(b)) for a, b in l) for l in L]; out = []
    go = True
    while go:                                       # lines that share a point belong together
        go = False
        for i in range(len(G2)):
            for j in range(i + 1, len(G2)):
                if G2[i] & G2[j]: G2[i] |= G2.pop(j); go = True; break
            if go: break
    while len(G2) > 1:
        G2.sort(key=len); done = False
        for k, src in enumerate(G2):
            oth = {p: q for q, x in enumerate(G2) if q != k for p in x}
            D = {p: 0 for p in src}; pr = {}; h = [(0, p) for p in src]; heapq.heapify(h); hit = None
            while h:
                d, p = heapq.heappop(h)
                if d > D.get(p, 1e18): continue
                if p in oth: hit = p; break
                if d > maxgap: break
                for q, w in adj.get(p, ()):
                    if d + w < D.get(q, 1e18): D[q] = d + w; pr[q] = p; heapq.heappush(h, (d + w, q))
            if hit:
                b = [hit]
                while b[-1] in pr: b.append(pr[b[-1]])
                out.append(b); q = oth[hit]; G2[q] = G2[q] | src | set(b); G2.pop(k); done = True; break
        if not done: break
    return out
def pieces(L):
    """connected parts, counting lines that touch anywhere as one"""
    if len(L) < 2: return len(L)
    par = list(range(len(L)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    pts = np.array([p for l in L for p in l], float) * [1.112, 1.112 * math.cos(math.radians(L[0][0][0] / 1e5))]
    own = np.array([i for i, l in enumerate(L) for _ in l]); K = cKDTree(pts)
    for i, l in enumerate(L):
        for e in (l[0], l[-1]):
            for q in K.query_ball_point([e[0] * 1.112, e[1] * 1.112 * math.cos(math.radians(L[0][0][0] / 1e5))], 25): par[f(own[q])] = f(i)
    return len({f(i) for i in range(len(L))})
def enc(l):
    o = []; pa = pb = 0
    for a, b in l:
        for v in (int(round(a)) - pa, int(round(b)) - pb):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 32: o.append(chr((32 | (v & 31)) + 63)); v >>= 5
            o.append(chr(v + 63))
        pa, pb = int(round(a)), int(round(b))
    return ''.join(o)
def thin(l, tol): return list(LineString(l).simplify(tol).coords) if len(l) > 2 else l
if TW:
    tk = cKDTree([(a, b * math.cos(math.radians(a / 1e5))) for a, b, *_ in TW])
def near(la, lo):
    if not TW: return ''
    d, i = tk.query((la, lo * math.cos(math.radians(la / 1e5))), k=min(6, len(TW)))
    d, i = np.atleast_1d(d), np.atleast_1d(i)
    for x, y in zip(d, i):              # prefer a town over a hamlet or suburb when it is about as close
        if TW[y][3] in ('city', 'town') and x < max(d[0] * 2.5, 9000): return TW[y][2]
    return TW[i[0]][2]
PK = {a: cKDTree([(x, y * math.cos(math.radians(x / 1e5))) for x, y in v]) for a, v in PO.items() if v}
def facs(la, lo, r=400):
    p = (la, lo * math.cos(math.radians(la / 1e5))); return [f for a, f in (('parking', 'parking'), ('toilets', 'toilets'), ('drinking_water', 'water')) if a in PK and PK[a].query(p)[0] * 1.112 < r]

# not walks: numbered farm and forestry tracks, 4x4 routes
NOT = re.compile(r"^\W*\d[\d\s/-]*(track|trail|road)?\W*$|\b(4 ?x ?4|4 ?wd|jeep|off-?road|atv|ohv|quad|snowmobile|motor ?cycle|eco[- ]trail)\b", re.I)
# places where large animals may roam free: never shown as an ordinary walk
WILD = re.compile(r"\b(game|safari|wildlife|elephant|rhino|lion|tiger|big five|wildtuin|wildreservaat|conservancy)\b", re.I)
PP = [(n, prep(unary_union([Polygon(r).buffer(0) for r in rs if len(r) > 3]))) for n, rs in PR]
def prov(la, lo):
    p = Point(la, lo)
    for n, g in PP:
        if g.contains(p): return n
    return ''
T = []; Q = collections.Counter()
def add(n, k, gs, kmv, extra, src):
    if NOT.search(n) and k in 'hr': Q['farm track or 4x4 route'] += 1; return
    L = merge(gs); L = [l for l in L if len(l) > 1]
    if not L: Q['no line'] += 1; return
    L.sort(key=lambda l: -km(l)); st = L[0][0]
    t = {'id': src, 'n': n, 'k': k, 'lat': round(st[0] / 1e5, 5), 'lon': round(st[1] / 1e5, 5), 'km': round(kmv, 1)}
    t['nr'] = near(*st); fa = facs(*st); pv = prov(*st)
    if pv: t['pv'] = pv
    if fa: t['fa'] = fa
    t.update({a: b for a, b in extra.items() if b not in (None, '', [], False)})
    if WILD.search(n) and extra.get('area'): t['wild'] = 1; Q['wildlife area, marked'] += 1
    J = [] if extra.get('area') or len(L) < 2 else bridge(L, 3000 if kmv > 15 else 1500 if kmv > 4 else 500)
    if J: t['jn'] = round(sum(km(j) for j in J), 1); Q['joined'] += 1
    p = pieces(L + J); Q['whole' if p == 1 else 'broken'] += 1
    if p > 1: t['pc'] = p
    tol = 6 if kmv < 60 else 12 if kmv < 300 else 30     # metres / 1.1
    t['l'] = [enc(thin(l, tol)) for l in L if km(l) > .03 or len(L) == 1]
    if J: t['j'] = [enc(thin(j, tol)) for j in J if len(j) > 1]
    T.append(t)

# ---------- routes ----------
child = {i for r in R.values() for t, i, _ in r[2] if t == 'r'}
used = set()
for r, (k, t, mem) in R.items():
    n = t.get('name:en') or t.get('name') or t.get('ref')
    if not n: Q['route without a name'] += 1; continue
    if t.get('network:type') == 'node_network': Q['node network link'] += 1; continue
    if t.get('state') in ('proposed', 'disused', 'abandoned'): Q['not in use'] += 1; continue
    ws = [G[w] for w in dict.fromkeys(RW[r]) if w in G]
    if not ws: Q['route outside this file'] += 1; continue
    used.update(RW[r]); kk = sum(km(g) for g, _ in ws)
    if kk < .3: Q['too short'] += 1; continue
    sac = [SAC.index(s) for _, s in ws if s in SAC]
    try: up = round(float(re.sub(r'[^\d.]', '', t.get('ascent') or '')))
    except ValueError: up = None
    add(n, k, [g for g, _ in ws], kk, {'ln': t.get('name') if t.get('name') != n else None, 'ref': t.get('ref') if t.get('ref') != n else None,
        'net': t.get('network'), 'df': max(sac) if sac else None, 'loop': t.get('roundtrip') == 'yes', 'up': up, 'op': t.get('operator'), 'web': web(t), 'part': r in child}, 'r%d' % r)
log('routes kept', len(T), dict(Q))

# ---------- named trails that are not in a route ----------
g2 = collections.defaultdict(list)
for i, (h, n, sac) in enumerate(Wm):
    if n and h != 'cycleway' and Wi[i] not in used and TRAIL.search(n): g2[n].append(i)
for n, ids in g2.items():
    c = np.array([Wg[i].mean(0) for i in ids]); lab = list(range(len(ids)))     # same name, less than 5 km apart
    def f(x):
        while lab[x] != x: x = lab[x]
        return x
    for a, b in cKDTree(c).query_pairs(4500): lab[f(a)] = f(b)
    gr = collections.defaultdict(list)
    for a in range(len(ids)): gr[f(a)].append(ids[a])
    for v in gr.values():
        kk = sum(km(Wg[i]) for i in v)
        if kk < 1: continue
        sac = [SAC.index(Wm[i][2]) for i in v if Wm[i][2] in SAC]; used.update(Wi[i] for i in v)
        add(n, 'h', [Wg[i] for i in v], kk, {'df': max(sac) if sac else None}, 'w%d' % Wi[v[0]])
named = len(T); log('with named trails', named)

# ---------- walks inside reserves and larger parks ----------
mid = np.array([g[len(g) // 2] for g in Wg], float).reshape(-1, 2); o = np.argsort(mid[:, 0]); ms = mid[o]
tp = np.array([(t['lat'] * 1e5, t['lon'] * 1e5) for t in T]) if T else np.zeros((0, 2))
seen = set()
for k, aid, n, ln, rs, w, acc in AR:
    if acc in ('private', 'no') or (n, round(rs[0][0][0], -4)) in seen: continue
    try: pg = unary_union([Polygon(r).buffer(0) for r in rs if len(r) > 3])
    except Exception: continue
    if pg.is_empty: continue
    a, b, c, d = pg.bounds; i, j = np.searchsorted(ms[:, 0], [a, c]); pp = prep(pg)
    ids = [q for q in o[i:j] if b <= mid[q, 1] <= d and pp.contains(Point(mid[q]))]
    foot = [q for q in ids if Wm[q][0] not in ('track', 'cycleway')]
    kk = sum(km(Wg[q]) for q in foot)
    if kk < (1 if k == 'res' else 2.5): continue
    seen.add((n, round(rs[0][0][0], -4)))
    if kk > 150: Q['very large network, lines left out'] += 1; foot = foot if kk < 400 else []
    if not foot: continue
    sac = [SAC.index(Wm[q][2]) for q in foot if Wm[q][2] in SAC]
    add(n, 'h', [Wg[q] for q in foot], kk, {'ln': ln if ln != n else None, 'area': 1, 'df': max(sac) if sac else None, 'web': w}, 'a' + aid)
log('with reserve and park walks', len(T))

# ---------- 4x4 tracks ----------
def add4(n, ids, src, named):
    gs = [F4[i][4] for i in ids]; kk = [km(g) for g in gs]; tot = sum(kk); ev = max(F4[i][6] for i in ids)
    if tot < (3 if ev == 1 else .8 if named else 5): return
    o = sorted((F4[i][2], k) for i, k in zip(ids, kk) if F4[i][2]); c = 0; g = 0; gt = sum(k for _, k in o)
    for g, k in o:                                   # grade that covers at least 80% of the graded length
        c += k
        if c >= .8 * gt: break
    sf = collections.Counter()
    for i, k in zip(ids, kk): sf[F4[i][3]] += k
    sf = [a for a, k in sf.most_common(3) if a and k > .1 * tot]
    add(n, 'o', gs, tot, {'g': g, 'gx': max(F4[i][2] for i in ids), 'sf': sf, 'fd': sum(F4[i][5] for i in ids), 'ev': ev, 'net': 0 if named else 1}, src)
g3 = collections.defaultdict(list)
for i, f in enumerate(F4): g3[f[1]].append(i)
def groups(ids, r):
    P_ = []; own = []
    for a, i in enumerate(ids):
        q = F4[i][4]
        for p in (q[0], q[len(q) // 2], q[-1]): P_.append(p * [1, math.cos(math.radians(p[0] / 1e5))]); own.append(a)
    lab = list(range(len(ids)))
    def f(x):
        while lab[x] != x: x = lab[x]
        return x
    for a, b in cKDTree(np.array(P_)).query_pairs(r):
        a, b = f(own[a]), f(own[b])
        if a != b: lab[a] = b
    gr = collections.defaultdict(list)
    for a in range(len(ids)): gr[f(a)].append(ids[a])
    return gr.values()
NUM = re.compile(r'4x4 only\W.*|4x4 track \(.*|off-?road track|overgrown track|\W*\d+\w?|[A-Za-z]\d?|(jeep|4 ?x ?4|4wd|4-wd) ?(track|road|trail|only|route)?s?|(farm|service|access|dirt|gravel|sand) (road|track)', re.I)
for n, ids in g3.items():
    if not n or NUM.fullmatch(n): continue
    ref = re.fullmatch(r'[A-Z]{1,3} ?\d{2,4}', n)
    for v in groups(ids, 25000 if X4.search(n) else 8000): add4(f'Road {n}' if ref else n, v, 'x%d' % F4[v[0]][0], True)
un = [i for n, ids in g3.items() if not n or NUM.fullmatch(n) for i in ids if F4[i][6] > 1]
RG = sorted(((unary_union([Polygon(r).buffer(0) for r in rs if len(r) > 3]), n) for k, a, n, ln, rs, w, acc in AR if k == 'res'), key=lambda x: x[0].area)
RG = [(g.bounds, prep(g), n) for g, n in RG if not g.is_empty]; ing = collections.defaultdict(list)
for i in un:
    q = F4[i][4]; q = q[len(q) // 2]; p = Point(q)
    nme = next((n for b, g, n in RG if b[0] <= q[0] <= b[2] and b[1] <= q[1] <= b[3] and g.contains(p)), None)
    ing[nme or (int(q[0]) // 25000, int(q[1]) // 25000)].append(i)
for k, v in ing.items():
    q = F4[max(v, key=lambda i: len(F4[i][4]))][4][0]
    add4(f'4x4 tracks, {k}' if isinstance(k, str) else f'4x4 tracks near {near(*q)}', v, 'u%d' % F4[v[0]][0], False)
VE = []
for n, la, lo, w, i in V4:
    kn = lambda x: re.sub(r'\W|4x4|4wd|eco|trail|track|route|road', '', x.lower())
    if any(dm((la, lo), (a['lat'] * 1e5, a['lon'] * 1e5)) < (25000 if kn(a['n']) == kn(n) else 1000) for a in VE + [t for t in T if t['k'] == 'o']): continue
    VE.append({'id': 'v' + i, 'n': n, 'k': 'o', 'lat': round(la / 1e5, 5), 'lon': round(lo / 1e5, 5), 'nr': near(la, lo), 'pv': prov(la, lo), 'web': w, 'venue': 1})
T += VE; x4 = [t for t in T if t['k'] == 'o']; log('4x4', len(x4), 'venues', len(VE))
if LAND:                                              # only what starts inside the country itself
    lg = prep(unary_union([Polygon(r).buffer(0) for r in LAND if len(r) > 3]).buffer(300)); inn = lambda a: lg.contains(Point(a['lat'] * 1e5, a['lon'] * 1e5))
else: inn = lambda a: not PR or bool(a.get('pv') or prov(a['lat'] * 1e5, a['lon'] * 1e5))
nb = (len(T), len(SP)); T = [t for t in T if inn(t)]; SP = [p for p in SP if inn(p)]; x4 = [t for t in T if t['k'] == 'o']
SEE = [p for p in SEE if inn({'lat': p[2], 'lon': p[3]})]; TWN = [q for q in TW if inn({'lat': q[0] / 1e5, 'lon': q[1] / 1e5})]
log('border check', 'polygon' if LAND else 'provinces', nb, '->', (len(T), len(SP)))
for t in T + SP:                                      # the reserve, park or concession it lies in
    q = Point(t['lat'] * 1e5, t['lon'] * 1e5); r_ = [n for b, g, n in RG if b[0] <= q.x <= b[2] and b[1] <= q.y <= b[3] and g.contains(q)]
    if r_: t['in'] = r_[:3]
for s_ in SP: s_['nr'] = near(s_['lat'] * 1e5, s_['lon'] * 1e5); s_['pv'] = prov(s_['lat'] * 1e5, s_['lon'] * 1e5)
json.dump({'code': CC, 'built': time.strftime('%Y-%m-%d'), 'trails': T, 'spots': SP, 'sights': SEE, 'towns': [[n, round(a / 1e5, 4), round(b / 1e5, 4), k] for a, b, n, k in TWN if k != 'suburb']},
          open(os.path.join(OUT, CC + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
S = {'code': CC, 'built': time.strftime('%Y-%m-%d'), 'trails': len(T) - len(x4), 'routes': sum(t['id'][0] == 'r' for t in T), 'named': sum(t['id'][0] == 'w' for t in T), 'areas': sum(t['id'][0] == 'a' for t in T),
     'kinds': dict(collections.Counter(t['k'] for t in T)), '4x4 km': round(sum(t.get('km', 0) for t in x4)), '4x4 evidence': dict(collections.Counter(t.get('ev') for t in x4)), '4x4 grades': dict(collections.Counter(t.get('g') for t in x4)), 'camps': sum(s['k'] == 't' for s in SP), 'picnic': sum(s['k'] == 'p' for s in SP),
     'whole, trails only': sum('pc' not in t for t in T if t['id'][0] in 'rw'), 'broken, trails only': sum('pc' in t for t in T if t['id'][0] in 'rw'), 'provinces': [n for n, _ in PR], 'seconds': round(time.time() - T0), 'notes': {str(a): b for a, b in Q.items()}}
json.dump(S, open(os.path.join(OUT, CC + '.stats.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(S, indent=1, ensure_ascii=False))
