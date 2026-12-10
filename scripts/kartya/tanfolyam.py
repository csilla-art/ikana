#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nagyon misztikus kartyak az Ot irany fele fordulva tanfolyamhoz.
   Minden mondat Csilla sajat szovege: a nyilvanos tanfolyamleirasbol
   vagy a kor tanitasaibol. Gyakorlat es szerkezet nem kerul ki."""
import os
import shutil
import sys

from playwright.sync_api import sync_playwright

GYOKER = "/home/claude/ikana"
MUNKA = "/tmp/kartya"

MONDATOK = [
    ("ot-irany", "Öt irány felé fordulva.<br>Ötvenkét hét,<br>egy teljes <em>fordulat</em>.",
     "A tanfolyam", "img/keptar/mohakor-tavasz.jpg"),
    ("ket-kor", "Kint az <em>év járása</em>,<br>benned a saját <em>rended</em>.",
     "A tanfolyamból", "img/keptar/hold-tonal.jpg"),
    ("napkor-holdkor", "A napkör arról szól,<br>hogy hol vagy az évben.<br>A holdkör arról,<br>hogy mit teszel <em>most</em>.",
     "A kör tanításából", "img/keptar/hold-stegen.jpg"),
    ("irany", "A napkör nélkül<br>a holdkör üres:<br>ismételsz valamit,<br>aminek nincs <em>iránya</em>.",
     "A kör tanításából", "img/keptar/hold-teli-hidon.jpg"),
    ("mi-van-soron", "A kör megmondja, mi van soron —<br>és azt is, mi <em>nincs</em>.",
     "A kör tanításából", "img/keptar/kuszob-gyertya.jpg"),
    ("ritmus", "Egy ritmust nem kell <em>megértened</em><br>ahhoz, hogy működjön.",
     "A kör tanításából", "img/keptar/patak-ametiszt.jpg"),
    ("tartottak", "Az asszonyok <em>tartották</em>,<br>de nem magyarázták.",
     "A kör tanításából", "img/keptar/padlas-szarito.jpg"),
    ("nem-kell", "Nem az, hogy mindig mindenre képes vagy.<br>Hanem hogy <em>nem is kell</em> annak lenned.",
     "A kör tanításából", "img/keptar/kovek-zsalyacsomo.jpg"),
    ("tarto-szerep", "A tartó szerep<br>nem <em>alárendelt</em> szerep.",
     "A kör tanításából", "img/keptar/tel-gyertya.jpg"),
    ("ket-no", "Két nő, két szerep,<br>egy <em>munka</em>.",
     "A kör tanításából", "img/keptar/csokorkotes.jpg"),
    ("adatok", "Nem rendszert adok,<br>hanem <em>adatokat</em>.",
     "A tanfolyamból", "img/keptar/mozsar-szaritott.jpg"),
    ("nincs-beavatas", "Nem lesz fogadalom,<br>nem lesz <em>beavatás</em>.",
     "A tanfolyamból", "img/keptar/teli-oltar.jpg"),
    ("hatarok", "Semmi nem ígér eredményt,<br>és semmi nem irányul<br>másik <em>emberre</em>.",
     "A tanfolyamból", "img/keptar/harom-ko-mohan.jpg"),
    ("ahol-jar", "Nem az elején kezdesz.<br>Ott kapcsolódsz be,<br>ahol a kör éppen <em>jár</em>.",
     "A tanfolyamból", "img/keptar/osz-tuskon.jpg"),
    ("birtokaban", "Hogy az erődnek<br>ne csak a tudatában,<br>hanem a <em>birtokában</em> is légy.",
     "A tanfolyamból", "img/keptar/rozsakvarc-tuskon.jpg"),
    ("napforduló", "A téli <em>napfordulón</em> nyílik.",
     "December 21.", "img/keptar/hovirag-kristaly.jpg"),
]


def hossz(m):
    return len(m.replace("<br>", " ").replace("<em>", "").replace("</em>", ""))


def gyart(sablon, szeles, magas, kimenet):
    shutil.rmtree(kimenet, ignore_errors=True)
    os.makedirs(kimenet, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": szeles, "height": magas})
        for azon, mondat, honnan, kep in MONDATOK:
            pg.goto("file:///tmp/kartya/" + sablon)
            cel = os.path.join(MUNKA, "tf_" + os.path.basename(kep))
            if not os.path.exists(cel):
                shutil.copy(os.path.join(GYOKER, kep), cel)
            pg.eval_on_selector("#foto", "(e,s)=>e.src=s", os.path.basename(cel))
            pg.eval_on_selector("#hatter", "e=>e.hidden=false")
            n = hossz(mondat)
            oszt = "kicsi" if n > 62 else ("kozepes" if n > 34 else "")
            pg.eval_on_selector("#mondat",
                                "(e,a)=>{e.innerHTML=a[0]; e.className='mondat '+a[1];}",
                                [mondat, oszt])
            pg.eval_on_selector("#honnan", "(e,s)=>e.textContent=s", honnan)
            pg.wait_for_timeout(450)
            pg.screenshot(path=os.path.join(kimenet, azon + ".png"))
        b.close()

    from PIL import Image
    for f in os.listdir(kimenet):
        if f.endswith(".png"):
            p = os.path.join(kimenet, f)
            Image.open(p).convert("RGB").save(p[:-4] + ".jpg", "JPEG", quality=88,
                                              optimize=True, progressive=True)
            os.remove(p)
    print("%d tanfolyam-kartya -> %s" % (len(MONDATOK), kimenet))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "pin":
        gyart("tanfolyam-pin.html", 1000, 1500, "/tmp/kartya/tanfolyam-pin")
    else:
        gyart("tanfolyam.html", 1080, 1350, "/tmp/kartya/tanfolyam-ki")
