#!/usr/bin/env python3
"""A lap abszolut cimeinek atallitasa egy helyen.
   Hasznalat:  python3 scripts/domain.py github     (amig a DNS nem all at)
               python3 scripts/domain.py ikana      (ha ikana.hu mar a GitHubra mutat)
"""
import io,re,sys,glob,os
CIM={'github':'https://csilla-art.github.io/ikana/','ikana':'https://ikana.hu/'}
uj=CIM[sys.argv[1]]
regi=[v for k,v in CIM.items() if v!=uj]
db=0
for p in (glob.glob('*.html')+glob.glob('unnep/*.html')
          +glob.glob('irasok/*/index.html')+glob.glob('jog/*.html')
          +['sitemap.xml','robots.txt']):
    if not os.path.exists(p): continue
    s=io.open(p,encoding='utf-8').read(); o=s
    for r in regi: s=s.replace(r,uj)
    if s!=o:
        io.open(p,'w',encoding='utf-8').write(s); db+=1
print(f'{uj} -> {db} fajl')
