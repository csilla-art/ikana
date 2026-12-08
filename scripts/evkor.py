# -*- coding: utf-8 -*-
"""Az evkor naptara egy evre. Futtatas: python3 scripts/evkor.py 2026
A megadott ev teli napfordulojatol a kovetkezo teli napfordulojaig.
Minden evben ujra kell futtatni; a datumok evrol evre mozognak.
Kimenet: zart/naptar.json
"""
import sys, json, math, datetime as dt
import ephem
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Budapest")
NAP = [u"hétfő", u"kedd", u"szerda", u"csütörtök", u"péntek", u"szombat", u"vasárnap"]

def helyi(e):
    """ephem.Date (UTC) -> helyi datetime"""
    return ephem.Date(e).datetime().replace(tzinfo=dt.timezone.utc).astimezone(TZ)

def napfordulok(ev):
    """A teli napfordulo az ev decembereben, es a kovetkezo ev harom fordulopontja."""
    d = ephem.Date("%d/12/01" % ev)
    teli = helyi(ephem.next_solstice(d))
    tav  = helyi(ephem.next_equinox("%d/01/01" % (ev+1)))
    nyar = helyi(ephem.next_solstice("%d/04/01" % (ev+1)))
    osz  = helyi(ephem.next_equinox("%d/07/01" % (ev+1)))
    zaro = helyi(ephem.next_solstice("%d/11/01" % (ev+1)))
    return teli, tav, nyar, osz, zaro

def holdallasok(tol, ig):
    """Minden ujhold / novo / telihold / fogyo a ket datum kozott."""
    fv = [(u"újhold", ephem.next_new_moon), (u"növő hold", ephem.next_first_quarter_moon),
          (u"telihold", ephem.next_full_moon), (u"fogyó hold", ephem.next_last_quarter_moon)]
    ki = []
    for nev, f in fv:
        d = ephem.Date(tol - dt.timedelta(days=2))
        while True:
            t = helyi(f(d))
            if t.date() > ig: break
            if t.date() >= tol: ki.append((t, nev))
            d = ephem.Date(ephem.Date(t.astimezone(dt.timezone.utc)) + 1)
    ki.sort(key=lambda x: x[0])
    return ki

def fut(ev):
    teli, tav, nyar, osz, zaro = napfordulok(ev)
    kezd = teli.date()
    veg  = zaro.date()
    def het(d): return (d - kezd).days // 7 + 1

    hatar = {"zold": het(tav.date()), "piros": het(nyar.date()), "feher": het(osz.date())}
    def szin(h):
        if h < hatar["zold"]:  return "fekete"
        if h < hatar["piros"]: return u"zöld"
        if h < hatar["feher"]: return "piros"
        return u"fehér"

    unnepek = [
        (teli.date(),  u"Téli napforduló",            teli.strftime("%H:%M")),
        (dt.date(ev+1, 2, 2),  u"Február 2.",         None),
        (tav.date(),   u"Tavaszi napéjegyenlőség",    tav.strftime("%H:%M")),
        (dt.date(ev+1, 5, 1),  u"Május 1.",           None),
        (nyar.date(),  u"Nyári napforduló",           nyar.strftime("%H:%M")),
        (dt.date(ev+1, 8, 15), u"Augusztus 15.",      None),
        (osz.date(),   u"Őszi napéjegyenlőség",       osz.strftime("%H:%M")),
        (dt.date(ev+1,11, 1),  u"November 1.",        None),
    ]

    hold = holdallasok(kezd, veg)

    hetek = []
    for h in range(1, 53):
        h0 = kezd + dt.timedelta(days=7*(h-1))
        h1 = h0 + dt.timedelta(days=6)
        hetek.append({
            "het": h, "szin": szin(h),
            "kezd": h0.isoformat(), "veg": h1.isoformat(),
            "unnep": [{"nev": n, "nap": d.isoformat(), "ora": o,
                       "kuldes": (d - dt.timedelta(days=1)).isoformat()}
                      for d, n, o in unnepek if h0 <= d <= h1],
            "hold":  [{"allas": n, "nap": t.date().isoformat(), "ora": t.strftime("%H:%M"),
                       "kuldes": (t.date() - dt.timedelta(days=1)).isoformat()}
                      for t, n in hold if h0 <= t.date() <= h1],
        })

    return {
        "ev": "%d–%d" % (ev, ev+1),
        "nyitas": kezd.isoformat(), "zaras": veg.isoformat(),
        "napok": (veg - kezd).days,
        "negyedek": {"fekete": [1, hatar["zold"]-1], u"zöld": [hatar["zold"], hatar["piros"]-1],
                     "piros": [hatar["piros"], hatar["feher"]-1], u"fehér": [hatar["feher"], 52]},
        "hetek": hetek,
    }

if __name__ == "__main__":
    ev = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
    a = fut(ev)
    with open("zart/naptar.json", "w") as f:
        json.dump(a, f, ensure_ascii=False, indent=1)
    print(u"%s  |  nyitás %s  →  zárás %s  (%d nap)" % (a["ev"], a["nyitas"], a["zaras"], a["napok"]))
    for k, v in a["negyedek"].items():
        print(u"  %-7s %2d–%2d. hét  (%d hét)" % (k, v[0], v[1], v[1]-v[0]+1))
    print(u"\n  AZ ÜNNEPEK — és mikor kell kimennie a leckének")
    for h in a["hetek"]:
        for u_ in h["unnep"]:
            print(u"  %2d. hét  %s  %s%s   → küldés: %s" % (
                h["het"], u_["nap"], u_["nev"], (" " + u_["ora"]) if u_["ora"] else "", u_["kuldes"]))
    print(u"\n  HOLDÁLLÁSOK: %d db" % sum(len(h["hold"]) for h in a["hetek"]))
