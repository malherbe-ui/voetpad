"""raw/<country>.fh.json + New Zealand's official hunting and Taupo data + our list of waters -> fishing (f) and hunting (g) places"""
import json, re, math, os, collections
from shapely.geometry import Polygon
from shapely.ops import unary_union
from fhnotes import WATERS, HUNTR, HR, SHUT, BAD
from farms import FARMS, NT, RIGHTS
fold = lambda s: re.sub(r'[^a-z0-9]+', ' ', __import__('unicodedata').normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip()
def dist(a, b, c, d): return 6371 * 2 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))
strip = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*(>|$)', '', s or '')).strip()
NOTF = re.compile(r'\b(street|road|airstrip|reception|gate|parking|estate|disused|hatchery|abandoned|academy|museum|monument|memorial|no fishing|prohibited|not allowed|closed)\b|^(anglers?|fishing|trout|angling)$', re.I)
PLACEF = re.compile(r'\b(club|klub|vereniging|spot|plek|lodge|camp|fishing|fly ?fish\w*|pesca|trout (farm|hideaway|dam|lake|pond|fishery)|hengeloord|visgat|pond|dam|lake|pool)\b', re.I)
HN = re.compile(r'\b(hunting|jagd\w*|jagt(ers?v\w*|plaas|kamp)?|jagters\w*|jag(plaas|kamp|veld|klub|lodge)|safari area|coutadas?|ca[cç]a|bow ?hunt\w*)\b', re.I)
ASSOC = re.compile(r'veree?nigi?i?ng|association|\bclub\b|klub|verband', re.I)
GEN = r'(fishing|angling) (club|pond|park|pier|dam|spot|area|lake)|trout (dam|pond)( \d+)?|catfish dam'
SEEN = set()
def web(t):
    for a in ('website', 'contact:website', 'url'):
        if (t.get(a) or '').startswith('http'): return t[a]
def fee(t): return {'no': 'Free', 'yes': 'There is a fee'}.get(t.get('fee'))
def fishhunt(cc, src, R, towns, BIGR, doc):
    d = json.load(open(f'{R}/{src}.fh.json')); out = []; lost = collections.Counter(); tw = [t for t in towns if t[3] in ('city', 'town', 'village')]
    def near(la, lo): return min(tw, key=lambda t: (t[1] - la) ** 2 + ((t[2] - lo) * .8) ** 2 * (1 if t[3] != 'village' else 1.6))[0] if tw else ''
    def nogo(e): return src == 'mozambique' and (re.match('Cabo Delgado|Niassa', e.get('pv') or '') or re.match('Nampula', e.get('pv') or '') and e['lat'] > -14.9 or not e.get('pv') and e['lat'] > -14.9 and e['lon'] > 35)
    def put(o):
        q = (round(o['lat'], 4), round(o['lon'], 4), o['k'])
        if q in SEEN and not o.get('top'): lost['same place in the next country'] += 1; return
        SEEN.add(q)
        o['cc'] = cc; o['near'] = o.get('near') or near(o['lat'], o['lon']); out.append({a: b for a, b in o.items() if b not in (None, '', [], 0)})
    # 1. well-known waters, positions from the map
    W = d['water']; T = lambda e: e['t']
    def find(rx, how):
        c = [e for e in W + d['fish'] if re.fullmatch(rx, e['n'], re.I) or re.fullmatch(rx, T(e).get('name') or '', re.I)]
        if how.startswith('near:'):
            a, b = map(float, how[5:].split(',')); c = [e for e in c if dist(a, b, e['lat'], e['lon']) < 15]; return min(c, key=lambda e: dist(a, b, e['lat'], e['lon']), default=None)
        c = [e for e in c if 'highway' not in T(e) and T(e).get('man_made') != 'survey_point']
        if how == 'water': c = [e for e in c if T(e).get('natural') == 'water' or T(e).get('landuse') == 'reservoir'] or [e for e in c if T(e).get('waterway') == 'dam']
        if how == 'leisure': c = [e for e in c if T(e).get('leisure') or T(e).get('boundary')] or c
        if how == 'place': c = [e for e in c if T(e).get('place')] or c
        rank = {'city': 5, 'town': 4, 'village': 3, 'hamlet': 2}
        return max(c, key=lambda e: (e.get('ha', 0) > 0 and how != 'place', rank.get(T(e).get('place'), 0), bool(T(e).get('tourism') or T(e).get('leisure')), e.get('ha', 0)), default=None)
    miss = []
    for s, n, rx, how, wt, sp, x, sr in WATERS:
        if s != src: continue
        e = find(rx, how)
        if not e: miss.append(n); continue
        put({'k': 'f', 'n': n, 'lat': e['lat'], 'lon': e['lon'], 'sp': sp, 'x': x, 'sr': sr, 'top': 1, 'wt': wt, 'ty': 'Fishing water', 'p': e.get('pv'), 'shut': SHUT.get(n)})
    known = [(o['lat'], o['lon'], fold(o['n'])) for o in out]
    # 2. fishing places on the public map
    for e in d['fish']:
        t = e['t']; n = strip(e['n']); why = None
        if nogo(e): why = 'no-go province'
        elif re.match(BAD, n, re.I): why = 'checked by eye'
        elif 'highway' in t or t.get('man_made') == 'survey_point' or t.get('waterway') in ('stream', 'river', 'canal', 'ditch', 'drain'): why = 'road or river name'
        elif t.get('access') in ('private', 'no') or 'abandoned' in t or 'disused' in t: why = 'private or closed'
        elif t.get('shop') or t.get('place') or t.get('office') or t.get('amenity') in ('restaurant', 'bar', 'pub', 'fast_food', 'cafe', 'bank', 'school', 'social_facility', 'parking', 'place_of_worship', 'events_venue', 'marketplace', 'college', 'university', 'research_institute', 'toilets', 'shelter', 'bench', 'post_office', 'community_centre', 'clinic', 'fuel') and not e['tag']: why = 'shop, restaurant or suburb'
        elif t.get('landuse') in ('residential', 'fishfarm', 'aquaculture', 'commercial', 'industrial', 'retail') or t.get('leisure') in ('golf_course', 'pitch', 'playground', 'swimming_area') and not e['tag'] or t.get('tourism') in ('aquarium', 'museum', 'information', 'artwork', 'gallery'): why = 'not a fishing place'
        elif n and NOTF.search(n) and not e['tag']: why = 'not a fishing place'
        elif not e['tag'] and not (t.get('tourism') or t.get('leisure') or t.get('club') or t.get('natural') == 'water') and not PLACEF.search(n): why = 'name only'
        elif 'no fishing' in (n + ' ' + t.get('description', '')).lower(): why = 'no fishing'
        elif any(dist(e['lat'], e['lon'], a, b) < (3 if fold(n) == c else .6 if n and c and (c.startswith(fold(n)) or fold(n).startswith(c)) else .05) for a, b, c in known): why = 'double'
        if why: lost[why] += 1; continue
        club = t.get('club') or re.search(r'\b(club|klub|vereniging|association)\b', n, re.I); stay = t.get('tourism') in ('camp_site', 'caravan_site', 'chalet', 'guest_house', 'hotel', 'apartment', 'motel', 'hostel', 'wilderness_hut') or t.get('leisure') == 'resort' or re.search(r'\b(lodge|camp|resort)\b', n, re.I)
        ty = 'Angling club' if club else 'Place to stay, with fishing' if stay else 'Dam or lake' if t.get('natural') == 'water' or t.get('landuse') == 'reservoir' else 'Fishing pier' if t.get('man_made') == 'pier' else 'Fishing spot'
        nr = near(e['lat'], e['lon']); r = next((x for x in e.get('in', []) if 'Biosphere' not in x), None)
        if re.fullmatch(GEN, n, re.I): n += ', ' + nr
        if re.search('charter', n, re.I): ty = 'Fishing charters'
        if not n: n = ('Fishing in ' + r) if r else 'Fishing spot near ' + nr
        cond = 'permit' if t.get('fishing') == 'permit' or t.get('access') == 'permit' else None
        put({'k': 'f', 'n': n, 'lat': e['lat'], 'lon': e['lon'], 'ty': ty, 'pl': r, 'near': nr, 'p': e.get('pv'), 'w': web(t), 'ph': t.get('phone') or t.get('contact:phone') or t.get('contact:mobile'), 'em': t.get('email') or t.get('contact:email'), 'ex': [x for x in (fee(t), 'You need a permit here' if cond else None, 'Members or customers only' if t.get('access') in ('customers', 'members') else None) if x], 'wild': 1 if cc != 'nz' and any(BIGR.search(x) for x in e.get('in', [])) else 0, 'ev': 2 if e['tag'] else 1})
        known.append((e['lat'], e['lon'], fold(e['n'])))
    # 3. hunting
    hk = []
    if cc == 'za':
        for n, rx in HUNTR:
            e = find(rx, 'leisure')
            if not e: miss.append(n); continue
            put({'k': 'g', 'n': n, 'lat': e['lat'], 'lon': e['lon'], 'ty': 'Provincial reserve with hunts', 'ha': e.get('ha'), 'p': e.get('pv'), 'sr': HR, 'top': 1, 'x': 'The province sells hunts here, roughly from May to September. Some reserves close to other visitors then. Phone the reserve before you plan a hunt or a hike.' + (' One outfitter, Graham Sales Safaris, holds the hunting rights here.' if n in RIGHTS else '')}); hk.append((e['lat'], e['lon'], fold(n)))
    for e in sorted(d['hunt'], key=lambda e: -e.get('ha', 0)):
        t = e['t']; n = strip(e['n']); why = None
        if nogo(e): why = 'no-go province'
        elif re.match(BAD, n, re.I): why = 'checked by eye'
        elif 'highway' in t or t.get('man_made') == 'survey_point' or t.get('amenity') or t.get('leisure') == 'hunting_stand' or t.get('shop') or t.get('place') in ('suburb', 'locality', 'neighbourhood') and not re.search('coutada|safari area', n, re.I) or t.get('natural') or t.get('waterway'): why = 'road, shop, shooting range or name'
        elif not n or re.search(r'\bhide\b', n, re.I): why = 'no name, or only a hide'
        elif not e['tag'] and not HN.search(n): why = 'name only'
        elif any(dist(e['lat'], e['lon'], a, b) < 60 and fold(n) == c and n != 'Hunting Camp' for a, b, c in hk): why = 'double'
        if why: lost['hunt: ' + why] += 1; continue
        st = re.search('safari area|coutada|hunting (area|block|concession)|wildlife management', n, re.I)
        ty = "Hunters' association" if ASSOC.search(n) else ('Hunting concession' if re.search('coutada', n, re.I) else 'State safari area' if cc == 'zw' else 'Hunting block') if st else 'Hunting farm, lodge or outfitter'
        n = n.rstrip('.'); n = 'Hunting camp near ' + near(e['lat'], e['lon']) if n == 'Hunting Camp' else n.replace('Coutada Official', 'Coutada Oficial')
        put({'k': 'g', 'n': n, 'lat': e['lat'], 'lon': e['lon'], 'ty': ty, 'ha': e.get('ha'), 'p': e.get('pv'), 'pl': next((x for x in e.get('in', []) if 'Biosphere' not in x), None), 'w': web(t), 'ph': t.get('phone') or t.get('contact:phone') or t.get('contact:mobile'), 'em': t.get('email') or t.get('contact:email'), 'wild': 1 if st and cc != 'nz' else 0}); hk.append((e['lat'], e['lon'], fold(n)))
    nt = collections.Counter()
    for c, n, la, lo, ap, nr, ph, em, w, x in FARMS:
        if c != cc: continue
        q = next((o for o in out if o['k'] == 'g' and fold(o['n']).split()[:1] == fold(n).split()[:1] and dist(o['lat'], o['lon'], la, lo) < 60), None)
        if q: q.update({a: b for a, b in (('ph', ph), ('em', em), ('w', w)) if b and not q.get(a)}); q['top'] = 1; lost['hunt: farm already on the map'] += 1; continue
        if ap: k = nt[(la, lo)]; nt[(la, lo)] += 1; la, lo = round(la + .006 * math.sin(k * 2.1) * (k > 0), 5), round(lo + .006 * math.cos(k * 2.1) * (k > 0), 5)
        pv = min((e for e in d['hunt'] + d['fish'] if e.get('pv')), key=lambda e: dist(e['lat'], e['lon'], la, lo), default={}).get('pv') if cc != 'za' or not ap else None
        put({'k': 'g', 'n': n, 'lat': la, 'lon': lo, 'ty': 'Hunting farm or outfitter', 'near': nr, 'ph': ph, 'em': em, 'w': w, 'x': x, 'ap': ap, 'top': 2, 'by': 1 if n == 'Springboknek' else None, 'sr': None if cc == 'za' else NT})
    if doc:
        G = collections.defaultdict(list)
        for f in doc['hunt']['features']:
            n = strip(f.get('HuntBlockName') or f.get('PermitArea')); st = f.get('HuntStatus')
            if not n or not f.get('_g') or st not in ('Permitted', 'Restricted'): lost['hunt: official, no outline'] += 1; continue
            G[(n, st, f.get('PermitArea'))].append(f)
        for (n, st, pa), fs in G.items():
            ps = [Polygon(r).buffer(0) for f in fs for r in f['_g'].get('rings', []) if len(r) > 3]; g = unary_union([p for p in ps if not p.is_empty]) if ps else None
            if g is None or g.is_empty:
                r = next((r for f in fs for r in f['_g'].get('rings', []) if r), None)
                if not r: lost['hunt: official, no outline'] += 1; continue
                x, y = r[0][:2]
            else:
                g = max(g.geoms, key=lambda q: q.area) if hasattr(g, 'geoms') else g; p = g.representative_point(); x, y = p.x, p.y
            f = max(fs, key=lambda f: f.get('ModifiedDate') or 0); bt = f.get('BlockType'); ha = round(sum(f.get('Ha') or 0 for f in fs))
            c = lambda a: next((strip(f[a]) for f in fs if f.get(a) and not re.search(r'refer to doc|^(none|n/?a|no|nil|-)\.?$', strip(f[a]), re.I)), None)
            ex = [f'{l}: {c(a)}' for l, a in (('Dates', 'DateConditions'), ('Access', 'AccessConditions'), ('Dogs', 'DogConditions'), ('Conditions', 'SpecialConditions')) if c(a)]
            ty = 'Game bird area' if bt == 'Gamebird' else 'Ballot block for the roar' if bt in ('Roar', 'Balloted Roar block') else 'Recreational hunting area' if bt == 'RHA' else 'Open hunting area' if st == 'Permitted' else 'Restricted hunting area'
            u = f.get('HuntingWebPage'); yr = __import__('time').strftime('%Y', __import__('time').gmtime((f.get('ModifiedDate') or 0) / 1000)) if f.get('ModifiedDate') else None
            put({'k': 'g', 'n': n, 'lat': round(y, 5), 'lon': round(x, 5), 'ty': ty, 'ha': ha, 'pl': pa.replace('Ristricted', 'Restricted') if pa and fold(pa) != fold(n) and not re.search('not available|<null>|^(wark|gbi)$', pa, re.I) else None, 's': 'DOC', 'w': u if str(u).startswith('http') else None, 'ex': ex, 'yr': yr, 'top': 1 if bt == 'RHA' else 0})
        for f in doc['taupo']['features']:
            if f.get('_g'): put({'k': 'f', 'n': f['NAME'], 'lat': round(f['_g']['y'], 5), 'lon': round(f['_g']['x'], 5), 'ty': 'Fishing water', 'p': 'Waikato', 'pl': 'Taupō Fishing District', 'sp': ['Rainbow trout', 'Brown trout'], 's': 'DOC', 'top': 1, 'wt': 1, 'x': 'Part of the Taupō trout fishery. You need the Taupō licence here, not the Fish & Game one.', 'w': 'https://www.doc.govt.nz/parks-and-recreation/places-to-go/central-north-island/places/taupo-trout-fishery/'})
    print('   fishing and hunting', cc, dict(collections.Counter(o['k'] for o in out)), dict(lost), 'NOT FOUND' if miss else '', miss); return out
