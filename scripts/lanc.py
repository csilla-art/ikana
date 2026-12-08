# -*- coding: utf-8 -*-
"""A HETEK lanc ujrageneralasa a valodi naptarbol (zart/naptar.json).
Futtatas: python3 -I scripts/lanc.py > /tmp/ujlanc.txt
Minden evben ujra kell futtatni, az evkor.py utan."""
import json, io, re, datetime

A = json.load(io.open("zart/naptar.json", encoding="utf-8"))

HO      = ["január","február","március","április","május","június",
           "július","augusztus","szeptember","október","november","december"]
ROVIDHO = ["jan.","febr.","márc.","ápr.","máj.","jún.",
           "júl.","aug.","szept.","okt.","nov.","dec."]
NAPRAG  = ["hétfőn","kedden","szerdán","csütörtökön","pénteken","szombaton","vasárnap"]
NAPNEV  = ["hétfő","kedd","szerda","csütörtök","péntek","szombat","vasárnap"]

F = {"újhold":    ("kimondod",    "Levegő"),
     "növő":      ("hozzáadsz",   "Föld"),
     "telihold":  ("rálátsz",     "Közép"),
     "fogyó":     ("elengedsz",   "Tűz"),
     "holdsötét": ("elhallgatsz", "Víz")}
ESEMENY   = {"újhold":"újhold", "növő hold":"növő", "telihold":"telihold", "fogyó hold":"fogyó"}
FORDUL    = {"újhold":"újholdra", "növő":"növőre", "telihold":"teliholdra", "fogyó":"fogyóra"}
KOVETKEZO = {"telihold":"fogyó", "fogyó":"holdsötét", "újhold":"növő", "növő":"telihold"}

UNNEP = {}
src = io.open("zart/index.html", encoding="utf-8").read()
for m in re.finditer(r'unnep: "([^"]*)",(?: unnepnap: "[^"]*",)? unnepige: "([^"]*)", unnepfajl: "([^"]*)"', src):
    UNNEP[m.group(1)] = (m.group(2), m.group(3))

def datum(a, b):
    if a.year != b.year:
        return "%d. %s %d. – %d. %s %d." % (a.year, HO[a.month-1], a.day, b.year, HO[b.month-1], b.day)
    if a.month == b.month:
        return "%d. %s %d–%d." % (a.year, HO[a.month-1], a.day, b.day)
    return "%d. %s %d – %s %d." % (a.year, HO[a.month-1], a.day, HO[b.month-1], b.day)

sorok, elozo = [], None
for h in A["hetek"]:
    n = h["het"]
    k = datetime.date.fromisoformat(h["kezd"])
    v = datetime.date.fromisoformat(h["veg"])
    if h["hold"]:
        e   = h["hold"][0]
        faz = ESEMENY[e["allas"]]
        d   = datetime.date.fromisoformat(e["nap"])
        ford = "%s fordul %s — %s %d., %s" % (NAPRAG[d.weekday()], FORDUL[faz],
                                              ROVIDHO[d.month-1], d.day, e["ora"])
        if faz == "újhold":
            ford += ", addig holdsötét"
        elozo = faz
    else:
        faz  = KOVETKEZO.get(elozo, "növő")
        ford = "ezen a héten nem fordul — végig %s" % faz
    ige, ero = F[faz]
    t = '  { szam: %d, datum: "%s", szin: "%s", fazis: "%s", ige: "%s", ero: "%s"' % (
        n, datum(k, v), h["szin"], faz, ige, ero)
    if h["unnep"]:
        u   = h["unnep"][0]
        ud  = datetime.date.fromisoformat(u["nap"])
        nap = "%s %d., %s" % (ROVIDHO[ud.month-1], ud.day, NAPNEV[ud.weekday()])
        if u.get("ora"): nap += ", " + u["ora"]
        t += ', unnep: "%s", unnepnap: "%s", unnepiso: "%s", unnepnyit: "%s"' % (
             u["nev"], nap, u["nap"], u["kuldes"])
        if u["nev"] in UNNEP:
            t += ', unnepige: "%s", unnepfajl: "%s"' % UNNEP[u["nev"]]
    t += ', fajl: "w%02d.json", fordul: "%s" }' % (n, ford)
    sorok.append(t)

print("var HETEK = [")
print(",\n".join(sorok))
print("];")
