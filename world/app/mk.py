import re,os,shutil,json
R='/home/claude/';s=lambda f:open(R+'src/'+f).read()
js=s('app.js')
names=sorted(set(re.findall(r"ic\('([a-z0-9-]+)'",js+s('extra.js')+s('world.js')))|set(re.findall(r"'([a-z]+(?:-[a-z0-9]+)*)'",js))|{'adjustments-horizontal','minus','map-pin','calendar-off','deer','fish'})
d=R+'ic/package/icons/outline/';sy='';have=[]
for n in names:
    if not os.path.exists(d+n+'.svg'): continue
    if n not in ('x','plus','minus') and len(n)<3: continue
    t=open(d+n+'.svg').read();p=re.findall(r'<path d="[^>]*/>',t);sy+=f'<symbol id="i-{n}" viewBox="0 0 24 24">{"".join(p)}</symbol>';have.append(n)
print(len(have),have)
META='A topographic map of hiking, running and cycling trails across South Africa, with campsites and picnic areas on switchable layers. People open a trail to see its routes, height profile, safety notes, facilities, entry fee and nearby camping, start driving directions, and post reports with photos. Bottle-green and yellow over a light grey topographic map. Similar to AllTrails or Komoot.'
def page(app):
    W=app==2;up=''
    extra=s('extra.js')
    j=js.replace('/*BASEMAP*/',s('base.js')).replace('/*APPCODE*/',extra if app else 'const localDB=null,photoDB=null,tiles=()=>{},appStart=()=>{},extras=()=>{};')
    j=j.replace('/*WORLDCODE*/',s('world.js') if W else '')
    lf='https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min'
    if app: lf=up+'leaflet'
    fonts='' if app else '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600&display=swap">'
    if app: fonts=f'<link rel="stylesheet" href="{up}fonts.css"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="{up}icon-192.png"><link rel="icon" href="{up}icon-192.png"><meta name="theme-color" content="#0f4a38"><meta name="apple-mobile-web-app-title" content="Voetpad"><meta name="mobile-web-app-capable" content="yes"><meta name="robots" content="noindex"><script>window.VOETPAD_APP=1{";window.VOETPAD_WORLD=1" if W else ""}</script>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{'Voetpad: hiking, cycling and 4x4 trails' if W else 'Voetpad: South African trails'}</title>
<meta name="{'description' if app else 'claude:search'}" content="{META}">
<link rel="stylesheet" href="{lf}.css">
{fonts}
<style>
{s('style.css')}</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{sy}</svg>
{s('body.html')}<script src="{lf}.js"></script>
<script>
{j}</script>
</body>
</html>
'''
open(R+'site/index.html','w').write(page(0))
os.makedirs(R+'app',exist_ok=True);open(R+'app/index.html','w').write(page(1))

import sys
if 'world' in sys.argv:
    d=R+'wsite/';os.makedirs(d+'gl',exist_ok=True);os.makedirs(d+'data',exist_ok=True)
    h=page(2).replace('show all of South Africa','show Southern Africa').replace(META,'Topographic map of hiking and cycling trails, 4x4 tracks, campsites, picnic spots, fishing and hunting places in South Africa, its neighbours and New Zealand.')
    open(d+'index.html','w').write(h)
    g=R+'gl/'
    for a,b in [('x5/package/dist/maplibre-gl.js','maplibre-gl.js'),('x5/package/dist/maplibre-gl.css','maplibre-gl.css'),('x-maplibre-maplibre-gl-leaflet/package/leaflet-maplibre-gl.js','leaflet-maplibre-gl.js'),('x-maplibre-contour/package/dist/index.min.js','contour.js')]: shutil.copy(g+a,d+'gl/'+b)
    for f in os.listdir(R+'world/out'): shutil.copy(R+'world/out/'+f,d+'data/'+f)
    shutil.copy(R+'src/root-sw.js',d+'sw.js')
    json.dump({'name':'Voetpad: hiking, cycling and 4x4 trails','short_name':'Voetpad','start_url':'./','display':'standalone','background_color':'#0f4a38','theme_color':'#0f4a38','icons':[{'src':'icon-192.png','sizes':'192x192','type':'image/png','purpose':'any maskable'},{'src':'icon-512.png','sizes':'512x512','type':'image/png','purpose':'any maskable'}]},open(d+'manifest.webmanifest','w'))

    shutil.rmtree(d+'world',ignore_errors=True);os.makedirs(d+'world');shutil.copy(R+'src/moved.html',d+'world/index.html');shutil.copy(R+'src/moved-sw.js',d+'world/sw.js')
