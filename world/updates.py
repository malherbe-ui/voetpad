"""Corrections and current notices, checked 30 December 2026. Each one names its source."""
import re
CN = 'https://www.capenature.co.za/uploads/files/Cederberg_Post-Flood-Access-Updates_May-2026.pdf'
BAV = ['care', 'The R332 through the reserve reopened on 23 October 2026 for 4x4 vehicles only. Drive with at least one other 4x4 and stay on the main road. The concrete river crossings are still damaged, and the road can close at short notice after rain.', '26 October 2026', 'Tourism Update', 'https://www.tourismupdate.com/article/baviaanskloof-reopens-to-4x4-vehicles']
CED = 'CapeNature closed parts of the wilderness area to day and overnight hikers until December 2026, after a fire and floods. We found no notice yet that they are open again. The Algeria campsite is closed and Uitkyk Pass was closed after a road collapse. Phone CapeNature before you go.'
TRAILS = {
 'cederberg-wilderness-trails': {'x': CED},
 'waterfall-walk-cederberg-conservation-area': {'x': 'The Algeria campsite is closed, and parts of the Cederberg were closed to hikers until December 2026. Phone CapeNature before you go.'},
 'maltese-cross': {'x': 'CapeNature closed this route after the 2026 floods and planned to reopen it on 1 July. Confirm that it is open. Day hikes only, starting from Sanddrif.'},
 'wolfberg-arch-and-cracks': {'x': 'CapeNature closed the Arch after the 2026 floods and planned to reopen it on 1 July. Confirm that it is open. Day hikes only, starting from Sanddrif.'},
 'stadsaal-caves': {'x': 'Closed after the 2026 floods, with a planned reopening on 1 July. Confirm with CapeNature that it is open.'},
 'sani-pass-hike': {'chk': ['care', 'High on the Drakensberg escarpment snow can close roads within a day. On 12 August 2026 five people at Sentinel Peak had to be fetched by rescue teams. Check the mountain forecast, take warm clothes and tell someone your route.', 'August 2026', 'Joburg ETC', 'https://www.joburgetc.com/news/sentinel-peak-hikers-rescued-snowstorm/']},
}
KNP = ['care', 'Before you go', 'Day visitors must book their gate entry and time slot before they arrive, and the park asks them to fill in the indemnity form online first. Some gravel roads are still closed after the floods of January 2026. This is a malaria area. Leave your vehicle only where signs allow it.', 'December 2026', 'SANParks', 'https://www.sanparks.org/parks/kruger']
MOR = ['care', 'Book before you drive', 'You need a confirmed campsite booking to get in at the gate to stay. Private companies run the public campsites here, so the parks office cannot book them for you. Camps have no fences.', 'September 2026', 'Moremi camping guide', 'https://moremipark.com/camping/']
CHO = ['care', 'Book before you drive', 'Three private companies run the public campsites in Chobe. The parks department takes no campsite bookings. Camps have no fences.', '2026', 'Chobe camping guide', 'https://visitchobepark.com/camping/']
BWA = ['care', 'Book before you drive', 'Camping is allowed only at marked campsites, and you pay the park entry separately. Take all your water and fuel with you.', 'November 2026', 'Botswana camping guide', 'https://loratocamping.com/botswana-camping-guide/']
ALG = ['warn', 'Reported closed', 'CapeNature closed the Algeria campsite after the 2026 fire and floods, with no opening date. Travel guides still listed it as closed in November 2026.', '27 May 2026', 'CapeNature', CN]
KLI = ['ok', 'Open again', 'CapeNature reopened the Kliphuis campsite and cottages on 25 May 2026 after the floods.', '27 May 2026', 'CapeNature', CN]
BAC = ['care', '4x4 only at the moment', BAV[1], *BAV[2:]]
def spot(s, cc, names):
    n = ' '.join([s.get('n') or '', s.get('pl') or '', *names]); la, lo = s['lat'], s['lon']
    if cc == 'za':
        if s.get('n') == 'Algeria Forest': return ALG
        if s.get('n') == 'Kliphuis' and la > -32.3: return KLI
        if s['k'] in 'cp' and (re.search('kruger national', n, re.I) or -25.53 < la < -22.33 and re.search('Kruger National Park office', n)): return KNP
        if s['k'] in 'cp' and (re.search('baviaanskloof nature reserve', n, re.I) or -33.8 < la < -33.55 and 24.33 < lo < 24.75): return BAC
    if cc == 'bw' and s['k'] == 'c':
        if 'Moremi' in n: return MOR
        if 'Chobe National' in n: return CHO
        if re.search('Central Kalahari|Khutse|Makgadikgadi Pans|Nxai|Kgalagadi', n): return BWA
DROP = re.compile(r'^(R Davies & Co\.|Unik Construction.*)$')
