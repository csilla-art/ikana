#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Minden Ikana-irasnak sajat statikus lapot general: irasok/<id>/index.html

Miert kell: a Facebook es a Google nem futtat JavaScriptet, ezert a megosztott
link eddig mindig a fooldal cimet, szoveget es kepet mutatta. Ez a szkript
ugyanazt a lapot irja ki, csak a fejlec megosztasi cimkeit cseréli ki az
adott irasra.

Hasznalat:
    node scripts/irasok-kigyujt.js     # /tmp/articles.json
    python3 scripts/irasok.py
"""
import html
import io
import json
import os
import re
import sys

GYOKER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADAT = "/tmp/articles.json"


def tiszta(x):
    """HTML-cimkek nelkuli, egysoros szoveg."""
    x = re.sub(r"<[^>]+>", " ", x or "")
    x = html.unescape(x)
    x = x.replace(" ", " ")
    return re.sub(r"\s+", " ", x).strip()


def alap_url(index):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', index)
    if not m:
        sys.exit("Nincs canonical a fooldalon.")
    return m.group(1).rstrip("/")


def csere(fej, minta, uj):
    """Egyetlen fejlec-cimkét cserel. Ha nincs talalat, hibat dob."""
    uj_fej, db = re.subn(minta, lambda m: uj, fej, count=1)
    if db != 1:
        sys.exit("Nem talaltam a fejlecben: %s" % minta)
    return uj_fej


# Keresoben megjeleno cim. Az oldalon latszo cim NEM valtozik.
# Csak azoknal van bejegyzes, ahol valodi keresett kifejezes van.
SEO_CIM = {
 "januar":              "Téli napforduló 2026: mikor van, és miért nem január",
 "varazslas-szavai":   "Bűbáj jelentése és a varázslás magyar szavai",
 "buun":                "Büün: a bűn szó, amit a szótár nem tud megfejteni",
 "ukapa-full":          "Ükapa jelentése, és mi jön a dédapa után",
 "boldog":              "Boldog szó jelentése és eredete",
 "kikelet":             "Kikelet jelentése — honnan jön a szó",
 "jobb-anya":           "A boszorkány szó eredete: a jobb anyából lett",
 "ket-szo":             "Asszony, szépasszony, boszorkány — a szavak eredete",
 "raolvasas-nyelvtana": "Ráolvasás: jelentése, nyelvtana, magyar szövegek",
 "perekben-no":         "Táltos nők: a perekben nő, a mondákban férfi",
 "najduk":              "Táltos nő, aki dobolt — egy 1900-as feljegyzés",
 "soos-peter":          "Magyar táltosok neve — és a névtelen boszorkányok",
 "negy-falu":           "Magyar táltosok és tudók a Rábaközben",
 "kerdes-1885":         "Ki a Nagyboldogasszony? Egy 1885-ös kérdés",
 "nem-betegseg":        "Népi gyógyítás a Rábaközben — nem a betegséget nézték",
 "haromszor":           "Miért háromszor? Egy rábaközi gyógyító szabály",
 "a-szabaly":           "Rontás és szerelmi mágia — a szabály, ami tiltja",
 "tunet-valodi":        "Minden lelet negatív, mégis fáj — a tünet valódi",
 "ikerorveny":          "Kármán-örvénysor — az örvény, ami egyenlet",
 "magam":               "Magam, mag, test — egy szó eredete",
}

def lap(index, a, alap):
    cim = tiszta(a["title"])
    leir = tiszta(a.get("teaser") or a.get("sub") or "")
    url = "%s/irasok/%s/" % (alap, a["id"])
    kep = "%s/img/og/%s.jpg" % (alap, a["id"])

    # kepalairas a borito alt-jebol, hogy a megosztasnak is legyen leirasa
    m = re.search(r'<img[^>]+alt="([^"]*)"', a.get("body") or "")
    kep_alt = tiszta(m.group(1)) if m else cim

    e = html.escape
    vag = index.find("</head>")
    fej, torzs = index[:vag], index[vag:]

    keresocim = SEO_CIM.get(a["id"], cim)
    fej = csere(fej, r"<title>.*?</title>", "<title>%s — Ikana</title>" % e(keresocim))
    fej = csere(fej, r'<meta name="description" content="[^"]*">',
                '<meta name="description" content="%s">' % e(leir))
    fej = csere(fej, r'<link rel="canonical" href="[^"]*">',
                '<link rel="canonical" href="%s">' % e(url))
    fej = csere(fej, r'<meta property="og:type" content="[^"]*">',
                '<meta property="og:type" content="article">')
    fej = csere(fej, r'<meta property="og:url" content="[^"]*">',
                '<meta property="og:url" content="%s">' % e(url))
    fej = csere(fej, r'<meta property="og:title" content="[^"]*">',
                '<meta property="og:title" content="%s">' % e(cim))
    fej = csere(fej, r'<meta property="og:description" content="[^"]*">',
                '<meta property="og:description" content="%s">' % e(leir))
    fej = csere(fej, r'<meta property="og:image" content="[^"]*">',
                '<meta property="og:image" content="%s">' % e(kep))
    fej = csere(fej, r'<meta property="og:image:alt" content="[^"]*">',
                '<meta property="og:image:alt" content="%s">' % e(kep_alt))

    for nev, ertek in (("twitter:title", cim), ("twitter:description", leir),
                       ("twitter:image", kep)):
        minta = r'<meta name="%s" content="[^"]*">' % nev
        if re.search(minta, fej):
            fej = csere(fej, minta, '<meta name="%s" content="%s">' % (nev, e(ertek)))
        else:
            fej += '\n<meta name="%s" content="%s">' % (nev, e(ertek))

    return fej + torzs


def main():
    if not os.path.exists(ADAT):
        sys.exit("Eloszor: node scripts/irasok-kigyujt.js")
    cikkek = json.load(io.open(ADAT, encoding="utf-8"))
    index = io.open(os.path.join(GYOKER, "index.html"), encoding="utf-8").read()
    alap = alap_url(index)

    kesz = 0
    for a in cikkek:
        konyvtar = os.path.join(GYOKER, "irasok", a["id"])
        os.makedirs(konyvtar, exist_ok=True)
        io.open(os.path.join(konyvtar, "index.html"), "w", encoding="utf-8").write(
            lap(index, a, alap))
        kesz += 1

    print("%d iraslap kesz (%s)" % (kesz, alap))


if __name__ == "__main__":
    main()
