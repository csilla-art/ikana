#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ikana posztkartyak: irasonkent tobb valtozat, kulonbozo keppel."""
import html
import json
import os
import re
import shutil

from playwright.sync_api import sync_playwright

GYOKER = "/home/claude/ikana"
KI = "/tmp/kartya/ki-pin"
MUNKA = "/tmp/kartya"

# Masodik (harmadik) kep a keptarbol azoknak, ahol az irasban csak egy van.
# A parositas a tartalomhoz igazodik, nem veletlen.
TOVABBI = {
    "majd-ha-lesz-idom": ["img/orso-1280.jpg"],
    "kikelet":        ["img/hovirag-1280.jpg"],
    "jobb-anya":      ["img/fuvek-asztalon-1280.jpg"],
    "boldog":         ["img/nyari-ko-1280.jpg"],
    "soos-peter":     ["img/keptar/padlas-szarito.jpg", "img/kosar-mezon-1280.jpg"],
    "ukapa-full":     ["img/keptar/meszelt-fal.jpg", "img/oszi-tusko-1280.jpg"],
    "lattad-szoltal": ["img/keptar/naplo-tea.jpg", "img/naplemente-nadas-1280.jpg"],
    "ket-szo":        ["img/keptar/harom-ko-mohan.jpg", "img/mozsar-1280.jpg"],
    "kerdes-1885":    ["img/keptar/papir-kerdesek.jpg", "img/vasznon-szarad-1280.jpg"],
    "najduk":         ["img/keptar/tel-gyertya.jpg", "img/kodos-gyertya-1280.jpg"],
    "perekben-no":    ["img/keptar/osz-alma-ko.jpg", "img/patak-gyogynoveny-1280.jpg"],
    "elso-szint":     ["img/keptar/patak-ametiszt.jpg", "img/patak-no-1280.jpg"],
    "masodik-szint":  ["img/keptar/hold-padon.jpg", "img/naplemente-fak-1280.jpg"],
    "szabadsag":      ["img/keptar/kuszob-gyertya.jpg", "img/steg-no-1280.jpg"],
    "magam":          ["img/keptar/arates-kenyer.jpg", "img/aug1-kenyer-1280.jpg"],
    "magyarazod":     ["img/keptar/kosar-reten.jpg", "img/teli-gyertya-1280.jpg"],
    "villamharito":   ["img/keptar/no-esoben-tancol.jpg", "img/kerti-kor-1280.jpg"],
}


def tiszta(x):
    x = re.sub(r"<[^>]+>", " ", x or "")
    return re.sub(r"\s+", " ", html.unescape(x)).strip()


def alcimek(a):
    """Valtozatonkent mas egy mondat, hogy ne ugyanaz alljon mind a kettin."""
    sor = []
    for forras in (a.get("teaser"), a.get("sub")):
        s = tiszta(forras)
        if s and s not in sor:
            sor.append(s)
    # ha kell meg, az iras sajat rovid mondataibol
    if len(sor) < 3:
        for p in re.findall(r"<p>(.*?)</p>", a["body"], flags=re.S):
            s = tiszta(p)
            if 45 <= len(s) <= 110 and s not in sor and not s.endswith(":"):
                sor.append(s)
            if len(sor) >= 3:
                break
    return sor or [tiszta(a["title"])]


def kepek(a):
    sajat = [k for k in dict.fromkeys(
        re.findall(r'<img[^>]+src="(img/[^"]+\.jpg)"', a["body"]))
        if os.path.exists(os.path.join(GYOKER, k))]
    tovabbi = [k for k in TOVABBI.get(a["id"], [])
               if os.path.exists(os.path.join(GYOKER, k))]
    return sajat + tovabbi


def main():
    cikkek = json.load(open("/tmp/articles.json", encoding="utf-8"))
    shutil.rmtree(KI, ignore_errors=True)
    os.makedirs(KI, exist_ok=True)

    munka = []
    for a in cikkek:
        cim = tiszta(a["title"])
        cimke = tiszta(a["tag"]) or "Ikana"
        alc = alcimek(a)
        for i, kep in enumerate(kepek(a)):
            cel = os.path.join(MUNKA, "kep_%s_%d.jpg" % (a["id"], i + 1))
            shutil.copy(os.path.join(GYOKER, kep), cel)
            munka.append({
                "fajl": os.path.basename(cel),
                "cimke": cimke,
                "cim": cim,
                "alcim": alc[i % len(alc)],
                "ki": os.path.join(KI, "%s-%d.jpg" % (a["id"], i + 1)),
            })

    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1000, "height": 1500})
        for m in munka:
            pg.goto("file:///tmp/kartya/kartya-pin.html")
            pg.eval_on_selector("#foto", "(e,s)=>e.src=s", m["fajl"])
            pg.eval_on_selector("#cimke", "(e,s)=>e.textContent=s", m["cimke"])
            pg.eval_on_selector("#cim", """(e,s)=>{e.textContent=s;
                e.className = s.length>44 ? 'nagyon-kicsi' : (s.length>30 ? 'kicsi' : '');}""",
                                m["cim"])
            pg.eval_on_selector("#alcim", "(e,s)=>e.textContent=s", m["alcim"])
            pg.wait_for_timeout(420)
            pg.screenshot(path=m["ki"].replace(".jpg", ".png"))
        b.close()

    # png -> jpg, hogy kisebb legyen
    from PIL import Image
    for m in munka:
        p = m["ki"].replace(".jpg", ".png")
        Image.open(p).convert("RGB").save(m["ki"], "JPEG", quality=88,
                                          optimize=True, progressive=True)
        os.remove(p)

    print("%d kartya kesz, %d irashoz" % (len(munka), len(cikkek)))


if __name__ == "__main__":
    main()
