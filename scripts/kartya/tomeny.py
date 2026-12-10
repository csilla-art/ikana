#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tomeny Ikana-kartyak: par szo, egy uzenet. Minden mondat Csilla sajat irasabol."""
import os
import shutil
import sys

from playwright.sync_api import sync_playwright

GYOKER = "/home/claude/ikana"
MUNKA = "/tmp/kartya"

# (azonosito, mondat, honnan valo iras, hatterkep vagy None = sima zold lap)
MONDATOK = [
    ("ido-elveszik", "Az idő nem lesz.<br>Az időt <em>elveszik</em>.",
     "majd-ha-lesz-idom", "img/mosogato-ablak-1280.jpg"),
    ("feltetel", "Mindig volt egy <em>feltétel</em>.",
     "majd-ha-lesz-idom", None),
    ("vihar", "A vihar akkor is lemegy,<br>ha <em>nem rajtad</em>.",
     "villamharito", "img/vihar-fa-1280.jpg"),
    ("villamharito", "A villámhárító nem állítja meg a vihart.<br>Utat ad neki.",
     "villamharito", None),
    ("nev-nelkul", "Százhetvenkilenc oldalon<br>egyetlen nőnek sincs <em>neve</em>.",
     "soos-peter", "img/a-nev-helye-1280.jpg"),
    ("nevere-nem", "A nevére nem emlékszel.",
     "soos-peter", None),
    ("indokolt-nem", "Az indokolt nem<br>nem döntés. <em>Ajánlat.</em>",
     "magyarazod", "img/csukott-ajto-1280.jpg"),
    ("test-veled", "Ami a testeddel történik,<br>az <em>veled</em> történik.",
     "magam", "img/kenyerteszta-1280.jpg"),
    ("rael-utolsonak", "Ez egy szerep:<br>a nő, aki <em>ráér utolsónak</em>.",
     "magam", None),
    ("bizol-a-szemedben", "Ami elvész, az nem az igazad.<br>Az, hogy bízol a <em>szemedben</em>.",
     "lattad-szoltal", "img/nadas-szel-1280.jpg"),
    ("allapotod", "Amint a saját állapotod<br>valaki mástól függ,<br><em>elvesztetted</em>.",
     "szabadsag", "img/kulcs-belul-1280.jpg"),
    ("masodik-mukodik", "Nem azért áll meg,<br>mert nem bírja.<br>Azért, mert a második <em>működik</em>.",
     "masodik-szint", None),
    ("test-otthon", "Az érzéseid nem tartanak meg,<br>ha a tested nincs <em>otthon sehol</em>.",
     "elso-szint", "img/viz-kovek-1280.jpg"),
    ("perekben", "A perekben <em>nő</em>.<br>A mondákban férfi.",
     "perekben-no", "img/ures-szek-1280.jpg"),
    ("uk", "Az <em>ük</em> hatszáz éve<br>nagyanyát jelent.",
     "ukapa-full", "img/nyolc-ko-1194.jpg"),
    ("harom-eljaras", "Három külön eljárás,<br>ugyanarra a <em>célra</em>.",
     "ket-szo", "img/harom-ko-1280.jpg"),
    ("jobb-anya", "A jobb anyából<br>lett a <em>boszorkány</em>.",
     "jobb-anya", None),
    ("doboló", "Saját sátra volt.<br>Az anyja melegítette<br>a <em>dobot</em>.",
     "najduk", "img/boroka-tuz-1280.jpg"),
    ("akadaly-datum", "Az igazi akadálynak <em>dátuma</em> van.<br>A feltételnek nincs.",
     "majd-ha-lesz-idom", "img/mezei-fuvek-1280.jpg"),
    ("ami-otthon", "Ami <em>otthon</em> van,<br>azzal kell kezdeni.",
     "majd-ha-lesz-idom", "img/keptar/meszeles.jpg"),
    ("halasztas", "A szép füzet, a nyugodtabb időszak,<br>a jó pillanat: mind <em>halasztások</em>,<br>csak jól vannak öltözve.",
     "majd-ha-lesz-idom", "img/barka-tal-1280.jpg"),
    ("egy-dolog-volt", "Ami egy szóban <em>együtt</em> van,<br>az valaha egy dolog volt.",
     "kikelet", "img/keptar/kikelet-tal.jpg"),
    ("nyelv-orzi", "A nyelv őrzi azt is,<br>amit az ember <em>elfelejtett</em>.",
     "kikelet", "img/keptar/szaritas-vasznon.jpg"),
    ("ige-irany", "Egy ige, egy <em>irány</em>,<br>egy évszak.",
     "kikelet", "img/keptar/tavasz-kovek.jpg"),
    ("magunkon", "Már nem kell hozzá külső ellenség.<br><em>Elvégezzük magunkon.</em>",
     "jobb-anya", "img/keptar/reti-ko-tallal.jpg"),
    ("aznap-kezdodik", "Aznap kezdődik,<br>amikor <em>előveszed</em>.",
     "majd-ha-lesz-idom", "img/keptar/reti-viragok-kosar.jpg"),
    ("anyanal-jobb", "Volt egy szó, ami azt jelentette:<br>az anyánál is <em>jobb</em>.",
     "jobb-anya", "img/keptar/no-zsalyat-vag.jpg"),
]


def hossz(m):
    return len(m.replace("<br>", " ").replace("<em>", "").replace("</em>", ""))


def gyart(sablon, szeles, magas, kimenet):
    shutil.rmtree(kimenet, ignore_errors=True)
    os.makedirs(kimenet, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": szeles, "height": magas})
        for azon, mondat, _iras, kep in MONDATOK:
            pg.goto("file:///tmp/kartya/" + sablon)
            if kep:
                cel = os.path.join(MUNKA, "t_" + os.path.basename(kep))
                if not os.path.exists(cel):
                    shutil.copy(os.path.join(GYOKER, kep), cel)
                pg.eval_on_selector("#foto", "(e,s)=>e.src=s", os.path.basename(cel))
                pg.eval_on_selector("#hatter", "e=>e.hidden=false")
            n = hossz(mondat)
            oszt = "kicsi" if n > 62 else ("kozepes" if n > 38 else "")
            pg.eval_on_selector("#mondat", """(e,a)=>{e.innerHTML=a[0]; e.className='mondat '+a[1];}""",
                                [mondat, oszt])
            pg.wait_for_timeout(420)
            pg.screenshot(path=os.path.join(kimenet, azon + ".png"))
        b.close()

    from PIL import Image
    for f in os.listdir(kimenet):
        if f.endswith(".png"):
            p = os.path.join(kimenet, f)
            Image.open(p).convert("RGB").save(p[:-4] + ".jpg", "JPEG", quality=88,
                                              optimize=True, progressive=True)
            os.remove(p)
    print("%d tomeny kartya -> %s" % (len(MONDATOK), kimenet))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "pin":
        gyart("tomeny-pin.html", 1000, 1500, "/tmp/kartya/tomeny-pin")
    else:
        gyart("tomeny.html", 1080, 1350, "/tmp/kartya/tomeny-ki")
