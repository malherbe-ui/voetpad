"""Official websites, phones and emails that Wikidata (CC0) has for places with a position."""
import json, time, requests, os
Q = {'za': 'Q258', 'na': 'Q1030', 'bw': 'Q963', 'ls': 'Q1013', 'sz': 'Q1050', 'mz': 'Q1029', 'zw': 'Q954', 'nz': 'Q664'}
os.makedirs('world/raw', exist_ok=True)
for cc, q in Q.items():
    out = {}
    for p in ('P856', 'P1329', 'P968'):
        s = f'SELECT ?i ?iLabel ?c ?v WHERE {{ ?i wdt:P17 wd:{q}; wdt:P625 ?c; wdt:{p} ?v. SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,af,pt,mi". }} }}'
        for k in range(4):
            r = requests.get('https://query.wikidata.org/sparql', params={'query': s, 'format': 'json'}, headers={'User-Agent': 'Voetpad trail app data builder (github.com/malherbe-ui/voetpad)'}, timeout=90)
            if r.ok: break
            print(cc, p, r.status_code, flush=True); time.sleep(20 * (k + 1))
        if not r.ok: continue
        for b in r.json()['results']['bindings']:
            i = b['i']['value'].split('/')[-1]; lo, la = map(float, b['c']['value'][6:-1].split()); out.setdefault(i, {'n': b['iLabel']['value'], 'lat': la, 'lon': lo})[p] = b['v']['value']
        time.sleep(3)
    json.dump(out, open(f'world/raw/{cc}.wd.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(cc, len(out), flush=True)
