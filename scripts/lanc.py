# -*- coding: utf-8 -*-
"""A HETEK lanc ujrageneralasa a valodi naptarbol (zart/naptar.json).
Futtatas: python3 -I scripts/lanc.py    -> kiirja a lancot a kepernyore."""
import json, io, re, datetime, sys

A = json.load(io.open("zart/naptar.json", encoding="utf-8"))
HO = ["január","február","március","április","május","június",
      "július","augusztus","szeptember","október","november","december"]
NAPRAG = {0:"hétfőn",1:"kedden",2:"szerdán",3:"csütörtökön",4:"pénteken",5:"szombaton",6:"vasárnap"}

# fazis -> ige, ero  (a Noi Tanitas kiosztasaval egyezoen)
F = {
  u"újhold":     (u"kimondod",    u"Levegő"),
  u"növő":       (u"hozzáadsz",   u"Föld"),
  u"telihold":   (u"rálátsz",     u"Közép"),
  u"fogyó":      (u"elengedsz",   u"Tűz"),
  u"holdsötét":  (u"elhallgatsz", u"Víz"),
}
ESEMENY = {u"újhold": u"újhold", u"növő hold": u"növő",
           u"telihold": u"telihold", u"fogyó hold": u"fogyó"}
FORDUL = {u"újhold": u"újholdra", u"növő": u"növőre",
          u"telihold": u"teliholdra", u"fogyó": u"fogyóra"}

# a nyolc unnep leckefajljai es igei (a meglevo lancbol)
UNNEP = {}
src = io.open("zart/index.html", encoding="utf-8").read()
for m in re.finditer(r'\{ szam: (\d+),[^}]*unnep: "([^"]*)", unnepige: "([^"]*)", unnepfajl: "([^"]*)"', src):
    UNNEP[m.group(2)] = (m.group(3), m.group(4))

def datum(a, b):
    if a.year != b.year:
        return u"%d. %s %d. – %d. %s %d." % (a.year, HO[a.month-1], a.day,
                                              b.year, HO[b.month-1], b.day)
    if a.month == b.month:
        return u"%d. %s %d–%d." % (a.year, HO[a.month-1], a.day, b.day)
    return u"%d. %s %d – %s %d." % (a.year, HO[a.month-1], a.day, HO[b.month-1], b.day)

sorok = []
elozo = None          # az utolso esemeny fazisa
for h in A["hetek"]:
    n   = h["het"]
    k   = datetime.date.fromisoformat(h["kezd"])
    v   = datetime.date.fromisoformat(h["veg"])
    szin = h["szin"]
    hold = h["hold"]

    if hold:
        e = hold[0]
        faz = ESEMENY[e["allas"]]
        d   = datetime.date.fromisoformat(e["nap"])
        ford = u"%s fordul %s" % (NAPRAG[d.weekday()], FORDUL[faz])
        if faz == u"újhold":
            ford += u" — addig holdsötét"
        elozo = faz
    else:
        # nincs fordulas: a hold az elozo esemeny utani szakaszban jar
        KOVETKEZO = {u"telihold": u"fogyó", u"fogyó": u"holdsötét",
                     u"újhold": u"növő", u"növő": u"telihold"}
        faz  = KOVETKEZO.get(elozo, u"növő")
        ford = u"ezen a héten nem fordul — végig %s" % faz

    ige, ero = F[faz]
    t = u'  { szam: %d, datum: "%s", szin: "%s", fazis: "%s", ige: "%s", ero: "%s"' % (
        n, datum(k, v), szin, faz, ige, ero)
    if h["unnep"]:
        nev = h["unnep"][0]["nev"]
        if nev in UNNEP:
            t += u', unnep: "%s", unnepige: "%s", unnepfajl: "%s"' % (nev, UNNEP[nev][0], UNNEP[nev][1])
        else:
            t += u', unnep: "%s"' % nev
    t += u', fajl: "w%02d.json", fordul: "%s" }' % (n, ford)
    sorok.append(t)

print(u"var HETEK = [")
print(u",\n".join(sorok))
print(u"];")
