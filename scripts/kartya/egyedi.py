#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harom egyedi pin-irany, az Ikana sajat anyagabol: forrascedula, evszam-letra, szobontas."""
import os
import shutil

from playwright.sync_api import sync_playwright

MUNKA = "/tmp/kartya"
KI = "/tmp/kartya/ki-egyedi"

BETU = """
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-400-normal.woff2") format("woff2");font-weight:400}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-ext-400-normal.woff2") format("woff2");font-weight:400;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-600-normal.woff2") format("woff2");font-weight:600}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-ext-600-normal.woff2") format("woff2");font-weight:600;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-400-italic.woff2") format("woff2");font-weight:400;font-style:italic}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-ext-400-italic.woff2") format("woff2");font-weight:400;font-style:italic;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:PlexMono;src:url("f/ibm-plex-mono-latin-400-normal.woff2") format("woff2");font-weight:400}
@font-face{font-family:PlexMono;src:url("f/ibm-plex-mono-latin-ext-400-normal.woff2") format("woff2");font-weight:400;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:PlexMono;src:url("f/ibm-plex-mono-latin-600-normal.woff2") format("woff2");font-weight:600}
@font-face{font-family:Spectral;src:url("f/spectral-latin-400-normal.woff2") format("woff2");font-weight:400}
@font-face{font-family:Spectral;src:url("f/spectral-latin-ext-400-normal.woff2") format("woff2");font-weight:400;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1000px;height:1500px}
body{background:#F2EFE9;font-family:Cormorant,serif;-webkit-font-smoothing:antialiased}
.lap{width:1000px;height:1500px;position:relative;overflow:hidden}
.mono{font-family:PlexMono,monospace;letter-spacing:.18em;text-transform:uppercase}
"""

ZOLD = "#102E28"
ARANY = "#D9B267"
KREM = "#F2EFE9"
HALVANY = "#9FBCB0"


def cedula(c):
    return f"""<div class="lap" style="background:{KREM};padding:64px">
<div style="position:absolute;inset:64px;border:2px solid {ZOLD};opacity:.9"></div>
<div style="position:absolute;right:92px;bottom:300px;font-family:Cormorant;font-weight:600;
 font-size:430px;line-height:.75;color:{ZOLD};opacity:.07">{c['ev']}</div>
<div style="position:relative;padding:76px 72px;height:100%;display:flex;flex-direction:column">
  <div class="mono" style="font-size:16px;color:{ZOLD};opacity:.75">{c['fejlec']}</div>
  <div style="height:2px;background:{ZOLD};opacity:.25;margin:26px 0 0"></div>
  <div style="margin-top:84px;font-weight:600;font-size:92px;line-height:1.04;color:{ZOLD}">{c['cim']}</div>
  <div style="width:120px;height:5px;background:{ARANY};margin:44px 0 40px"></div>
  <div style="font-family:Spectral,serif;font-size:31px;line-height:1.62;color:{ZOLD};opacity:.92;max-width:700px">{c['szoveg']}</div>
  <div style="margin-top:auto">
    <div style="height:2px;background:{ZOLD};opacity:.25;margin-bottom:28px"></div>
    <div class="mono" style="font-size:15px;color:{ZOLD};opacity:.8;line-height:2.1">{c['forras']}</div>
    <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:30px">
      <div class="mono" style="font-size:19px;letter-spacing:.42em;color:{ZOLD}">IKANA</div>
      <div class="mono" style="font-size:14px;color:{ZOLD};opacity:.6">ikana.hu</div>
    </div>
  </div>
</div></div>"""


def letra(c):
    sorok = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:40px;padding:30px 0;
 border-bottom:1px solid rgba(242,239,233,.16)">
 <div class="mono" style="font-size:42px;color:{ARANY};letter-spacing:.06em;min-width:150px">{e}</div>
 <div style="font-size:46px;color:{KREM};line-height:1.2">{j}</div></div>"""
        for e, j in c["sorok"])
    return f"""<div class="lap" style="background:{ZOLD};padding:84px 78px;display:flex;flex-direction:column">
  <div class="mono" style="font-size:16px;color:{ARANY}">{c['fejlec']}</div>
  <div style="margin:auto 0">
    <div style="font-weight:600;font-size:86px;line-height:1.06;color:{KREM}">{c['cim']}</div>
    <div style="margin-top:74px">{sorok}</div>
    <div style="margin-top:56px;font-family:Spectral,serif;font-size:32px;line-height:1.6;color:{HALVANY}">{c['zaro']}</div>
  </div>
  <div style="display:flex;justify-content:space-between;align-items:flex-end">
    <div class="mono" style="font-size:19px;letter-spacing:.42em;color:{KREM}">IKANA</div>
    <div class="mono" style="font-size:14px;color:{HALVANY}">ikana.hu</div>
  </div></div>"""


def bontas(c):
    return f"""<div class="lap" style="background:{KREM};padding:84px 78px;display:flex;flex-direction:column">
  <div class="mono" style="font-size:16px;color:{ZOLD};opacity:.75">{c['fejlec']}</div>
  <div style="margin:auto 0;text-align:center">
    <div class="mono" style="font-size:15px;color:{ZOLD};opacity:.55;margin-bottom:34px">{c['cimke_fent']}</div>
    <div style="font-weight:600;font-size:128px;line-height:1;color:{ZOLD};letter-spacing:-.01em">{c['szo_fent']}</div>
    <div style="margin:54px auto;width:3px;height:92px;background:{ARANY}"></div>
    <div style="font-weight:600;font-size:128px;line-height:1;color:{ZOLD};letter-spacing:-.01em">{c['szo_lent']}</div>
    <div class="mono" style="font-size:15px;color:{ZOLD};opacity:.55;margin-top:34px">{c['cimke_lent']}</div>
  </div>
  <div style="font-family:Spectral,serif;font-size:32px;line-height:1.6;color:{ZOLD};opacity:.92;text-align:center;
   border-top:2px solid rgba(16,46,40,.25);padding-top:40px">{c['szoveg']}</div>
  <div style="margin-top:38px;display:flex;justify-content:space-between;align-items:flex-end">
    <div class="mono" style="font-size:19px;letter-spacing:.42em;color:{ZOLD}">IKANA</div>
    <div class="mono" style="font-size:14px;color:{ZOLD};opacity:.6">ikana.hu</div>
  </div></div>"""


MINTAK = [
    ("1-forrascedula", cedula, {
        "fejlec": "Néprajzi forráscédula · Szeged vidéke",
        "ev": "1885",
        "cim": "Ki a Nagy&shy;boldog&shy;asszony?",
        "szoveg": "Akik jártak hitoktatásra, azt mondták: Mária. Akik nem jártak, "
                  "habozás nélkül azt mondták: Szent Anna.",
        "forras": "Forrás &nbsp;·&nbsp; Kálmány Lajos, 1885<br>Gyűjtés &nbsp;·&nbsp; "
                  "Szőreg, Ó-Szent-Iván, Klárafalva, Oroszlámos",
    }),
    ("2-evszamletra", letra, {
        "fejlec": "Egy szó útja",
        "cim": "A jobb anyából<br>lett a boszorkány",
        "sorok": [("1562", "nagyanya"), ("1723", "öregasszony"),
                  ("1764", "rosszindulatú öregasszony"), ("1791", "boszorkány")],
        "zaro": "Kétszázhuszonkilenc év. Senki nem döntött róla.",
    }),
    ("3-szobontas", bontas, {
        "fejlec": "Ahol a határ elcsúszott",
        "cimke_fent": "1562 · nagyanya",
        "szo_fent": "job · anya",
        "szo_lent": "jó · banya",
        "cimke_lent": "1791 · boszorkány",
        "szoveg": "Egyetlen határ csúszott el egy szó közepén, és<br>megszületett egy szó, ami addig nem létezett.",
    }),
]


def main():
    shutil.rmtree(KI, ignore_errors=True)
    os.makedirs(KI, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1000, "height": 1500})
        for nev, fn, adat in MINTAK:
            html = ("<!DOCTYPE html><html lang=hu><head><meta charset=utf-8><style>"
                    + BETU + "</style></head><body>" + fn(adat) + "</body></html>")
            p = os.path.join(MUNKA, "egyedi_%s.html" % nev)
            open(p, "w", encoding="utf-8").write(html)
            pg.goto("file://" + p)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(KI, nev + ".png"))
        b.close()
    from PIL import Image
    for nev, _, _ in MINTAK:
        s = os.path.join(KI, nev + ".png")
        Image.open(s).convert("RGB").save(os.path.join(KI, nev + ".jpg"), "JPEG",
                                          quality=90, optimize=True, progressive=True)
        os.remove(s)
        print(nev, os.path.getsize(os.path.join(KI, nev + ".jpg")) // 1024, "kB")


if __name__ == "__main__":
    main()
