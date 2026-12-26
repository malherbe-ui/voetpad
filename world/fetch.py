#!/usr/bin/env python3
"""Build Voetpad data for one or more countries. usage: fetch.py outdir id [id ...]   (ids as in the Geofabrik index)"""
import sys, json, urllib.request, subprocess, os, shutil
INDEX = 'https://download.geofabrik.de/index-v1-nogeom.json'
UA = {'User-Agent': 'Voetpad trail map builder (github.com/malherbe-ui/voetpad)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120)
def urls(index): return {f['properties']['id']: f['properties']['urls'].get('pbf') for f in index['features']}
def main(out, ids):
    U = urls(json.load(get(INDEX))); bad = [i for i in ids if not U.get(i)]
    if bad: sys.exit(f'not in the index: {bad}')
    fail = []
    for i in ids:
        f = f'/tmp/{i.replace("/", "_")}.osm.pbf'
        with get(U[i]) as r, open(f, 'wb') as o: shutil.copyfileobj(r, o, 1 << 20)
        print(i, os.path.getsize(f) // 10**6, 'MB', flush=True)
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build.py'), f, out, i.replace('/', '_')]).returncode
        if r: print('FAILED', i, r, flush=True); fail.append(i)
        if subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fishhunt.py'), f, out, i.replace('/', '_')]).returncode: print('FAILED fishing and hunting', i, flush=True); fail.append(i + ' fh')
        pts = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pts', i.replace('/', '_') + '.json')
        if os.path.exists(pts) and subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'contacts.py'), f, pts, os.path.join(out, i.replace('/', '_') + '.ct.json')]).returncode: print('FAILED contacts', i, flush=True); fail.append(i + ' ct')
        os.remove(f)
    if fail: sys.exit(f'failed: {fail}')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
