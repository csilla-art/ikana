#!/usr/bin/env python3
"""Gyors ellenorzes kikuldes elott:  python3 scripts/ellenoriz.py"""
import io,re,os,json,glob,subprocess,tempfile,sys
baj=[]
if io.open('index.html',encoding='utf-8').read()!=io.open('404.html',encoding='utf-8').read():
    baj.append('404.html nem egyezik az index.html-lel (a cikkoldalak ezen keresztul jonnek) — masold at')
# Az iraslapok az index.html masolatai, csak a fejlecuk mas. Ha az index.html
# valtozott, ujra kell generalni oket, kulonben a megosztott lapok elavulnak.
_torzs = io.open('index.html',encoding='utf-8').read().split('</head>',1)[-1]
_elavult = [p for p in sorted(glob.glob('irasok/*/index.html'))
            if io.open(p,encoding='utf-8').read().split('</head>',1)[-1] != _torzs]
if _elavult:
    baj.append('%d iraslap elavult az index.html-hez kepest — futtasd: '
               'node scripts/irasok-kigyujt.js && python3 scripts/irasok.py (%s…)'
               % (len(_elavult), _elavult[0]))
for p in ['index.html','404.html','rendszer/index.html','zart/index.html']+glob.glob('unnep/*.html'):
    if not os.path.exists(p): continue
    s=io.open(p,encoding='utf-8').read(); d=os.path.dirname(p)
    js=[m.group(1) for m in re.finditer(r'<script(?![^>]*(?:src=|ld\+json))[^>]*>(.*?)</script>',s,re.S)]
    if js:
        f=tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8')
        f.write('\n;\n'.join(js)); f.close()
        r=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
        if r.returncode: baj.append(f'{p}: JS hiba — {r.stderr.strip()[:200]}')
    for m in re.finditer(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',s,re.S):
        try: json.loads(m.group(1))
        except Exception as e: baj.append(f'{p}: rossz JSON-LD — {e}')
    for m in re.finditer(r'(?:src|srcset|href)="([^"]+)"',s):
        for part in m.group(1).split(','):
            u=part.strip().split(' ')[0]
            if not u or u.startswith(('http','mailto','tel','#','data:','//')): continue
            if not re.search(r'\.(png|jpe?g|webp|avif|svg|woff2?|mp3|m4a|ico)$',u,re.I): continue
            if not os.path.exists(os.path.normpath(os.path.join(d,u))): baj.append(f'{p}: hianyzo fajl — {u}')
    if 'ikana.hu' in s and 'content:"ikana.hu"' not in s:
        baj.append(f'{p}: ikana.hu-ra hivatkozik — fut-e mar ott a lap? (scripts/domain.py)')
print('\n'.join('✗ '+b for b in baj) if baj else '✓ minden rendben')
sys.exit(1 if baj else 0)
