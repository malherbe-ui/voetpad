"""Official websites, phones and emails that Wikidata (CC0) has for places with a position."""
import json, time, requests, os
Q = {'za': 'Q258', 'na': 'Q1030', 'bw': 'Q963', 'ls': 'Q1013', 'sz': 'Q1050', 'mz': 'Q1029', 'zw': 'Q954', 'nz': 'Q664'}
T = ' '.join('wd:Q' + x for x in '473972 46169 179049 22698 832778 2143825 12323 131681 8502 4421 23397 34763 40080 15324 34038 194195 1377575 860861 35509 167346 570116 3947 1497364 33506 10480682 158454 1067164 22746 9259 5084 15243209 46831 54050 39816 185113 57821 16970 44782 2319498 1107656 43501 811979 1200957'.split())
os.makedirs('world/raw', exist_ok=True)
for cc, q in Q.items():
    out = {}
    for p in ('P856', 'P1329', 'P968'):
        s = f'SELECT ?i ?iLabel ?c ?v WHERE {{ ?i wdt:P17 wd:{q}; wdt:{p} ?v; wdt:P625 ?c; wdt:P31 ?t. VALUES ?t {{ {T} }} ?i rdfs:label ?iLabel. FILTER(lang(?iLabel)="en") }}'
        for k in range(4):
            r = None
            try: r = requests.get('https://query.wikidata.org/sparql', params={'query': s, 'format': 'json'}, headers={'User-Agent': 'Voetpad trail app data builder (github.com/malherbe-ui/voetpad)'}, timeout=90)
            except Exception as e: print(cc, p, type(e).__name__, flush=True)
            if r is not None and r.ok: break
            print(cc, p, r is not None and r.status_code, flush=True); time.sleep(20 * (k + 1))
        if r is None or not r.ok: continue
        for b in r.json()['results']['bindings']:
            i = b['i']['value'].split('/')[-1]; lo, la = map(float, b['c']['value'][6:-1].split()); out.setdefault(i, {'n': b['iLabel']['value'], 'lat': la, 'lon': lo})[p] = b['v']['value']
        time.sleep(3)
    json.dump(out, open(f'world/raw/{cc}.wd.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(cc, len(out), flush=True)
