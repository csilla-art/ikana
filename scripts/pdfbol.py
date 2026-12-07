# -*- coding: utf-8 -*-
"""pdftohtml -xml kimenetebol tiszta leckeszoveg HTML-ben.
A betumeret donti el a cimszintet, a sorok fuggoleges tavolsaga a bekezdeshatart."""
import io, re, sys, html as H
from collections import Counter

def atalakit(utvonal):
    s = io.open(utvonal, encoding="utf-8").read()
    meret = {int(i): int(m) for i, m in re.findall(r'<fontspec id="(\d+)" size="(\d+)"', s)}
    sorok = []
    for m in re.finditer(r'<text top="(-?\d+)" left="(-?\d+)" width="(\d+)" height="(\d+)" font="(\d+)">(.*?)</text>', s, re.S):
        f, t = int(m.group(5)), m.group(6)
        if meret.get(f, 0) < 12:            # oldalszam, lablec
            continue
        sorok.append({"top": int(m.group(1)), "bal": int(m.group(2)), "font": f, "sz": t})
    if not sorok:
        return ""
    torzs = Counter(meret[r["font"]] for r in sorok).most_common(1)[0][0]
    alapbal = Counter(r["bal"] for r in sorok).most_common(1)[0][0]

    # blokkokba: uj blokk, ha nagyobb a fuggoleges ugras, vagy valtozik a cimszint
    def szint(f):
        m = meret[f]
        if m >= torzs + 15: return 1
        if m >= torzs + 6:  return 2
        if m > torzs:       return 3
        return 0
    blokkok, akt = [], None
    for r in sorok:
        uj = False
        if akt is None:
            uj = True
        else:
            elozo = akt["sorok"][-1]
            kulonb = r["top"] - elozo["top"]
            if szint(r["font"]) != akt["szint"]:
                uj = True
            elif kulonb > 28:      # nagyobb ures sav = uj bekezdes
                uj = True
            elif kulonb < 0:                              # uj oldal teteje
                uj = True
        if uj:
            akt = {"szint": szint(r["font"]), "sorok": [r],
                   "pont": r["bal"] > alapbal + 8 and szint(r["font"]) == 0}
            blokkok.append(akt)
        else:
            akt["sorok"].append(r)

    ki, latott = [], set()
    for b in blokkok:
        reszek = []
        for i, r in enumerate(b["sorok"]):
            t = r["sz"]
            t = re.sub(r'<b>(.*?)</b>', r'<strong>\1</strong>', t, flags=re.S)
            t = re.sub(r'<i>(.*?)</i>', r'<em>\1</em>', t, flags=re.S)
            t = re.sub(r'<(?!/?(?:strong|em)\b)[^>]*>', '', t)
            if i and b["sorok"][i]["top"] == b["sorok"][i-1]["top"]:
                reszek.append(t)                 # ugyanazon a soron: kozvetlenul folytatodik
            else:
                reszek.append((" " if reszek else "") + t)
        t = "".join(reszek)
        t = re.sub(r'</strong>(\s*)<strong>', r'\1', t)
        t = re.sub(r'</em>(\s*)<em>', r'\1', t)
        t = t.replace('&#34;', '”').replace('&#39;', '’').replace('&#160;', ' ')
        t = re.sub(r'[ \t]+', ' ', t).strip()
        if not t:
            continue
        puszta = re.sub(r'<[^>]+>', '', t)
        if re.fullmatch(r'(Page \d+ of \d+|\d+)', puszta.strip()):
            continue
        if b.get("pont"):
            ki.append('<li><p>%s</p></li>' % t)
        else:
            cimke = {0: 'p', 1: 'h1', 2: 'h2', 3: 'h3'}[b["szint"]]
            ki.append('<%s>%s</%s>' % (cimke, t, cimke))
    # a szomszedos <li>-ket listaba zarjuk
    vegso, benne = [], False
    for sor in ki:
        pont = sor.startswith('<li>')
        if pont and not benne:
            vegso.append('<ul>'); benne = True
        elif not pont and benne:
            vegso.append('</ul>'); benne = False
        vegso.append(sor)
    if benne:
        vegso.append('</ul>')
    ki = vegso
    return "\n".join(ki)

if __name__ == '__main__':
    r = atalakit(sys.argv[1])
    io.open(sys.argv[2], 'w', encoding='utf-8').write(r)
    sys.stderr.write('%d bajt | h1:%d h2:%d h3:%d p:%d | strong:%d em:%d\n' % (
        len(r.encode()), r.count('<h1>'), r.count('<h2>'), r.count('<h3>'),
        r.count('<p>'), r.count('<strong>'), r.count('<em>')))
