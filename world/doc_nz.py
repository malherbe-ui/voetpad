#!/usr/bin/env python3
"""Download New Zealand's official walks, bike tracks, campsites, 4WD roads, hunting areas and Taupo fishery.
Source: Department of Conservation Te Papa Atawhai open data, CC BY 4.0 / 3.0 NZ. usage: doc_nz.py outdir"""
import sys, json, os, urllib.request, urllib.parse, time
B = 'https://services1.arcgis.com/3JjYDyG3oajxU6HO/ArcGIS/rest/services/%s/FeatureServer/0'
L = {'walks': 'DOC_Walking_Experiences', 'walk_lines': 'DOC_WebsiteWalkingandTrampingLns_DTO', 'bike': 'DOC_Mountain_Bike_Tracks', 'bike_lines': 'DOC_WebsiteMountainBikingLns_DTO', 'camps': 'DOC_Campsites', 'roads': 'DOC_Roads_Open_Data', 'hunt': 'DOC_Recreational_Hunting_Areas', 'taupo': 'DOC_TaupoFishery_DTO'}
UA = {'User-Agent': 'Voetpad trail map builder (github.com/malherbe-ui/voetpad)'}
def get(u, q):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u + '?' + urllib.parse.urlencode(q), headers=UA), timeout=120))
        except Exception as e: print('retry', e, flush=True); time.sleep(5 * (k + 1))
    raise SystemExit('no answer from ' + u)
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = {}
for k, name in L.items():
    m = get(B % name, {'f': 'json'}); step = min(m.get('maxRecordCount', 1000), 1000); f = []; off = 0
    lic = m.get('copyrightText', '')
    while True:
        q = {'where': {'roads': "SubObjectType LIKE '4WD%'", 'hunt': "HuntStatus<>'Prohibited'", 'taupo': 'INITIATIVE=2'}.get(k, '1=1'), 'outFields': '*', 'outSR': 4326, 'f': 'json', 'geometryPrecision': 5, 'resultOffset': off, 'resultRecordCount': step}
        if 'line' in k or k == 'roads': q['maxAllowableOffset'] = .00008
        if k == 'hunt': q['maxAllowableOffset'] = .0006; q['geometryPrecision'] = 4; q['resultRecordCount'] = 400
        d = get(B % name + '/query', q)
        if 'error' in d: print(k, d['error'], flush=True); break
        f += d['features']; off += len(d['features'])
        if not d.get('exceededTransferLimit') or not d['features']: break
    print(k, len(f), list(f[0]['attributes'])[:30] if f else '', flush=True)
    R[k] = {'copyright': lic, 'features': [{**{a: b for a, b in x['attributes'].items() if b not in (None, '')}, '_g': x.get('geometry')} for x in f]}
json.dump(R, open(os.path.join(out, 'doc_nz.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
