#!/usr/bin/env python3
"""raw/<country>.json (+ New Zealand's official data) -> out/<cc>.json (list), out/<cc>.lines.json, out/index.json"""
import json, re, math, collections, os, sys
from notes import FIX, ADD, WALK, BIG, INFO
from fhpack import fishhunt
from fhnotes import RULES
from farms import MORE
from contactnotes import contacts, skey, CUT
import updates
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw'); O = R.replace('raw', 'out'); os.makedirs(O, exist_ok=True)
C = [('za','south-africa','South Africa'),('na','namibia','Namibia'),('bw','botswana','Botswana'),('ls','lesotho','Lesotho'),('sz','swaziland','Eswatini'),('mz','mozambique','Mozambique'),('zw','zimbabwe','Zimbabwe'),('nz','new-zealand','New Zealand')]
BIGR = re.compile(BIG, re.I)
CAR = re.compile(r"\b(track|road|access|cut ?line|landing strip|airstrip|entrance|boundary|to .* camp|loop road|train|pipeline|power ?line|fence|firebreak|spoor)\b", re.I)
KEEPT = re.compile(r"self.?guid|nature trail|hiking|walk|eagle crag|summit", re.I)
D4 = {0: '', 1: 'Easy', 2: 'Moderate', 3: 'Hard', 4: 'Very hard'}
SAC = {0: 'Easy', 1: 'Moderate', 2: 'Hard', 3: 'Very hard', 4: 'Very hard', 5: 'Very hard'}
DOC = {'Easiest': 'Easy', 'Easy': 'Easy', 'Intermediate': 'Moderate', 'Advanced': 'Hard', 'Expert': 'Very hard'}
fold = lambda s: re.sub(r'[^a-z0-9]+', ' ', __import__('unicodedata').normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip()
def dist(a, b, c, d): return 6371 * 2 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))
def enc(p):
    o = []; a = b = 0
    for x, y in p:
        x = round(x * 1e5); y = round(y * 1e5)
        for v in (x - a, y - b):
            v = ~(v << 1) if v < 0 else v << 1
            while v >= 32: o.append(chr((32 | v & 31) + 63)); v >>= 5
            o.append(chr(v + 63))
        a, b = x, y
    return ''.join(o)
def dec(s):
    o = []; i = a = b = 0
    def n():
        nonlocal i; r = h = 0
        while True:
            c = ord(s[i]) - 63; i += 1; r |= (c & 31) << h; h += 5
            if c < 32: break
        return ~(r >> 1) if r & 1 else r >> 1
    while i < len(s): a += n(); b += n(); o.append((a / 1e5, b / 1e5))
    return o
ln = lambda p: sum(dist(*a, *b) for a, b in zip(p, p[1:]))
def simp(p, tol):                                     # Douglas-Peucker, tolerance in degrees
    if len(p) < 3: return p
    keep = {0, len(p) - 1}; st = [(0, len(p) - 1)]; k = math.cos(math.radians(p[0][0]))
    while st:
        i, j = st.pop(); ax, ay = p[i][1] * k, p[i][0]; bx, by = p[j][1] * k, p[j][0]; L = math.hypot(bx - ax, by - ay); m = 0; mi = None
        for q in range(i + 1, j):
            x, y = p[q][1] * k, p[q][0]; d = abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / L if L else math.hypot(x - ax, y - ay)
            if d > m: m = d; mi = q
        if m > tol: keep.add(mi); st += [(i, mi), (mi, j)]
    return [p[i] for i in sorted(keep)]
strip = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*(>|$)', '', s or '')).strip()

def conv(t, cc):
    """builder trail -> app trail"""
    k = {'m': 'c'}.get(t['k'], t['k']); d = D4[t.get('g') or 0] if k == 'o' else SAC.get(t.get('df'), '')
    t['n'] = re.sub(r'^GW - (\d+ |MTB )?', '', t['n']); t['n'] = {'Track to Mount Inyangani Summit': 'Mount Nyangani (Inyangani)', 'Van Zyls Pass': "Van Zyl's Pass"}.get(t['n'], t['n'])
    o = {'id': cc + '-' + t['id'], 'n': t['n'], 'lat': t['lat'], 'lon': t['lon'], 'p': t.get('pv') or '', 'near': t.get('nr') or '', 'k': k, 's': 'OSM', 'pos': 'map', 'f': [],
         'r': [['Mapped paths' if t.get('area') else 'Mapped tracks' if k == 'o' and t.get('net') else 'Full trail', t.get('km') or None, None, d]]}
    typ, num = t['id'][0], re.sub(r'^\D+', '', t['id']); kind = {'r': 'relation', 'w': 'way', 'x': 'way', 'u': 'way'}.get(typ)
    if typ in 'av': kind = {'n': 'node', 'w': 'way', 'r': 'relation'}.get(t['id'][1:2], 'way')
    o['u'] = t.get('web') if str(t.get('web') or '').startswith('http') else f'https://www.openstreetmap.org/{kind}/{num}'
    if t.get('loop'): o['sh'] = 'Loop'
    if d and k != 'o': o['dh'] = 1
    if t.get('fa'): o['fa'] = t['fa'] if isinstance(t['fa'], list) else [t['fa']]
    ar = [x for x in t.get('in', []) if x != t['n'] and not re.search('^Conservation Area|Marginal Strip|Biosphere|World Heritage|Transfrontier Conservation', x)]
    if ar and not t.get('area'): o['area'] = ar[0]
    if t.get('part'): o['part'] = t['part']
    if t.get('pc') and k != 'o' and not t.get('area'): o['gap'] = t['pc']
    if k == 'o':
        if t.get('sf'): o['sf'] = t['sf']
        if t.get('fd'): o['ford'] = t['fd']
        if t.get('gx', 0) > (t.get('g') or 0) and (t.get('g') or 0): o['gx'] = D4[t['gx']]
        o['ev'] = t.get('ev') or 0
        if t.get('venue'): o['venue'] = 1
        if any(BIGR.search(x) for x in t.get('in', [])) or BIGR.search(t['n']): o['wild'] = 1
    return {a: b for a, b in o.items() if b not in (None, '', [])or a in ('p', 'near', 'f')}
def lines(t, idx=0):
    return {'l': [[idx, x] for x in t.get('l', [])], **({'k': [[idx, x] for x in t['j']]} if t.get('j') else {})}

idx = []; rep = {}
for cc, src, name in C:
    d = json.load(open(f'{R}/{src}.json')); T, LN = {}, {}; lost = collections.Counter(); names = []
    walk = re.compile(WALK[src], re.I) if src in WALK else None
    raw = d['trails']
    if cc == 'za': raw = [t for t in raw if t['k'] == 'o']      # the hand-made South African list stays; only 4x4 is new
    for t in raw:
        where = [t['n']] + t.get('in', [])
        if src == 'mozambique' and t.get('pv') in ('Cabo Delgado', 'Cabo Delgado Province', 'Niassa', 'Niassa Province') : lost['no-go province'] += 1; continue
        if src == 'mozambique' and re.match('Nampula', t.get('pv') or '') and t['lat'] > -14.9: lost['no-go province'] += 1; continue
        if walk and t['k'] != 'o':
            if t.get('area'):
                if not walk.search(t['n']): lost['area not open to walkers'] += 1; names.append(t['n']); continue
            elif any(BIGR.search(x) for x in where) and not any(walk.search(x) for x in where): lost['trail in big-game land'] += 1; names.append(t['n']); continue
            elif CAR.search(t['n']) and not KEEPT.search(t['n']) and not any(walk.search(x) for x in where): lost['vehicle track'] += 1; names.append(t['n']); continue
        if t['k'] == 'o' and t.get('ev') == 1 and re.search(r'\b(skifield|sewerage|quarry)\b', t['n'], re.I): continue
        o = conv(t, cc)
        if cc == 'nz' and t['k'] == 'h' and t.get('km', 0) > 400 and t['n'] in ('Great Walks',): lost['collection'] += 1; continue
        T[o['id']] = o
        if t.get('l'): LN[o['id']] = lines(t)
    # one entry for the Baviaanskloof road
    if cc == 'za':
        B = [o for o in T.values() if re.search(r'^(Road R332|Grasnek Pass|Holgat Pass|Combrinks? Pass|Baviaanskloof Road)', o['n'])]
        if B:
            b0 = max(B, key=lambda o: o['r'][0][1] or 0); r = []; L = {'l': [], 'k': []}
            for i, o in enumerate(sorted(B, key=lambda o: o['lon'])):
                r.append([{'Road R332': 'R332 through the reserve', 'Baviaanskloof Road': 'Eastern end'}.get(o['n'], o['n']), o['r'][0][1], None, o['r'][0][3]])
                l = LN.pop(o['id'], {'l': []}); L['l'] += [[i, x[1]] for x in l['l']]; L['k'] += [[i, x[1]] for x in l.get('k', [])]; T.pop(o['id'])
            n = {**b0, 'id': 'za-baviaanskloof-r332', 'n': 'Baviaanskloof (R332)', 'area': 'Baviaanskloof Nature Reserve', 'r': r, 'wild': 1, 'ev': 3,
                 'chk': updates.BAV,
                 'note': 'Normally a car can drive the 103 km from Willowmore to Zandvlakte, and only a 4x4 may continue through the reserve towards Patensie. There is no fuel on the way. Baviaans Tourism: 044 923 1702. Parks office at Komdomo: 042 283 7912.', 'u': 'https://baviaans.co.za/page/baviaanskloof_info'}
            n.pop('gx', None); T[n['id']] = n; LN[n['id']] = {a: b for a, b in L.items() if b}
    # New Zealand: the official list is the base, the public map fills the gaps
    if cc == 'nz':
        N = json.load(open(f'{R}/doc_nz.json')); by = collections.defaultdict(list)
        for o in T.values(): by[fold(o['n'])].append(o)
        gid = lambda u: re.sub(r'.*/link/([0-9a-f]{32}).*', r'\1', (u or '').lower())
        G = collections.defaultdict(list)
        for k in ('walk_lines', 'bike_lines'):
            for f in N[k]['features']:
                if f.get('_g'): G[k[0] + f['EPISERVERGUID'].replace('-', '').lower()] += [[(y, x) for x, y in p] for p in f['_g']['paths']]
        same = 0
        for k, ap, tm, pg in (('walks', 'h', 'completionTime', 'walkingAndTrampingWebPage'), ('bike', 'c', 'bikingTime', 'mountainBikingTrackWebPage')):
            for f in N[k]['features']:
                if not f.get('name') or not f.get('_g'): continue
                g = gid(f.get(pg)); L = [p for p in G.get(k[0] + g, []) if len(p) > 1]; la, lo = f['_g']['y'], f['_g']['x']; ds = [DOC[x] for x in ('Easiest', 'Easy', 'Intermediate', 'Advanced', 'Expert') if re.search(rf'\b{x}\b', f.get('difficulty') or '')]; ds = list(dict.fromkeys(ds))
                nm = strip(f['name']); i = f'nz-doc-{k[0]}-{g[:12]}'; twins = [o for o in by.get(fold(nm), []) if o['k'] == ap and dist(la, lo, o['lat'], o['lon']) < 12 + (o['r'][0][1] or 0)]
                km = round(sum(map(ln, L)), 1) or None
                if twins and not L:
                    w = max(twins, key=lambda o: o['r'][0][1] or 0); km = w['r'][0][1]; LN[i] = LN.get(w['id'], {'l': []})
                o = {'id': i, 'n': nm, 'lat': round(la, 5), 'lon': round(lo, 5), 'p': '', 'near': '', 'k': ap, 's': 'DOC', 'pos': 'map', 'f': [], 'u': f.get(pg), 'r': [['Full trail', km, None, x] for x in (ds or [''])[:1]], 'see0': strip(f.get('introduction'))}
                if len(ds) > 1: o['hg'] = ds[-1]
                t = strip(f.get(tm)); o['tm'] = t[:48]
                dd = re.match(r'(\d+)(?:\s*[-–]\s*(\d+))?\s*day', t)
                if dd: o['f'] = ['multi']; o['r'][0][2] = int(dd.group(2) or dd.group(1))
                if twins:
                    same += len(twins); o['p'], o['near'], o['area'] = twins[0].get('p', ''), twins[0].get('near', ''), twins[0].get('area', '')
                    if twins[0].get('fa'): o['fa'] = twins[0]['fa']
                    for w in twins: T.pop(w['id'], None); LN.pop(w['id'], None) if w['id'] != i else 0
                if L: LN[i] = {'l': [[0, enc(simp(p, .00009))] for p in L]}
                T[i] = {a: b for a, b in o.items() if b not in (None, '', []) or a in ('p', 'near', 'f')}
        lost['same as official'] = same
        have = {fold(o['n']) for o in T.values() if o['k'] == 'o'}
        for f in N['roads']['features']:
            if not f.get('_g') or f.get('CharValue2') == 'CLSD': lost['closed official road'] += f.get('CharValue2') == 'CLSD'; continue
            L = [[(y, x) for x, y in p] for p in f['_g']['paths'] if len(p) > 1]; km = round(sum(map(ln, L)), 1); nm = strip(f['TechObjectName'])
            if km < .8 or fold(nm) in have or not L: continue
            i = 'nz-doc-r-' + str(f['OBJECTID']); st = max(L, key=len)[0]
            T[i] = {'id': i, 'n': nm if re.search(r'4wd|road|rd|track', nm, re.I) else nm + ' (4WD)', 'lat': round(st[0], 5), 'lon': round(st[1], 5), 'p': '', 'near': '', 'k': 'o', 's': 'DOC', 'pos': 'map', 'f': [], 'ev': 3, 'u': 'https://www.doc.govt.nz/parks-and-recreation/things-to-do/four-wheel-driving/', 'note': 'Listed by the Department of Conservation as a 4WD road with limited access. Ask the local office whether you need a permit or a gate key.', 'r': [['Full track', km, None, '']]}
            LN[i] = {'l': [[0, enc(simp(p, .00009))] for p in L]}
    # researched notes
    miss = []
    for pat, f0 in FIX.get(src, []):
        f = f0
        kk = f.get('only', 'o' if 'Pass' in pat or 'Road' in pat else 'hrc'); hit = [o for o in T.values() if re.search(pat, o['n']) and o['k'] in kk]
        if not hit: miss.append(pat)
        for o in hit:
            f = dict(f0); f.pop('only', None); dv = f.pop('diff', None); o.pop('dh', None) if dv else 0; dy = f.pop('days', None); ex = f.pop('f', [])
            if dv: [r.__setitem__(3, dv) for r in o['r']]; o.pop('gx', None)
            if dy: o['r'][0][2] = dy
            o.update({a: b for a, b in f.items()}); o['f'] = sorted(set(o['f'] + ex))
    see = d.get('sights', [])
    for c, n, k, pat, pos, f in ADD:
        if c != src: continue
        if any(re.search(re.escape(n.split(' from')[0].split(' viewpoint')[0]), o['n'], re.I) and o['k'] == k for o in T.values()): continue
        if n == 'Mount Nyangani' and any('Nyangani (' in o['n'] for o in T.values()): continue
        p = next(((s[2], s[3]) for s in see if pat and re.search(pat, s[0], re.I)), None) or pos
        if not p: miss.append(n); continue
        f = dict(f); g = f.pop('g', None)
        T[f'{cc}-add-{fold(n).replace(" ", "-")}'] = {'id': f'{cc}-add-{fold(n).replace(" ", "-")}', 'n': n, 'lat': p[0], 'lon': p[1], 'p': '', 'k': k, 's': 'WEB', 'pos': 'map', 'f': [], **({'ev': 3} if k == 'o' else {}), **f}
    # nearest town where it is unknown
    tw = [t for t in d['towns'] if t[3] in ('city', 'town', 'village')]
    for o in T.values():
        o['cc'] = cc
        if not o.get('near') and tw: o['near'] = min(tw, key=lambda t: (t[1] - o['lat']) ** 2 + ((t[2] - o['lon']) * .75) ** 2 * (1 if t[3] != 'village' else 1.6))[0]
        if not o.get('p'):
            q = min((x for x in d['trails'] if x.get('pv')), key=lambda t: (t['lat'] - o['lat']) ** 2 + (t['lon'] - o['lon']) ** 2, default=None)
            if q and dist(q['lat'], q['lon'], o['lat'], o['lon']) < 40: o['p'] = q['pv']
        o['p'] = re.sub(r' (Province|Region|District)$', '', o['p']); o['r'] = [[a, b, c or None, e] for a, b, c, e in o['r']]
        if re.fullmatch(r'((hiking|walking|nature|mountain|river|bush|zebra|leopard) )?(trail|track|path|walk|route)( no\.? ?\d+| \d+)?|4\*4 track|(cut ?line|access)( road)?', o['n'], re.I): o['n'] += ', ' + (o.get('area') or o['near'] or '')
        if o['id'] in LN and LN[o['id']].get('l'): o['ln'] = 1
        if src == 'zimbabwe' and o['n'].startswith('Matobo'): o['wild'] = 1
        if len(o['n']) > 90: o['n'] = o['n'][:88] + '…'
    # campsites and picnic spots
    S = []; dc = []
    FN = {'toilets': 'Toilets', 'water': 'Drinking water', 'showers': 'Showers', 'power': 'Power points', 'caravans': 'Caravans', 'tents': 'Tents', 'cabins': 'Cabins', 'internet': 'Wi-Fi', 'wifi': 'Wi-Fi', 'pool': 'Pool', 'food': 'Restaurant', 'shop': 'Shop', 'bbq': 'Braai', 'braai': 'Braai', 'fire': 'Fire place', 'dogs': 'Dogs allowed', 'tables': 'Tables', 'shelter': 'Shelter', 'wheel': 'Wheelchair access', 'parking': 'Parking'}
    if cc == 'nz':
        DF = [(r'Showers - hot|hot shower', 'Hot showers'), (r'Shower', 'Showers'), (r'Toilets', 'Toilets'), (r'Water', 'Drinking water'), (r'Powered', 'Power points'), (r'BBQ|Fire pit|cooking shelter', 'Braai'), (r'Boat', 'Boat launch')]
        for f in N['camps']['features']:
            if not f.get('_g'): continue
            fa = [b for a, b in DF if re.search(rf'(^|, ){a}', f.get('facilities') or '')]; fa = [x for x in dict.fromkeys(fa) if not (x == 'Showers' and 'Hot showers' in fa)]
            s = {'k': 'c', 'n': strip(f['name']), 'lat': round(f['_g']['y'], 5), 'lon': round(f['_g']['x'], 5), 'fa': fa, 'w': f.get('staticLink'), 'cc': cc, 's': 'DOC', 'x': strip(f.get('introduction')), 'pl': f.get('place')}
            ex = []
            if f.get('free') == 'Yes': ex.append('Free')
            if f.get('bookable') == 'Yes': ex.append('Booking needed')
            if (f.get('dogsAllowed') or '').startswith('No dogs'): ex.append('No dogs')
            if f.get('access'): ex.append('Access: ' + f['access'].lower())
            if ex: s['ex'] = ex
            dc.append(s); S.append({a: b for a, b in s.items() if b not in (None, '', [])})
    if cc != 'za':
        for s in d['spots']:
            if src == 'mozambique' and (re.match('Cabo Delgado|Niassa', s.get('pv') or '') or re.match('Nampula', s.get('pv') or '') and s['lat'] > -14.9): lost['spot in no-go province'] += 1; continue
            if not s.get('n') and s['k'] == 't': s['n'] = 'Campsite near ' + s['nr'] if s.get('nr') else 'Campsite'
            if cc == 'nz' and s['k'] == 't' and any(dist(s['lat'], s['lon'], q['lat'], q['lon']) < .4 for q in dc if abs(q['lat'] - s['lat']) < .005): lost['camp same as official'] += 1; continue
            o = {'k': 'c' if s['k'] == 't' else 'p', 'n': s.get('n') or '', 'lat': s['lat'], 'lon': s['lon'], 'cc': cc, 'fa': [FN.get(x, x) for x in (s.get('fa') or [])] if isinstance(s.get('fa'), list) else None, 'w': s.get('w'), 'pl': next(iter(s.get('in', [])), None) or (s.get('nr') and 'near ' + s['nr'])}
            if s.get('fee') in ('no', 0): o['ex'] = ['Free']
            if cc != 'nz' and any(BIGR.search(x) for x in s.get('in', [])): o['wild'] = 1
            S.append({a: b for a, b in o.items() if b not in (None, '', []) or a == 'n'})
    FH = fishhunt(cc, src, R, d['towns'], BIGR, N if cc == 'nz' else None); S += FH
    L = sorted(T.values(), key=lambda o: o['n']); M = [o for o in L if cc != 'nz' or o['lon'] > 160 and -47.5 < o['lat'] < -34]; box = [min(o['lat'] for o in M), min(o['lon'] for o in M), max(o['lat'] for o in M), max(o['lon'] for o in M)]  # New Zealand: main islands only, the rest lies across the date line
    near = {o['near'] for o in L}; PL = [[t[0], t[1], t[2]] for t in d['towns'] if t[3] in ('city', 'town') or t[0] in near] if cc != 'za' else []
    see = [[s[0], s[2], s[3], int(float(re.sub(r'[^\d.].*', '', str(s[4])) or 0))] for s in d.get('sights', []) if s[1] == 'peak' and re.match(r'\d', str(s[4]))] if cc != 'za' else []
    S = [x for x in S if not updates.DROP.match(x.get('n') or '') and not (cc == 'bw' and 'Nkasa Rupara' in (x.get('pl') or ''))]; cm = {}
    ct, _, cn_ = contacts(cc, src, R, L, S, True); W0 = R.replace('world/raw', 'wsite')
    def notes(a):
        for x in a:
            q = updates.spot(x, cc, [ct[i][1] for i in x.get('ci', [])])
            if q: x['nt'] = q
    notes(S)
    if cc == 'za':                                          # the hand-checked South African trails and campsites have files of their own
        V = R.replace('world/raw', 'old'); T0 = json.load(open(f'{V}/trails.json')); S0 = json.load(open(f'{V}/spots.json')); _, _, n2 = contacts(cc, src, R, T0, S0, True, ct); cn_ = {k: cn_[k] + n2[k] for k in cn_}
        for t in T0: t.update(updates.TRAILS.get(t['id'], {}))
        notes(S0)
        for x in S0: x.pop('ph', None)
        for f, a in (('trails', T0), ('spots', S0)): json.dump(a, open(f'{W0}/{f}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('   website', cc, sum(bool(x.get('w') or any(ct[i][4] for i in x.get('ci', []))) for x in L + S + (T0 + S0 if cc == 'za' else [])), 'of', len(L + S + (T0 + S0 if cc == 'za' else [])), 'notes', sum('nt' in x for x in S + (S0 if cc == 'za' else [])))
    print('   contacts', cc, cn_, len(ct), 'different ones')
    for s in S: s.pop('ph', None); s.pop('em', None)
    json.dump({'t': L, 's': S, 'pl': PL, 'pk': see, 'ct': ct, **({'cm': cm} if cm else {})}, open(f'{O}/{cc}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump([{'id': i, **l} for i, l in LN.items() if i in T and l.get('l')], open(f'{O}/{cc}.lines.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    k = collections.Counter(o['k'] for o in L); idx.append({'cc': cc, 'n': name, 'box': box, 'built': d['built'], 'k': dict(k), 'camps': sum(s['k'] == 'c' for s in S), 'picnic': sum(s['k'] == 'p' for s in S), 'fish': sum(s['k'] == 'f' for s in S), 'hunt': sum(s['k'] == 'g' for s in S), 'fh': RULES[cc], 'more': MORE.get(cc), **INFO[cc]})
    rep[cc] = names; print(cc, dict(k), 'camps', idx[-1]['camps'], 'picnic', idx[-1]['picnic'], 'fishing', idx[-1]['fish'], 'hunting', idx[-1]['hunt'], dict(lost), 'NOT FOUND' if miss else '', miss, os.path.getsize(f'{O}/{cc}.json') // 1000, 'kB', os.path.getsize(f'{O}/{cc}.lines.json') // 1000, 'kB')
json.dump(idx, open(f'{O}/index.json', 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(rep, open(f'{O}/../dropped.json', 'w'), ensure_ascii=False, indent=0)
