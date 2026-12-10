#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Misztikus Ikana-kartyak. Minden mondat szo szerint az unnepi lapok
   zaro tanitasaibol vagy a nyilvanos evkorbol valo."""
import os
import shutil
import sys

from playwright.sync_api import sync_playwright

GYOKER = "/home/claude/ikana"
MUNKA = "/tmp/kartya"

# (azonosito, mondat, honnan, hatterkep)
MONDATOK = [
    ("valtozas", "Az ember nem attól változik,<br>hogy sokat akar.<br>Attól, hogy egy dolgot <em>végigvisz</em>.",
     "Az ünnepkörből · Téli napforduló", "img/keptar/tel-gyertya.jpg"),
    ("szabaly", "Egy szabály attól veszíti el a hatalmát,<br>hogy van <em>neve</em> és van <em>gazdája</em>.<br>Nem attól, hogy megszeged.",
     "Az ünnepkörből · Fény ünnepe", "img/keptar/hovirag-kristaly.jpg"),
    ("nevezni", "A nevén nevezni valamit<br>egy <em>mondat</em>.",
     "Az ünnepkörből · Fény ünnepe", "img/keptar/papir-kerdesek.jpg"),
    ("fa", "A fa nem attól terem,<br>hogy mindenhol hajt.<br>Attól, hogy valaki <em>mert elvenni</em> belőle.",
     "Az ünnepkörből · Tavaszi napéjegyenlőség", "img/keptar/mohakor-tavasz.jpg"),
    ("letetted", "Amit ma letettél,<br>az nem veszteség.<br>Az a hely, ahová jövőre <em>nő valami</em>.",
     "Az ünnepkörből · Tavaszi napéjegyenlőség", "img/keptar/csira-fagyos-fold.jpg"),
    ("hely", "Helyet adni könnyű,<br>amíg <em>üres</em> a hely.",
     "Az ünnepkörből · Tavaszi napéjegyenlőség", "img/keptar/kosar-reten.jpg"),
    ("szel", "Ha a <em>szélnek</em> mondod ki először,<br>embernek már könnyebb lesz.",
     "Az ünnepkörből · Életfa ünnep", "img/keptar/patak-viragok.jpg"),
    ("nincs-feladat", "Ez az egyetlen hét,<br>amikor <em>nincs feladatod</em>.",
     "Az ünnepkörből · Ispiláng", "img/keptar/rozsakvarc-tuskon.jpg"),
    ("kerdezni", "Amit nem tudsz,<br>azt még meg lehet kérdezni,<br>amíg <em>van kitől</em>.",
     "Az ünnepkörből · Ikana ünnepe", "img/keptar/osz-tuskon.jpg"),
    ("telefon", "Egy telefon néha elég ahhoz,<br>hogy egy <em>név</em> ne vesszen el végleg.",
     "Az ünnepkörből · Ikana ünnepe", "img/keptar/padlas-szarito.jpg"),
    ("hatranezni", "Hátranézni évente egyszer <em>szép</em>.",
     "Az ünnepkörből · Ikana ünnepe", "img/keptar/hold-padon.jpg"),
    ("meresed", "Ami először jut eszedbe,<br>az a te <em>mérésed</em>.",
     "Az ünnepkörből · Őszi napéjegyenlőség", "img/keptar/osz-alma-ko.jpg"),
    ("elszamolni", "Elszámolni egy évvel<br>egy <em>este</em> alatt lehet.",
     "Az ünnepkörből · Őszi napéjegyenlőség", "img/keptar/naplo-tea.jpg"),
    ("elfujhatod", "Ha ma este <em>kimondod</em>,<br>holnap reggel elfújhatod.",
     "Az ünnepkörből · A küszöb ünnepe", "img/keptar/kuszob-gyertya.jpg"),
    ("bezarult", "Itt bezárult a <em>kör</em>.",
     "Az ünnepkörből · A küszöb ünnepe", "img/keptar/teli-oltar.jpg"),
    ("nyolc-nap", "Nyolc ünnep<br>egy évben.",
     "Az évkör", "img/keptar/hold-stegen.jpg"),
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
            cel = os.path.join(MUNKA, "m_" + os.path.basename(kep))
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
    print("%d misztikus kartya -> %s" % (len(MONDATOK), kimenet))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "pin":
        gyart("misztikus-pin.html", 1000, 1500, "/tmp/kartya/misztikus-pin")
    else:
        gyart("misztikus.html", 1080, 1350, "/tmp/kartya/misztikus-ki")
