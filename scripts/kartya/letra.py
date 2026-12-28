#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Az evszam-letra harom valtozata. A 3. az igazi: az evek tavolsaga aranyos a valos idovel."""
import os
import shutil

from playwright.sync_api import sync_playwright

MUNKA = "/tmp/kartya"
KI = "/tmp/kartya/ki-letra"

ZOLD = "#102E28"
ARANY = "#D9B267"
KREM = "#F2EFE9"
HALVANY = "#9FBCB0"

BETU = """
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-400-normal.woff2") format("woff2");font-weight:400}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-ext-400-normal.woff2") format("woff2");font-weight:400;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-600-normal.woff2") format("woff2");font-weight:600}
@font-face{font-family:Cormorant;src:url("f/cormorant-garamond-latin-ext-600-normal.woff2") format("woff2");font-weight:600;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:PlexMono;src:url("f/ibm-plex-mono-latin-400-normal.woff2") format("woff2");font-weight:400}
@font-face{font-family:PlexMono;src:url("f/ibm-plex-mono-latin-ext-400-normal.woff2") format("woff2");font-weight:400;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:PlexMono;src:url("f/ibm-plex-mono-latin-600-normal.woff2") format("woff2");font-weight:600}
@font-face{font-family:Spectral;src:url("f/spectral-latin-400-normal.woff2") format("woff2");font-weight:400}
@font-face{font-family:Spectral;src:url("f/spectral-latin-ext-400-normal.woff2") format("woff2");font-weight:400;unicode-range:U+0100-024F,U+1E00-1EFF,U+2C60-2C7F,U+A720-A7FF}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1000px;height:1500px}
body{background:#102E28;font-family:Cormorant,serif;-webkit-font-smoothing:antialiased}
.lap{width:1000px;height:1500px;position:relative;overflow:hidden;background:#102E28;
 padding:88px 78px;display:flex;flex-direction:column}
.mono{font-family:PlexMono,monospace;letter-spacing:.18em;text-transform:uppercase}
.fejlec{font-size:16px;letter-spacing:.3em}
.cim{font-weight:600;font-size:84px;line-height:1.06;color:#F2EFE9}
.labl{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end}
"""

ADAT = {
    "fejlec": "Egy szó útja",
    "cim": "A jobb anyából<br>lett a boszorkány",
    "sorok": [(1562, "nagyanya"), (1723, "öregasszony"),
              (1764, "rosszindulatú öregasszony"), (1791, "boszorkány")],
    "zaro": "Kétszázhuszonkilenc év. Senki nem döntött róla.",
}


def keret(belso):
    return f"""<div class="lap">
  <div class="mono fejlec" style="color:{ARANY}">{ADAT['fejlec']}</div>
  <div style="margin:auto 0">{belso}</div>
  <div class="labl">
    <div class="mono" style="font-size:19px;letter-spacing:.42em;color:{KREM}">IKANA</div>
    <div class="mono" style="font-size:14px;color:{HALVANY}">ikana.hu</div>
  </div></div>"""


def lepcso():
    """Minden sor beljebb lep, aranyszinu lepcso koti ossze oket."""
    n = len(ADAT["sorok"])
    sm, lep, mag = 46, 162, 40
    sz, ma = 844, (n - 1) * lep + 90
    p = ["M %d,%d" % (10, mag)]
    for i in range(1, n):
        kozep = mag + lep * (i - 0.5)
        p.append("V %d H %d V %d" % (kozep, 10 + i * sm, mag + lep * i))
    svg = (f'<svg width="{sz}" height="{ma}" style="position:absolute;left:0;top:0">'
           f'<path d="{" ".join(p)}" fill="none" stroke="{ARANY}" stroke-width="3" opacity=".55"/>'
           + "".join(f'<circle cx="{10 + i * sm}" cy="{mag + lep * i}" r="7" fill="{ARANY}"/>'
                     for i in range(n)) + "</svg>")
    sorok = "".join(
        f"""<div style="position:absolute;left:{10 + i * sm + 34}px;top:{mag + lep * i - 62}px">
  <div class="mono" style="font-size:34px;letter-spacing:.06em;color:{ARANY}">{e}</div>
  <div style="font-size:46px;line-height:1.15;color:{KREM};margin-top:4px">{j}</div></div>"""
        for i, (e, j) in enumerate(ADAT["sorok"]))
    return (f'<div class="cim">{ADAT["cim"]}</div>'
            f'<div style="position:relative;height:{ma}px;margin-top:66px">{svg}{sorok}</div>'
            f'<div style="margin-top:34px;font-family:Spectral,serif;font-size:31px;'
            f'line-height:1.6;color:{HALVANY}">{ADAT["zaro"]}</div>')


def szalag(evekkel):
    """Fuggoleges idotengely: a sorok tavolsaga a valos evszamoknak felel meg."""
    e0 = ADAT["sorok"][0][0]
    e9 = ADAT["sorok"][-1][0]
    tav = e9 - e0
    ma = 620
    x = 150
    y = [round((e - e0) / tav * ma) for e, _ in ADAT["sorok"]]
    svg = (f'<svg width="844" height="{ma + 20}" style="position:absolute;left:0;top:0">'
           f'<line x1="{x}" y1="0" x2="{x}" y2="{ma}" stroke="{ARANY}" stroke-width="3" opacity=".45"/>'
           + "".join(f'<line x1="{x}" y1="{t}" x2="{x + 34}" y2="{t}" stroke="{ARANY}" '
                     f'stroke-width="3"/><circle cx="{x}" cy="{t}" r="8" fill="{ARANY}"/>'
                     for t in y) + "</svg>")
    sorok = "".join(
        f"""<div style="position:absolute;left:{x + 54}px;top:{t - 29}px;display:flex;
 align-items:baseline;gap:26px;white-space:nowrap">
  <div class="mono" style="font-size:31px;letter-spacing:.05em;color:{ARANY}">{e}</div>
  <div style="font-size:45px;line-height:1;color:{KREM}">{j}</div></div>"""
        for t, (e, j) in zip(y, ADAT["sorok"]))
    kozok = ""
    if evekkel:
        kozok = "".join(
            f"""<div class="mono" style="position:absolute;right:{844 - x + 28}px;
 top:{(y[i] + y[i + 1]) // 2 - 11}px;font-size:17px;color:{HALVANY};opacity:.85">{
   ADAT['sorok'][i + 1][0] - ADAT['sorok'][i][0]} év</div>"""
            for i in range(len(y) - 1))
    return (f'<div class="cim">{ADAT["cim"]}</div>'
            f'<div style="position:relative;height:{ma + 40}px;margin-top:96px">{svg}{sorok}{kozok}</div>'
            f'<div style="margin-top:44px;font-family:Spectral,serif;font-size:31px;'
            f'line-height:1.6;color:{HALVANY}">{ADAT["zaro"]}</div>')


MINTAK = [
    ("1-lepcso", lepcso()),
    ("2-idoszalag", szalag(False)),
    ("3-idoszalag-evekkel", szalag(True)),
]


def main():
    shutil.rmtree(KI, ignore_errors=True)
    os.makedirs(KI, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1000, "height": 1500})
        for nev, belso in MINTAK:
            html = ("<!DOCTYPE html><html lang=hu><head><meta charset=utf-8><style>"
                    + BETU + "</style></head><body>" + keret(belso) + "</body></html>")
            p = os.path.join(MUNKA, "letra_%s.html" % nev)
            open(p, "w", encoding="utf-8").write(html)
            pg.goto("file://" + p)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(KI, nev + ".png"))
        b.close()
    from PIL import Image
    for nev, _ in MINTAK:
        s = os.path.join(KI, nev + ".png")
        Image.open(s).convert("RGB").save(os.path.join(KI, nev + ".jpg"), "JPEG",
                                          quality=90, optimize=True, progressive=True)
        os.remove(s)
        print(nev, os.path.getsize(os.path.join(KI, nev + ".jpg")) // 1024, "kB")


if __name__ == "__main__":
    main()
