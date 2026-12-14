#!/usr/bin/env python3
"""A sitemap.xml ujrageneralasa a honlap tartalmabol.
   Csak az indexelheto lapok kerulnek bele: a kezdolap, a 28 iras es a tabla.
   A noindex-es lapok (jog, unnep, unnepkor, rendszer, zart) kimaradnak.
   Hasznalat: python3 scripts/sitemap.py
"""
import io, re, os, datetime

CIM = 'https://ikana.hu/'
ma = datetime.date.today().isoformat()

s = io.open('index.html', encoding='utf-8').read()

def blokk(n):
    if n == 'kozep':
        a = s.index('const ARTICLES = ['); b = s.index('\n];', a)
    else:
        a = s.index('ARTICLES.%s(' % n); b = s.index('\n);', a)
    return s[a:b]

azonositok = []
for d in [blokk('unshift'), blokk('kozep'), blokk('push')]:
    for m in re.finditer(r'body:`', d):
        i = d[:m.start()].rfind('{id:"')
        azonositok.append(re.match(r'\{id:"([^"]+)"', d[i:]).group(1))

lapok = ['']                                   # kezdolap
lapok += ['irasok/%s/' % a for a in azonositok] # a cikkek
if os.path.exists('tanfolyam/index.html'):
    lapok.append('tanfolyam/')
if os.path.exists('tabla/index.html'):
    lapok.append('tabla/')

sorok = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for lap in lapok:
    sorok.append('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (CIM, lap, ma))
sorok.append('</urlset>')

io.open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(sorok) + '\n')
print('sitemap.xml: %d cim' % len(lapok))
