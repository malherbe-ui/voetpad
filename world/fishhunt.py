#!/usr/bin/env python3
"""Fishing places, hunting land and the positions of well-known waters, from an OpenStreetMap extract.
usage: fishhunt.py country.osm.pbf outdir code      Out: outdir/<code>.fh.json     Data: (c) OpenStreetMap contributors, ODbL."""
import sys, json, os, re, math, time
import osmium
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep
PBF, OUT, CC = sys.argv[1:4]; T0 = time.time()
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'waters.json'))).get(CC, [])
WR = re.compile('^(' + '|'.join(W) + ')$', re.I) if W else None
ISO = {'swaziland': 'SZ', 'lesotho': 'LS', 'botswana': 'BW', 'namibia': 'NA', 'zimbabwe': 'ZW', 'mozambique': 'MZ', 'new-zealand': 'NZ', 'south-africa': 'ZA'}.get(CC)
FISH = re.compile(r'\b(fishing|angl(ing|ers?)|fly ?-?fish\w*|hengel\w*|visvang\w*|visgat|trout|forel(le)?|pesca)\b', re.I)
HUNT = re.compile(r'\b(hunt(ing|ers)?|jagd\w*|jagt\w*|jag(plaas|kamp|veld|klub|lodge)|safari area|coutadas?|ca[cç]a|biltong ?jag\w*|bow ?hunt\w*|hunting (block|area|concession))\b', re.I)
KEEP = ('name', 'name:en', 'leisure', 'tourism', 'sport', 'club', 'fishing', 'hunting', 'access', 'fee', 'website', 'contact:website', 'url', 'phone', 'contact:phone', 'natural', 'water', 'waterway', 'boundary', 'protect_class', 'landuse', 'amenity', 'shop', 'office', 'place', 'operator', 'description', 'fishing:conditional', 'seasonal', 'opening_hours', 'charge', 'toilets', 'drinking_water', 'man_made', 'abandoned', 'disused', 'hunting:type', 'highway')
F, H, G, RES, LAND, PROV = [], [], [], [], [], []
def poly(o):
    ps = []
    for ou in o.outer_rings():
        c = [(n.lon, n.lat) for n in ou if n.location.valid()]
        if len(c) > 3: ps.append(Polygon(c).buffer(0))
    return unary_union(ps) if ps else None
def ha(g): return round(g.area * 111.32 * 110.57 * math.cos(math.radians(g.centroid.y)) * 100) if g else 0
def look(t, la, lo, oid, size=0):
    n = t.get('name:en') or t.get('name') or ''; sp = t.get('sport') or ''; k = {a: t[a] for a in KEEP if a in t}
    f = t.get('leisure') == 'fishing' or 'fishing' in sp or t.get('club') == 'fishing' or t.get('fishing') not in (None, 'no', 'private', 'unknown')
    h = 'hunting' in sp or t.get('club') == 'hunting' or t.get('hunting') not in (None, 'no', 'private', 'unknown') or t.get('landuse') == 'hunting' or t.get('amenity') == 'hunting_stand' or t.get('leisure') == 'hunting_stand'
    e = {'n': n, 'lat': round(la, 5), 'lon': round(lo, 5), 'id': oid, 't': k, **({'ha': size} if size else {})}
    if f or FISH.search(n): F.append({**e, 'tag': int(f)})
    if h or HUNT.search(n): H.append({**e, 'tag': int(h)})
    if WR and n and (WR.match(n) or WR.match(t.get('name') or '')): G.append(e)
fp = (osmium.FileProcessor(PBF).with_locations('flex_mem')
      .with_areas(osmium.filter.KeyFilter('leisure', 'boundary', 'water', 'fishing', 'hunting', 'tourism', 'landuse'))
      .with_filter(osmium.filter.EntityFilter(osmium.osm.NODE | osmium.osm.WAY | osmium.osm.AREA))
      .with_filter(osmium.filter.KeyFilter('name', 'leisure', 'sport', 'fishing', 'hunting', 'club', 'landuse', 'amenity')))
seen = set()
for o in fp:
    t = o.tags
    if o.is_node(): look(t, o.location.lat, o.location.lon, 'n%d' % o.id); continue
    if o.is_way():
        if o.is_closed() and 'highway' not in t: continue          # comes back as an area
        g = [n for n in o.nodes if n.location.valid()]
        if g: m = g[len(g) // 2]; look(t, m.lat, m.lon, 'w%d' % o.id)
        continue
    b = t.get('boundary'); n = t.get('name'); oid = ('w' if o.from_way() else 'r') + str(o.orig_id())
    if b == 'administrative':
        al = t.get('admin_level')
        if al == '2' and ISO in (t.get('ISO3166-1'), t.get('ISO3166-1:alpha2')): LAND.append(poly(o))
        elif al == '4' and n: PROV.append((t.get('name:en') or n, poly(o)))
        continue
    try: g = poly(o)
    except Exception: continue
    if g is None or g.is_empty: continue
    p = g.representative_point()
    if n and (t.get('leisure') == 'nature_reserve' or b in ('national_park', 'protected_area')): RES.append((t.get('name:en') or n, g))
    look(t, p.y, p.x, oid, ha(g))
LAND = [prep(unary_union(LAND).buffer(.05))] if LAND else []
RG = [(prep(g), g.bounds, n) for n, g in sorted(((n, g) for n, g in RES if not g.is_empty), key=lambda x: x[1].area)]; PG = [(n, prep(g)) for n, g in PROV if g is not None]
def fin(L):
    out = []; ids = set()
    for e in L:
        if e['id'] in ids: continue
        p = Point(e['lon'], e['lat'])
        if LAND and not LAND[0].contains(p): continue
        ids.add(e['id']); r = [n for g, b, n in RG if b[0] <= p.x <= b[2] and b[1] <= p.y <= b[3] and n != e['n'] and g.contains(p)][:3]
        if r: e['in'] = r
        v = next((n for n, g in PG if g.contains(p)), '')
        if v: e['pv'] = v
        out.append(e)
    return out
F, H, G = fin(F), fin(H), fin(G)
json.dump({'built': time.strftime('%Y-%m-%d'), 'fish': F, 'hunt': H, 'water': G}, open(os.path.join(OUT, CC + '.fh.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(CC, 'fishing', len(F), 'hunting', len(H), 'waters', len(G), 'of', len(W), f'{time.time()-T0:.0f}s', flush=True)
