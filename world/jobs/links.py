"""Does each website still open? One polite request per address, one host at a time."""
import json, collections, random, requests, time, re
from concurrent.futures import ThreadPoolExecutor
random.seed(1); U = open('world/jobs/urls.txt').read().split('\n'); H = collections.defaultdict(list)
for u in U:
    if u: H[re.sub(r'^https?://(www\.)?([^/]+).*', r'\2', u)].append(u)
HD = {'User-Agent': 'Mozilla/5.0 (compatible; VoetpadLinkCheck/1.0; +https://github.com/malherbe-ui/voetpad)'}
def one(h):
    o = {}
    for u in random.sample(H[h], min(40, len(H[h]))):
        r = None
        for v in ([u, u.replace('http://', 'https://')] if u.startswith('http://') else [u]):
            for t in range(2):
                try:
                    with requests.get(v, headers=HD, timeout=25, stream=True) as x: body = next(x.iter_content(60000), b'').decode('utf8', 'ignore'); m = re.search(r'<title[^>]*>([^<]{0,90})', body, re.I); r = [x.status_code, x.url[:200], (m.group(1).strip() if m else '')]
                    break
                except requests.exceptions.SSLError: r = ['ssl', '', '']; break
                except Exception as e: r = [type(e).__name__, '', '']; time.sleep(3)
            if r[0] == 200: break
        o[u] = r; time.sleep(1.2)
    return o
R = {}
with ThreadPoolExecutor(24) as P:
    for o in P.map(one, H): R.update(o)
json.dump(R, open('world/raw/links.json', 'w'), ensure_ascii=False, indent=0); print(len(U), 'addresses,', len(R), 'checked', collections.Counter(str(v[0]) for v in R.values()))
