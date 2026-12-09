#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Az Ikana visszaigazolo levelenek ket valtozata.
   A levelezoprogramok nagy resze kidobja a <style> blokkot, ezert minden
   stilus a tagekben all, es a szerkezetet tablazatok tartjak."""
import io

PAPIR  = "#FBF7EF"
TINTA  = "#2A2724"
HALVANY= "#6E675E"
VONAL  = "#CFC9BE"
ZOLD   = "#102E28"
SARGA  = "#C9A188"
ROZSA  = "#F6EAE6"
PANEL  = "#EFEBE3"
BETU   = "Georgia,'Times New Roman',serif"

def cim(sz):
    return (f'<p style="margin:0 0 10px;font:400 11px/1.6 {BETU};letter-spacing:.22em;'
            f'text-transform:uppercase;color:{HALVANY}">{sz}</p>')

def bek(sz, also=16):
    return f'<p style="margin:0 0 {also}px;font:400 16px/1.75 {BETU};color:{TINTA}">{sz}</p>'

def doboz(belso, hatter="#FFFFFF", keret=VONAL):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="margin:0 0 24px;background:{hatter};border:1px solid {keret};border-radius:4px">'
            f'<tr><td style="padding:22px 24px 8px">{belso}</td></tr></table>')

def level(mod):
    egyben = (mod == "egyben")

    ar = (bek('<span style="font-size:21px">[ÖSSZEG] Ft</span><br>'
              '<span style="color:%s;font-size:15px">egy összegben, az egész évre</span>' % HALVANY, 10)
          if egyben else
          bek('<span style="font-size:21px">[ÖSSZEG] Ft / hó</span><br>'
              '<span style="color:%s;font-size:15px">tizenkét hónapon át</span>' % HALVANY, 10))

    ar += bek('<span style="font-size:14px;color:%s">Alanyi adómentesség miatt áfát nem tartalmaz.%s</span>'
              % (HALVANY, "" if egyben else " Ugyanazt kapod, mint aki egyben fizet — az egész évet, az első naptól."), 8)

    fiz = (bek('<strong>Kedvezményezett:</strong> [NÉV]<br>'
               '<strong>Számlaszám:</strong> [SZÁMLASZÁM]<br>'
               '<strong>Közlemény:</strong> [A JELENTKEZŐ NEVE] — Ikana<br>'
               '<strong>Határidő:</strong> [DÁTUM]', 10)
           if egyben else
           bek('<strong>Kedvezményezett:</strong> [NÉV]<br>'
               '<strong>Számlaszám:</strong> [SZÁMLASZÁM]<br>'
               '<strong>Közlemény:</strong> [A JELENTKEZŐ NEVE] — Ikana<br>'
               '<strong>Első részlet:</strong> [DÁTUM], utána minden hónap [X]-ig', 10))

    fiz += bek('<span style="font-size:14px;color:%s">A számlát %s e-mailben küldöm.%s</span>'
               % (HALVANY,
                  "a fizetés beérkezése után" if egyben else "minden hónapban",
                  "" if egyben else " Nincs csoportos beszedés, és nem vonok le semmit automatikusan."), 8)

    felmond = "" if egyben else bek(
        'A következő hónap előtt bármikor felmondhatod egy e-maillel. Ilyenkor a már kifizetett '
        'hónapok megmaradnak, továbbit nem kell fizetned.')

    mikor = ("a fizetés beérkezése után rögtön küldöm a jelszót"
             if egyben else "az első részlet beérkezése után rögtön küldöm a jelszót")

    return f"""<!DOCTYPE html>
<html lang="hu"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Visszaigazolás — Öt irány felé fordulva</title></head>
<body style="margin:0;padding:0;background:{PANEL};-webkit-text-size-adjust:100%">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">Visszaigazolom a jelentkezésedet — és egy kérdés, amire választ kérek.</div>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{PANEL}">
<tr><td align="center" style="padding:28px 12px 40px">

<!--[if mso]><table role="presentation" width="600" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="width:100%;max-width:600px;margin:0 auto;background:{PAPIR};border:1px solid {VONAL};border-radius:6px;overflow:hidden">

  <tr><td style="background:{ZOLD};padding:30px 24px 26px" align="center">
    <p style="margin:0;font:400 20px/1.3 {BETU};letter-spacing:.34em;color:{PAPIR}">IKANA</p>
    <p style="margin:9px 0 0;font:400 11px/1.6 {BETU};letter-spacing:.2em;text-transform:uppercase;color:{SARGA}">Öt irány felé fordulva</p>
  </td></tr>

  <tr><td style="padding:0">
    <img src="https://csilla-art.github.io/ikana/levelek/kep/fej.jpg" width="600" height="300" alt="Méhviaszgyertya és hegyikristály egy havas erdőben" style="display:block;width:100%;max-width:600px;height:auto;border:0">
  </td></tr>

  <tr><td style="padding:34px 32px 10px">

    <p style="margin:0 0 16px;font:400 23px/1.4 {BETU};color:{TINTA}">Isten hozott, <strong>[NÉV]</strong>!</p>
    {bek('Jó, hogy megérkeztél. Örülök neked.')}
    {bek('Most már csak néhány nap, és indulunk. Addig is: ez a levél a visszaigazolás, és benne van minden, amire szükséged lesz. Nem kell most mindent elolvasnod — tedd el, és keresd elő, ha kérdésed támad.')}

    <p align="center" style="margin:26px 0;font:400 15px/1 {BETU};letter-spacing:.5em;color:{SARGA}">&#10086; &#10087; &#10086;</p>

    {cim('Amire jelentkeztél')}
    {bek('<strong>Öt irány felé fordulva</strong> — egy teljes év, két körrel. Kint az év járása, benned a saját rended. Nem kell sietned vele, és nem lehet lemaradni róla.')}
    {doboz(bek('<strong>Hétfőn</strong> a kör gyakorlata.<br>'
               '<strong>Csütörtökön</strong> a Fonó tanítása.<br>'
               '<strong>Évente nyolcszor</strong>, egy nappal az ünnep előtt, az ünnepi kapunyitó.', 10)
           + bek('<span style="font-size:14px;color:%s">A leckék jelszóval védett oldalon érhetők el, hanganyaggal.</span>' % HALVANY, 8),
           PANEL)}

    {cim('Az összeg')}
    {ar}

    {cim('Fizetés')}
    {fiz}
    {felmond}

    <p align="center" style="margin:30px 0 26px;font:400 15px/1 {BETU};letter-spacing:.5em;color:{SARGA}">&#10086; &#10087; &#10086;</p>

    {doboz(
        cim('Egy kérdés, amire választ kérek')
        + bek('Ez a rész kicsit hivatalos, de muszáj, és gyorsan túl leszünk rajta.', 14)
        + bek('A tanfolyam digitális tartalom, és a jogszabály szerint tizennégy napon belül indokolás nélkül meggondolhatod magad. Ez a jog viszont megszűnik abban a pillanatban, amikor a hozzáférést a kérésedre megnyitom — ezért kell megkérdeznem, mit szeretnél.', 14)
        + bek('Elég egyetlen mondat válaszul:', 14)
        + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
          f'<tr><td style="padding:0 0 14px">'
          f'<p style="margin:0 0 6px;font:400 16px/1.7 {BETU};color:{TINTA}">'
          f'<strong>1.</strong> <em>„Kérem a hozzáférés azonnali megnyitását, és tudomásul veszem, hogy ezzel elveszítem a tizennégy napos elállási jogomat."</em></p>'
          f'<p style="margin:0;font:400 15px/1.7 {BETU};color:{HALVANY};padding-left:20px">Ekkor {mikor}.</p>'
          f'</td></tr>'
          f'<tr><td style="padding:0 0 10px">'
          f'<p style="margin:0 0 6px;font:400 16px/1.7 {BETU};color:{TINTA}"><strong>2.</strong> Nem írsz semmit.</p>'
          f'<p style="margin:0;font:400 15px/1.7 {BETU};color:{HALVANY};padding-left:20px">Ekkor a hozzáférést a tizennegyedik nap után nyitom meg, és addig bármikor elállhatsz egy e-maillel.</p>'
          f'</td></tr></table>'
        + bek('Nincs jó és rossz válasz, és nem veszem zokon egyiket sem. Csak tudnom kell, melyiket szeretnéd.', 8),
        ROZSA, SARGA)}

    <p align="center" style="margin:30px 0 26px;font:400 15px/1 {BETU};letter-spacing:.5em;color:{SARGA}">&#10086; &#10087; &#10086;</p>

    {bek('Ha bármi kérdésed van — akármilyen apróság —, írj nyugodtan erre a címre. Nem fogsz zavarni, és nincs rossz kérdés.')}
    {bek('Készülj nyugodtan. Keríts egy papírt és egy gyertyát, a többi majd jön magától.')}
    {bek('Szeretettel várlak,<br><strong>Farkas Csilla</strong>', 4)}

  </td></tr>

  <tr><td style="padding:22px 32px 30px;border-top:1px solid {VONAL}">
    <p style="margin:0;font:400 12px/1.9 {BETU};color:{HALVANY};text-align:center">
      <a href="https://ikana.hu/jog/aszf.html" style="color:{HALVANY}">Általános Szerződési Feltételek</a> &nbsp;·&nbsp;
      <a href="https://ikana.hu/jog/adatkezeles.html" style="color:{HALVANY}">Adatkezelési tájékoztató</a> &nbsp;·&nbsp;
      <a href="https://ikana.hu/jog/impresszum.html" style="color:{HALVANY}">Impresszum</a>
    </p>
    <p style="margin:12px 0 0;font:400 12px/1.8 {BETU};color:{HALVANY};text-align:center;opacity:.85">
      Farkas Csilla e.v. &nbsp;·&nbsp; ikana.hu &nbsp;·&nbsp; farkascsilla44@gmail.com
    </p>
  </td></tr>

</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table>
</body></html>
"""

for mod, nev in (("egyben", "visszaigazolas-egyben.html"), ("havonta", "visszaigazolas-havonta.html")):
    io.open(nev, "w", encoding="utf-8").write(level(mod))
    print(nev, "kesz")
