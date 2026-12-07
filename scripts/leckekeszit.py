# -*- coding: utf-8 -*-
"""Egy doksi HTML-exportjabol leckefajlt csinal: kiszedi a fejlecet es a belso jegyzeteket."""
import io, re, sys

def tisztit(s):
    # a doksi cime es az ige-sor: a lecke oldala adja
    s = re.sub(r'<h1[^>]*>.*?</h1>\s*', '', s, flags=re.S)
    s = re.sub(r'\A\s*<p><strong>[^<]{1,30}</strong></p>\s*', '', s)
    s = re.sub(r'<p><time[^>]*>.*?</time></p>\s*', '', s, flags=re.S)
    # belso jegyzetek: a Megjegyzesek h2-tol a vegeig (vagy a kovetkezo h2-ig)
    s = re.sub(r'<h2[^>]*>\s*Megjegyz\w*\s*</h2>.*?(?=<h2|\Z)', '', s, flags=re.S)
    s = s.replace('&quot;', '”')
    s = s.strip()
    while s.startswith('<hr>'):
        s = s[4:].lstrip()
    while s.endswith('<hr>'):
        s = s[:-4].rstrip()
    return s

if __name__ == '__main__':
    be = io.open(sys.argv[1], encoding='utf-8').read()
    ki = tisztit(be)
    io.open(sys.argv[2], 'w', encoding='utf-8').write(ki)
    szakaszok = re.findall(r'<h2[^>]*>(.*?)</h2>', ki)
    nyit, zar = ki.count('<p>'), ki.count('</p>')
    sys.stderr.write('%s -> %d bajt | szakaszok: %s | <p> %d/%d %s | Megjegyzes: %s\n' % (
        sys.argv[2], len(ki.encode('utf-8')), ', '.join(szakaszok), nyit, zar,
        'OK' if nyit == zar else 'ELTER!', 'BENT VAN!' if 'Megjegyz' in ki else 'nincs'))
