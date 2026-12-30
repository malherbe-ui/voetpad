"""Who to phone or email. Offices were read from their own or official pages on 26 December 2026. Own numbers come from contacts.py (OpenStreetMap)."""
import re, math, json, os
DATE = '26 December 2026'
def dist(a, b, c, d): return 6371 * 2 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))
CC = {'za': '27', 'na': '264', 'bw': '267', 'ls': '266', 'sz': '268', 'mz': '258', 'zw': '263', 'nz': '64'}
# name, phone, email, page
SANP = ['SANParks reservations', '+27 12 428 9111', 'reservations@sanparks.org', 'https://www.sanparks.org/contact/reservations']
KRUG = ['Kruger National Park office', '+27 13 735 4000', 'reservations@sanparks.org', 'https://www.sanparks.org/contact/reservations']
MAPU = ['Mapungubwe reception', '+27 15 534 7923', 'mapungubwe@sanparks.org', 'https://www.sanparks.org/contact/reservations']
CAPE = ['CapeNature reservations', '+27 87 087 8250', 'reservation.alert@capenature.co.za', 'https://www.capenature.co.za/contact-us']
EZEM = ['Ezemvelo KZN Wildlife reservations', '+27 33 845 1000', 'bookings@kznwildlife.com', 'https://www.kznwildlife.com/']
ECPT = ['Eastern Cape Parks and Tourism', '+27 43 492 0881', 'info@ecpta.co.za', 'https://visiteasterncape.co.za/']
MTPA = ['Mpumalanga Tourism and Parks', '+27 13 065 0859', 'info@mtpa.co.za', '']
JCPZ = ['Johannesburg City Parks and Zoo', '+27 11 712 6600', '', 'https://www.jhbcityparksandzoo.com/']
NWR = ['Namibia Wildlife Resorts', '+264 61 285 7200', 'reservations@nwr.com.na', 'https://www.nwr.com.na/']
DWG = ['Wildlife and National Parks, Gaborone', '+267 318 0774', 'dwnp@gov.bw', '']
DWM = ['Wildlife and National Parks, Maun', '+267 686 1265', 'dwnp@gov.bw', '']
BGP = ['Big Game Parks reservations', '+268 2528 1000', 'reservations@biggameparks.org', 'https://biggameparks.org/']
MALO = ['Malolotja reserve office', '+268 7806 8934', 'malolotja.info@entc.org.sz', '']
MAGA = ['Magadzavane, Mlawula reserve', '+268 7806 9261', 'magadzavane.info@entc.org.sz', '']
DOC = ['Department of Conservation', '0800 275 362', '', 'https://www.doc.govt.nz/footer-links/contact-us/']
VC = [('Arthur\'s Pass', -42.94, 171.56, 'arthurspassvc'), ('Te Anau', -45.42, 167.71, 'fiordlandvc'), ('Aoraki/Mount Cook', -43.73, 170.09, 'mtcookvc'), ('St Arnaud', -41.80, 172.85, 'nelsonlakesvc'), ('Haast', -43.88, 169.04, 'haastvc'), ('Wānaka', -44.70, 169.14, 'mtaspiringvc'), ('Dunedin', -45.87, 170.50, 'dunedinvc'), ('Christchurch', -43.53, 172.63, 'christchurchvc'), ('Nelson', -41.27, 173.28, 'nelsonvc'), ('Auckland', -36.84, 174.77, 'aucklandvc'), ('North Egmont', -39.27, 174.09, 'egmontvc')]
SP_ = 'https://www.sanparks.org/parks/'
SPP = [(r'kruger', 'kruger'), (r'addo', 'addo-elephant'), (r'agulhas', 'agulhas'), (r'augrabies', 'augrabies-falls'), (r'bontebok', 'bontebok'), (r'camdeboo', 'camdeboo'), (r'garden route|tsitsikamma|knysna|wilderness national', 'garden-route'), (r'golden gate', 'golden-gate-highlands'), (r'tankwa', 'tankwa-karoo'), (r'karoo national', 'karoo'), (r'kgalagadi|kalahari gemsbok', 'kgalagadi'), (r'mapungubwe', 'mapungubwe'), (r'marakele', 'marakele'), (r'mokala', 'mokala'), (r'mountain zebra', 'mountain-zebra'), (r'namaqua', 'namaqua'), (r'richtersveld', 'ai-ais-richtersveld'), (r'table mountain', 'table-mountain'), (r'west coast', 'west-coast')]
LWR = ['Limpopo Wildlife Resorts', '+27 15 293 8015', 'reservations.lwr@ledet.gov.za', 'https://www.lwr.gov.za/']
NWPB = ['North West Parks and Tourism Board', '+27 18 397 1500', 'info@nwpb.org.za', '']
GOEG = ['Goegap Nature Reserve', '+27 27 718 9906', 'goegapnr@ncpg.gov.za', 'http://denc.ncpg.gov.za/index.php/component/sppagebuilder/?view=page&id=6&Itemid=40']
ROLF = ['Rolfontein Nature Reserve', '+27 53 664 0900', 'rolfonteinnr@gmail.com', 'http://denc.ncpg.gov.za/index.php/component/sppagebuilder/?view=page&id=8&Itemid=43']
DOOR = ['Doornkloof Nature Reserve', '+27 51 753 3006', '', 'https://www.experiencenortherncape.com/plan-your-trip/general-information/']
OORL = ['Oorlogskloof Nature Reserve', '+27 27 218 1159', '', 'https://www.experiencenortherncape.com/plan-your-trip/general-information/']
WITS = ['Witsand Nature Reserve', '+27 83 656 2117', '', 'https://www.experiencenortherncape.com/plan-your-trip/general-information/']
WILP = ['Willem Pretorius Resort', '+27 60 968 3262', '', 'https://www.destea.gov.za/?page_id=4001']
GROE = ['Groenkloof Nature Reserve', '+27 12 358 8188', 'groenkloofnaturereserver3@tshwane.gov.za', 'https://www.tshwane.gov.za/?page_id=5291']
FAER = ['Faerie Glen Nature Reserve', '+27 12 358 1510', '', 'https://www.tshwane.gov.za/?page_id=5493']
WOND = ['Wonderboom Nature Reserve', '+27 12 358 1792', 'wonderboom@tshwane.gov.za', 'https://www.tshwane.gov.za/?page_id=5481']
RIET = ['Rietvlei Nature Reserve', '+27 12 358 1811', 'rietvlein@tshwane.gov.za', 'https://www.tshwane.gov.za/?page_id=5505']
KWAL = ['Kwalate Safaris, who run this campsite', '+267 686 5551', 'kwalatesafari@gmail.com', '']
XOMA = ['Xomae Group, who run this campsite', '+267 686 2221', 'bookings@xomaesites.com', 'https://www.xomaesites.com/']
SKLC = ['SKL Camps, who run this campsite', '+267 686 5365', 'reservations@sklcamps.co.bw', 'https://www.sklcamps.com/']
BIGF = ['Bigfoot Tours, who run this campsite', '+267 395 3360', '', 'https://www.bigfoottours.co.bw/']
ZIMP = ['ZimParks central reservations', '+263 24 270 6077', 'bookings@zimparks.org.zw', 'https://book.zimparks.org.zw/']
MAPN = ['Maputo National Park reservations', '+258 85 600 0900', 'reservas@parquemaputo.gov.mz', 'https://parquemaputo.gov.mz/en/contact/']
GORO = ['Gorongosa National Park', '+258 82 308 2252', 'contact@gorongosa.org', 'https://www.gorongosa.org/']
LIMN = ['Limpopo National Park', '+258 84 301 1719', '', 'https://www.anac.gov.mz/en/parques/limpopo/']
TSEH = ["Ts'ehlanyane and Bokong booking office", '+266 22 460 723', '', 'https://tracks4africa.co.za/listings/item/w241832/tsehlanyane-national-park/']
SEHL = ['Sehlabathebe bookings, See Lesotho', '', 'info@seelesotho.com', 'https://seelesotho.com/sehlabathebe-national-park/']
BODY = {
 'zw': [(r'^(?!.*antelope).*(national park|recreational park|safari area|botanical (garden|reserve)|zimparks|parks and wildlife)', ZIMP)],
 'mz': [(r'maputo (national park|special reserve|elephant)|reserva especial de maputo|parque nacional de maputo', MAPN), (r'gorongosa', GORO), (r'limpopo national|nacional do limpopo', LIMN)],
 'ls': [(r"ts.?ehlanyane|bokong", TSEH), (r'sehlabathebe', SEHL)],
 'za': [
  (r'mapungubwe national', MAPU), (r'kruger national park|^(lower sabie|skukuza|satara|olifants|letaba|pretoriuskop|berg-en-dal|punda maria|shingwedzi|mopani|crocodile bridge)\b.*(camp)?', KRUG),
  (r'\b(addo elephant|agulhas|augrabies( falls)?|bontebok|camdeboo|garden route|tsitsikamma|golden gate( highlands)?|karoo|tankwa.karoo|kgalagadi|kalahari gemsbok|marakele|meerkat|mokala|mountain zebra|namaqua|richtersveld|table mountain|west coast) (national|transfrontier) park|south african national parks', SANP),
  (r'^cape ?nature$|\b(anysberg|assegaaibos|boosmansbos|cederberg|de hoop|de mond|gamkaberg|geelkrans|goukamma|grootvadersbosch|groot ?winterhoek|haweqwa|hottentots.holland|jonkershoek|kammanassie|keurbooms ?river|knersvlakte|limietberg|marloth|matjies ?rivier|outeniqua|robberg|rocherpan|salmonsdam|swartberg|towerkop|vrolijkheid|walker bay|kogelberg) (nature reserve|wilderness( area)?)|^vrolijkheid$', CAPE),
  (r"ukhahlamba|\b(i?mfolozi|hluhluwe|ithala|weenen|u?mkhuze|ndumu|ndumo|oribi gorge|krantzkloof|chelmsford|umlalazi|royal natal|giant'?s castle|kamberg|lotheni|cobham|harold johnson|vernon crookes|umtamvuna|kenneth stainbank|spioenkop|midmar|albert falls|wagendrift|dlinza|ongoye|nkandla|cathedral peak|highmoor|injisuthi|monk'?s cowl|garden castle|umhlanga lagoon|beachwood|enseleni)\b(?!.*(road|street))|ezemvelo kzn", EZEM),
  (r'\b(baviaanskloof|mpofu|fort fordyce|tsolwana|dwesa|cwebe|hluleka|mkambati|silaka|commando drift|oviston|thomas baines|great fish river|groendal|formosa|hamburg|east london coast) ?.*(reserve|wilderness)|eastern cape parks', ECPT),
  (r'\b(blyde river|mac.mac|loskop dam|mahushe shongwe|nooitgedacht dam|ohrigstad dam|songimvelo|verloren valei|barberton|andover|manyeleti|mthethomusha) ?.*(reserve|forest)', MTPA),
  (r'johannesburg city parks', JCPZ),
  (r'^groenkloof', GROE), (r'^faerie glen', FAER), (r'^wonderboom (nature|nr)', WOND), (r'^rietvlei nature', RIET), (r'goegap', GOEG), (r'rolfontein', ROLF), (r'doornkloof nature', DOOR), (r'oorlogskloof', OORL), (r'witsand (kalahari )?nature', WITS), (r'willem pretorius', WILP),
  (r'\b(pilanesberg|madikwe|borakalalo|kgaswane|vaalkop|molemane|botsalano|mafikeng|barberspan|bloemhof dam|s\.? ?a\.? lombard|boskop dam|marico bushveld)\b.*(park|reserve|sanctuary)', NWPB),
  (r"\b(blouberg|nylsvley|wolkberg|lekgalameetse|masebe|doorndraai|wonderkop|mokolo dam|letaba ranch|hans merensky|d.?nyala|langjan|schuinsdraai|rust de winter|makuya|nwanedi|happy rest|percy fyfe|potlake|bewaarkloof|musina|atherstone|moletzie|brackenridgea)\b.*(reserve|park|wilderness)", LWR)],
 'na': [(r'national park|nature reserve|game (reserve|park)|recreation (area|resort)|namibia wildlife resorts', NWR)],
 'bw': [(r'national park|game reserve|transfrontier', DWM)],
 'sz': [(r'mlilwane|hlane|mkhaya', BGP), (r'malolotja', MALO), (r'mlawula', MAGA)],
 'nz': [(r'national park|conservation (park|area)|forest park|scenic reserve|wilderness area|department of conservation|^doc$|ecological area|wildlife (management )?reserve', DOC)]}
AREA = {'LWR': (-25.4, -22.1, 26.4, 31.6), 'NWPB': (-28.1, -24.6, 22.6, 28.3), 'EZEM': (-31.2, -26.8, 28.7, 33), 'MTPA': (-27.6, -24, 28.2, 32.1), 'CAPE': (-35, -30.9, 17.8, 24.3), 'ECPT': (-34.3, -30, 22.7, 30.3)}; BOX = {id(globals()[k]): v for k, v in AREA.items()}
def inbox(b, o): q = BOX.get(id(b)); return not q or q[0] <= o['lat'] <= q[1] and q[2] <= o['lon'] <= q[3]
SRC = {'SP': SANP, 'CN': CAPE}
NOTREAL = re.compile(r'biosphere|mountain catchment|protected environment|world heritage|cape floral|cultural and botanical|environs|natural environment', re.I)
DROP = re.compile(r"unik construction|r davies|peregrine wines|taoana square|lloyd elsmore|kato recreation|otago boat harbour|keirunga|^the redwoods", re.I)
OLD = {'wanakavc@doc.govt.nz': 'mtaspiringvc@doc.govt.nz', 'northtaranakivc@doc.govt.nz': 'egmontvc@doc.govt.nz', 'coetzeeangelique9@gmail.com': '', 'gwatiringai@ezc.adventist.org': '', 'fliddall@xtra.co.nz': ''}
ROLE = re.compile(r'info|book|reserv|office|admin|recep|enquir|inquir|contact|nature|park|touris|camp|visit|lodge|sales|hello|mail|stay|farm', re.I)
OFFICE = re.compile(r'touris|toursim|visitor|i-?site|information|bureau|inligting', re.I); SHOP = re.compile(r'adventure|safari|botanic|gift shop|sanctuary mountain|distill|escape|charter|hire|wine route|museum|shuttle|bus\b|police|rail', re.I)
def phone(s, cc):
    for x in re.split(r'[;,/]| or ', s or ''):
        x = re.sub(r'\(0\)', '', x); d = re.sub(r'[^\d+]', '', x)
        if d.startswith('00'): d = '+' + d[2:]
        if re.match(r'0[58]00', d) and cc == 'nz' or re.match(r'\+640[58]00|\+64[58]00', d):
            d = re.sub(r'^\+640?', '', d); d = '0' + d.lstrip('0'); return re.sub(r'(\d{4})(\d{3})(\d+)', r'\1 \2 \3', d) if len(d) >= 9 else ''
        if not d.startswith('+'):
            if d.startswith('0') and cc not in ('bw', 'ls', 'sz', 'mz'): d = '+' + CC[cc] + d[1:]
            elif d.startswith(CC[cc]) and len(d) >= len(CC[cc]) + 8: d = '+' + d
            elif cc in ('bw', 'ls', 'sz', 'mz') and len(d) in (7, 8, 9): d = '+' + CC[cc] + d
            else: continue
        d = re.sub(r'^\+(27|264|263|64)0', r'+\1', d)
        c = next((c for c in CC.values() if d[1:].startswith(c) and len(c) == 3), None) or next((c for c in CC.values() if d[1:].startswith(c)), None)
        n = d[1 + len(c):] if c else d[1:]
        if not (9 <= len(n) <= 9 if c == '27' else 7 <= len(n) <= 10 if c else 8 <= len(n) <= 13): continue
        if c == '64': return '+64 ' + (re.sub(r'(2\d)(\d{3})(\d+)$', r'\1 \2 \3', n) if n[0] == '2' and len(n) >= 8 else re.sub(r'(\d)(\d{3})(\d+)$', r'\1 \2 \3', n))
        if len(n) == 8 and c in ('266', '268'): return f'+{c} {n[:4]} {n[4:]}'
        return (f'+{c} ' + (re.sub(r'(\d\d)(\d{3})(\d{4})$', r'\1 \2 \3', n) if len(n) == 9 else re.sub(r'(\d+)(\d{3})(\d{3,4})$', r'\1 \2 \3', n) if len(n) > 7 else n[:3] + ' ' + n[3:])) if c else d
    return ''
def email(s):
    for x in re.split(r'[;, ]+', (s or '').replace('mailto:', '')):
        if re.fullmatch(r'[\w.+-]+@[\w-]+(\.[\w-]+)+', x) and not (re.fullmatch(r'[a-z]{2,}\.[a-z]{2,}', x.split('@')[0].lower()) and not ROLE.search(x.split('@')[0])) and not ('.gov.' in x and not ROLE.search(x.split('@')[0]) and not re.match('donkin', x)): return OLD.get(x.lower(), x)
    return ''
def web(s):
    s = (s or '').split(';')[0].strip()
    return s if s.startswith('http') else 'https://' + s if re.match(r'www\.', s) else ''
skey = lambda s: 's%.5f,%.5f%s' % (s['lat'], s['lon'], s['k'])
LINKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'links.json')))
BADT = re.compile(r'casino|slot|\bbet\b|parked|for sale|site not found|future website|situs|tubidy|sign in|suspend|travelstart|cheap flights', re.I); hostof = lambda u: re.sub(r'^https?://(www\.)?([^/:]+).*', r'\2', u.lower())
_h = {}
for _u, _v in LINKS.items(): _h.setdefault(hostof(_u), []).append(_v[0] == 404)
GONE = {h for h, a in _h.items() if len(a) > 4 and sum(a) > len(a) / 2}; CUT = {}
BWOP = [(r'khutse', BIGF), (r'third bridge|gcodikwe|xobega|^baines|south camp', XOMA), (r'xakanaxa|south gate|maqwee|ihaha', KWAL), (r'north gate|savut[ei]|linyanti campsite|^khumaga', SKLC), (r'^(molose|mareswe|moreswe|khankhwe|mahurushele|maharushele|kh(khu|mos|mor|mah)|piper|letiahau|lekhubu|kukama|sunday pan|passarge|motopi|ck ?(pas|mot|sun|wil|pip))', BIGF)]
def live(u):
    if not u or '@' in u: return ''
    v = LINKS.get(u); h = hostof(u)
    if h == 'teararoa.org.nz' and h in GONE: return 'https://www.teararoa.org.nz/'
    if h in GONE or v and (v[0] in (404, 410, 'ConnectionError') or BADT.search(v[2]) or 'accounts.google' in v[1]): CUT[u] = 1; return ''
    if v and v[0] == 200 and hostof(v[1]) != h: return re.sub(r'\?utm_.*', '', v[1]).replace(':443/', '/')
    return u
def wikidata(cc):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', cc + '.wd.json'); W = {}
    if os.path.exists(f):
        for x in json.load(open(f)).values(): W.setdefault(re.sub(r'[^a-z0-9]', '', x['n'].lower()), []).append((x['lat'], x['lon'], x.get('P856', ''), x.get('P1329', ''), x.get('P968', '')))
    def find(n, la, lo, km):
        return None                                      # its links proved to be mostly out of date (December 2026)
        a = [(dist(la, lo, w[0], w[1]), w) for w in W.get(re.sub(r'[^a-z0-9]', '', (n or '').lower()), [])]; a = [x for x in a if x[0] < km]
        return min(a)[1] if a else None
    return find
def contacts(cc, src, R, trails, spots, field, out=None):
    """-> list of contacts, {key: index}. A contact is [kind, name, phone, email, page]; kinds: o own, r reserve, b office in charge, i closest tourist office"""
    f = f'{R}/{src}.ct.json'; d = json.load(open(f)) if os.path.exists(f) else {'own': {}, 'res': {}, 'info': []}; out = [] if out is None else out; ix = {json.dumps(c): i for i, c in enumerate(out)}; m = {}; n = {'own': 0, 'reserve': 0, 'office': 0, 'tourist': 0, 'page only': 0, 'none': 0}
    wd = wikidata(cc)
    info = [({'Tourist Centre': 'Visit Stellenbosch', 'i-SITE': 'Lake Wānaka i-SITE', 'i-Site Tauranga': 'Tauranga i-SITE', 'MOUNT MAUNGANUI I-SITE': 'Mount Maunganui i-SITE', "Gordon's Bay Toursim": "Gordon's Bay Tourism"}.get(x[0], x[0]), x[1], x[2], phone(x[3], cc), email(x[4]), web(x[5])) for x in d['info'] if OFFICE.search(x[0]) and not SHOP.search(x[0]) and not re.fullmatch(r'(visitor|tourist|information|tourist information) (centre|center)( .)?|i-?site', x[0].strip(), re.I) or x[0] == 'Tourist Centre' or x[0] == 'i-SITE' and 'wanaka' in (x[4] or '')]; info = [x for x in info if x[3] or x[4]]
    def add(c):
        k = json.dumps(c)
        if k not in ix: ix[k] = len(out); out.append(c)
        return ix[k]
    for o, key, tr in [(t, 't' + t['id'], 1) for t in trails] + [(s, skey(s), 0) for s in spots]:
        L = []; w = d['own'].get(key); w = None if w and DROP.search(w[0]) else w; res = [r for r in d['res'].get(key, []) if not NOTREAL.search(r[0]) and not DROP.search(r[0])]
        ph, em, wb = phone(o.get('ph'), cc), email(o.get('em')), live(web(o.get('w')))
        if w: ph, em, wb = ph or phone(w[1], cc), em or email(w[2]), wb or live(web(w[3]))
        q = wd(o['n'], o['lat'], o['lon'], 6 if (o.get('k') or 'h') in 'cpg' else 25) if len(o.get('n') or '') > 4 else None
        if q: wb = wb or live(web(q[2])); ph = ph or phone(q[3].replace('tel:', ''), cc); em = em or email(q[4])
        if not wb and o.get('s') in ('SP', 'SP2', 'CN', 'CT', 'SF', 'PR', 'WW', 'DOC') and tr: wb = live(o.get('u') or '')
        if wb: o['w'] = wb
        else: o.pop('w', None)
        if ph or em: L.append(['o', (w and w[0] if w and not o.get('ph') else '') or o['n'] or 'This place', ph, em, wb])
        r = next(([r[0], phone(r[1], cc), email(r[2]), live(web(r[3]))] for r in res if phone(r[1], cc) or email(r[2])), None)
        if r and not (L and r[1] == L[0][2]) and not L: L.append(['r', *r])
        names = ([o['n']] if cc == 'bw' and o.get('k') == 'c' and o.get('n') else []) + [x for r in res for x in (r[0], r[4]) if x] + [x for x in (o.get('area'), o.get('pl')) if x] + ([o['n']] if o.get('k', 'h') in 'gcf' and not (o.get('top') == 2 or 'farm' in (o.get('ty') or '')) else [])
        b = next((B for rx, B in BODY.get(cc, []) if inbox(B, o) and any(re.search(rx, x, re.I) for x in names)), None) or (SRC.get(o.get('s')) if cc == 'za' else None) or (DOC if cc == 'nz' and o.get('s') == 'DOC' else None)
        if cc == 'bw' and o.get('k') == 'c' and re.search('Moremi|Chobe National|Central Kalahari|Khutse|Makgadikgadi Pans National|Nxai Pan National', o.get('pl') or ''): b = next((B for rx, B in BWOP if re.search(rx, o.get('n') or '', re.I)), b)
        if b is DWM and (o['lon'] > 25.6 or o['lat'] < -22): b = DWG
        if b is SANP or b is KRUG or b is MAPU:
            pg = next((u for rx, u in SPP if any(re.search(rx, x, re.I) for x in names)), 'kruger' if b is KRUG else None)
            if pg: b = b[:3] + [SP_ + pg]
        if b is DOC:
            v = min(VC, key=lambda v: dist(o['lat'], o['lon'], v[1], v[2])); b = [f'{DOC[0]}' + (f' (email goes to {v[0]})' if dist(o['lat'], o['lon'], v[1], v[2]) < 60 else ''), DOC[1], v[3] + '@doc.govt.nz' if dist(o['lat'], o['lon'], v[1], v[2]) < 60 else '', DOC[3]]
        if b and len(L) < 2 and not (L and (L[0][2] == b[1] or b[0].startswith('Department of Cons') and L[0][3].endswith('doc.govt.nz'))): L.append(['b', *b])
        if not L and o.get('k') != 'g' and info:
            v = min(info, key=lambda v: dist(o['lat'], o['lon'], v[1], v[2])); km = dist(o['lat'], o['lon'], v[1], v[2])
            if km < 40: L.append(['i', v[0], v[3], v[4], v[5]])
        n[{'o': 'own', 'r': 'reserve', 'b': 'office', 'i': 'tourist'}[L[0][0]] if L else 'page only' if wb or any(live(web(r[3])) for r in res) else 'none'] += 1
        if not any(c[4] and c[0] in 'orb' for c in L):        # the page of the reserve or park around it
            for r in res:
                u = live(web(r[3])); q = None if u else wd(r[0], o['lat'], o['lon'], 60); u = u or (live(web(q[2])) if q else '')
                if u and u != o.get('w'): L.append(['w', r[0], '', '', u]); break
        if L:
            v = [add(c) for c in L]
            if field: o['ci'] = v
            else: m[key] = v
    return out, m, n
