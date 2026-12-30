#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Minden Ikana-irasnak sajat statikus lapot general: irasok/<id>/index.html

Miert kell: a Facebook es a Google nem futtat JavaScriptet, ezert a megosztott
link eddig mindig a fooldal cimet, szoveget es kepet mutatta. Ez a szkript
ugyanazt a lapot irja ki, csak a fejlec megosztasi cimkeit cseréli ki az
adott irasra.

Hasznalat:
    node scripts/irasok-kigyujt.js     # /tmp/articles.json
    python3 scripts/irasok.py
"""
import html
import io
import json
import os
import re
import sys

GYOKER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADAT = "/tmp/articles.json"


def tiszta(x):
    """HTML-cimkek nelkuli, egysoros szoveg."""
    x = re.sub(r"<[^>]+>", " ", x or "")
    x = html.unescape(x)
    x = x.replace(" ", " ")
    return re.sub(r"\s+", " ", x).strip()


def alap_url(index):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', index)
    if not m:
        sys.exit("Nincs canonical a fooldalon.")
    return m.group(1).rstrip("/")


def csere(fej, minta, uj):
    """Egyetlen fejlec-cimkét cserel. Ha nincs talalat, hibat dob."""
    uj_fej, db = re.subn(minta, lambda m: uj, fej, count=1)
    if db != 1:
        sys.exit("Nem talaltam a fejlecben: %s" % minta)
    return uj_fej


# Keresoben megjeleno cim. Az oldalon latszo cim NEM valtozik.
# Csak azoknal van bejegyzes, ahol valodi keresett kifejezes van.
# Keresoben megjeleno leiras (csak a <meta name="description">).
# A megosztashoz hasznalt og:/twitter: leiras marad a szerzoi fulszoveg.
SEO_LEIRAS = {
 "voynich-irat":        "Mi van a Voynich-kéziratban? Növények, holdak, zöld medencék és arcos gyökerek, tizenkilenc eredeti lappal. Mi biztos, mi sejtés, és ki mit olvasott bele.",
 "farado":              "December 21-én 8 óra 26 perc a nappal Budapesten, nyáron 15 óra 58. Hét döntés, ami sosem kerül teendőlistára, és mégis elfogy tőle az erőd.",
 "bucsu":               "A búcsú szó engedélyt jelentett, mielőtt szomorúságot kezdett jelenteni. Ótörök jövevényszó, öt jelentés 1372-től 1803-ig, az ÚESz adataival.",
 "ot-hagyomany":        "Rábaközi szusz és isz, kínai hun és po, Steiner három része, Kaczvinszky hat rétege, Hamvas négy éberségfoka. Mind ugyanott vágja ketté az embert.",
 "ciklus-hold":         "A Science Advances 2021-es kutatása szerint a huszonhét napnál hosszabb ciklusok időnként együtt futnak a holdéval. A mesterséges fény gyengíti.",
 "ukapa-full":          "Ükapa, szépapa, dédapa: mit jelentenek pontosan, és milyen sorrendben követik egymást. Az ük szó hatszáz éve nagyanyát jelentett.",
 "boldog":              "A boldog szó jelentése és eredete: mit takart, mielőtt jókedvűt kezdett jelenteni. Szótári adatokkal, évszámmal.",
 "kikelet":             "A kikelet jelentése és eredete: a tavasz régi neve ugyanabból a tőből van, mint a kelet égtáj. Első írásos adata 1559-ből.",
 "jobb-anya":           "A boszorkány szó eredete: hogyan lett a jobb anyából boszorkány a perek nyelvében. 1562-től 1791-ig, forrásokkal.",
 "ket-szo":             "Asszony, szépasszony, boszorkány: honnan jön a három szó, és miért csak az egyiket írták ránk kívülről.",
 "raolvasas-nyelvtana": "A ráolvasás jelentése és nyelvtana: hogyan épülnek fel a magyar ráolvasások, és miért nem állnak meg a nyelvhatáron.",
 "perekben-no":         "Táltos nők a boszorkányperekben: a vádlottak közt nő, a mondákban férfi. Mit mutat erről a peranyag.",
 "rasdi":               "Rasdi, az egyetlen pogány varázslónő, akinek neve van a magyar krónikákban: 1061-ben éheztették halálra, és a neve is tévedés lehet.",
 "najduk":              "Egy táltos nő, aki dobolt: 1900-ban feljegyzett asszony, saját sátorral, havi három tánccal. Amit a gyűjtő leírt róla.",
 "soos-peter":          "A magyar táltosok neve fennmaradt, a boszorkányoké nem. Mit árul el ez a kisalföldi néprajzi gyűjtésekről.",
 "negy-falu":           "Magyar táltosok és tudók a Rábaközben: nem egy ember volt, hanem egy kör, négy faluban. Megnevezett adatközlőkkel.",
 "kerdes-1885":         "Ki a Nagyboldogasszony? 1885-ben megkérdezték a szegedi falvakban, és a választ máig nem tudjuk. És hogy miért éppen kedd.",
 "nem-betegseg":        "Népi gyógyítás a Rábaközben: a tudó nem a betegséget nézte először. Mit csinált helyette, a néprajzi gyűjtés szerint.",
 "haromszor":           "A patonai tudós három története: miért kellett visszamenni a rábaközi gyógyítóhoz, és melyik szabályt tartotta be mindig.",
 "a-szabaly":           "Rontás, kötés, szerelmi mágia: megkérték, hogy szedjen szét két házasságot. És a szabály, ami ezt tiltja.",
 "tunet-valodi":        "Minden lelet negatív, mégis fáj: mit tudunk ma a funkcionális zavarokról, és mit csinált ilyenkor a falusi tudó.",
 "ikerorveny":          "Kármán-örvénysor: miért nem rajz az örvény, hanem egyenlet. A Strouhal-szám egyszerűen elmagyarázva.",
 "magam":               "Magam, mag, test: a szó eredete, és miért a testedet mondod ki, amikor azt mondod, hogy magam.",
 "buun":                "Büün és a bűn szó eredete: a bűn ismeretlen eredetű, és ott áll az első magyar mondatainkban. 1092-ben törvény tiltotta a forrásnál való áldozást.",
 "varazslas-szavai":    "A bűbáj jelentése: a bű varázslatot, a báj köteléket jelentett, az ige legősibb értelme varázsszó. Négy szó, amit ma is használsz.",
 "januar":              "Téli napforduló 2026: december 21., 21:50. Miért nem januárban kezdődik az éved, és miért Luca napján volt régen a napforduló.",
 "taltos-ma":              "A táltos és a tudó nem ugyanaz. Mi szűnt meg a kettő közül, és mi az, ami el sem tudott tűnni — forrásokkal, 1620-tól 1993-ig.",
 "a-jo-koz":               "Egy rábaközi földműves egy mondatban megfogalmazta azt, amihez száz évvel később száznegyvennyolc vizsgálat kellett (Holt-Lunstad, 2010).",
 "fuzfa-odva":             "A könyv ennyit őriz Giczi Jánosról: aszkéta volt, bogaras, és kidobták a kéziratával együtt. A családi emlékezet többet tud róla.",
 "negy-jegy":              "A kezelést négy jegy szerint osztották, és a növény csak az egyik volt. Rábaközi és mecséri adatok 1776-tól a 20. századig.",
 "giczi-konyve":           "Egy barbacsi földműves leírta, amit tudott. A kéziratot kidobták, a mondatait viszont megjegyezték. Adatok a 20. század elejéről.",
 "majd-ha-lesz-idom":      "Amit évek óta el akarsz kezdeni, nem időhiány miatt áll. Egy feltételről szól, ami elé beáll. Tizenhárom év a mosogatónál.",
 "lattad-szoltal":         "Ami a szólás után jön: öt perc múlva már a hangnemedről beszélnek, nem a dologról. Arról, amire senki nem készít fel.",
 "elso-szint":             "A háromnapos állapot egy jó tanfolyam után, és hogy miért párolog el szerda délutánra. Az első lépcső, amit majdnem mindenki kihagy.",
 "masodik-szint":          "Belépsz a szobába, és egy perc alatt más lesz a levegő. Ez igaz — és pont ezért áll meg itt a legtöbb nő.",
 "szabadsag":              "Egy háromszavas üzenet elviszi az estét, egy kedves mondattól szárnyalsz. Mind a kettő ugyanaz a dolog, és a kulcs belül van.",
 "magyarazod":             "Amíg magyarázod, addig tárgyalsz: a három mondat magyarázat három fogást ad a másiknak. Nem gyöngeség — eljárási hiba.",
 "villamharito":           "Téged hívnak elsőként, mindenkiről mindent tudsz, a sajátodat meg elhallgatod. A segítő szerepről, ami tényleg jó — és ezért nehéz letenni.",
}

SEO_CIM = {
 "voynich-irat":        "Voynich-kézirat: a füvek, a hold és a zöld medencék könyve",
 "farado":              "Téli fáradtság: miért vagy fáradt decemberben",
 "bucsu":               "Búcsú szó jelentése és eredete",
 "ot-hagyomany":        "Test, lélek, szellem öt hagyományban",
 "ciklus-hold":         "Női ciklus és a hold: mit mond a kutatás",
 "januar":              "Téli napforduló 2026: mikor van, és miért nem január",
 "varazslas-szavai":   "Bűbáj jelentése és a varázslás magyar szavai",
 "buun":                "Büün: a bűn szó, amit a szótár nem tud megfejteni",
 "ukapa-full":          "Ükapa jelentése, és mi jön a dédapa után",
 "boldog":              "Boldog szó jelentése és eredete",
 "kikelet":             "Kikelet jelentése — honnan jön a szó",
 "jobb-anya":           "A boszorkány szó eredete: a jobb anyából lett",
 "ket-szo":             "Asszony, szépasszony, boszorkány — a szavak eredete",
 "raolvasas-nyelvtana": "Ráolvasás: jelentése, nyelvtana, magyar szövegek",
 "perekben-no":         "Táltos nők: a perekben nő, a mondákban férfi",
 "rasdi":               "Rasdi, az első megnevezett magyar varázslónő — és a halála",
 "najduk":              "Táltos nő, aki dobolt — egy 1900-as feljegyzés",
 "soos-peter":          "Magyar táltosok neve — és a névtelen boszorkányok",
 "negy-falu":           "Magyar táltosok és tudók a Rábaközben",
 "kerdes-1885":         "Ki a Nagyboldogasszony? Egy 1885-ös kérdés",
 "nem-betegseg":        "Népi gyógyítás a Rábaközben — nem a betegséget nézték",
 "haromszor":           "A patonai tudós: három történet egy rábaközi gyógyítóról",
 "a-szabaly":           "Rontás és szerelmi mágia — a szabály, ami tiltja",
 "tunet-valodi":        "Minden lelet negatív, mégis fáj — a tünet valódi",
 "ikerorveny":          "Kármán-örvénysor — az örvény, ami egyenlet",
 "magam":               "Magam, mag, test — egy szó eredete",
 "taltos-ma":              "Táltos és tudó: mi a különbség a kettő között",
 "a-jo-koz":               "A jó köz: amit a közösség tesz az emberrel",
 "fuzfa-odva":             "Giczi János és a fűzfa odva — amit a könyv nem ír",
 "negy-jegy":              "Népi gyógyítás: miért nem elég a gyógynövény",
 "giczi-konyve":           "A kézirat, amit senki nem kért el",
 "majd-ha-lesz-idom":      "„Majd ha lesz időm” — a mondat, ami nem az időről szól",
 "lattad-szoltal":         "Szóltál, és utána te lettél a probléma",
 "elso-szint":             "Miért múlik el a tanfolyam utáni lelkesedés",
 "masodik-szint":          "Amikor a hangulatod átragad az egész házra",
 "szabadsag":              "Amikor más hangulata viszi el a napodat",
 "magyarazod":             "Hogyan mondj nemet indoklás nélkül",
 "villamharito":           "A villámhárító szerep: akit mindig elsőként hívnak",
}

def lap(index, a, alap):
    cim = tiszta(a["title"])
    leir = tiszta(a.get("teaser") or a.get("sub") or "")
    url = "%s/irasok/%s/" % (alap, a["id"])
    kep = "%s/img/og/%s.jpg" % (alap, a["id"])

    # kepalairas a borito alt-jebol, hogy a megosztasnak is legyen leirasa
    m = re.search(r'<img[^>]+alt="([^"]*)"', a.get("body") or "")
    kep_alt = tiszta(m.group(1)) if m else cim

    e = html.escape
    vag = index.find("</head>")
    fej, torzs = index[:vag], index[vag:]

    keresocim = SEO_CIM.get(a["id"], cim)
    fej = csere(fej, r"<title>.*?</title>", "<title>%s — Ikana</title>" % e(keresocim))
    keresoleiras = SEO_LEIRAS.get(a["id"], leir)
    fej = csere(fej, r'<meta name="description" content="[^"]*">',
                '<meta name="description" content="%s">' % e(keresoleiras))
    fej = csere(fej, r'<link rel="canonical" href="[^"]*">',
                '<link rel="canonical" href="%s">' % e(url))
    fej = csere(fej, r'<meta property="og:type" content="[^"]*">',
                '<meta property="og:type" content="article">')
    fej = csere(fej, r'<meta property="og:url" content="[^"]*">',
                '<meta property="og:url" content="%s">' % e(url))
    fej = csere(fej, r'<meta property="og:title" content="[^"]*">',
                '<meta property="og:title" content="%s">' % e(cim))
    fej = csere(fej, r'<meta property="og:description" content="[^"]*">',
                '<meta property="og:description" content="%s">' % e(leir))
    fej = csere(fej, r'<meta property="og:image" content="[^"]*">',
                '<meta property="og:image" content="%s">' % e(kep))
    fej = csere(fej, r'<meta property="og:image:alt" content="[^"]*">',
                '<meta property="og:image:alt" content="%s">' % e(kep_alt))

    for nev, ertek in (("twitter:title", cim), ("twitter:description", leir),
                       ("twitter:image", kep)):
        minta = r'<meta name="%s" content="[^"]*">' % nev
        if re.search(minta, fej):
            fej = csere(fej, minta, '<meta name="%s" content="%s">' % (nev, e(ertek)))
        else:
            fej += '\n<meta name="%s" content="%s">' % (nev, e(ertek))

    return fej + torzs


# --- A tanfolyamnak sajat lapja: ikana.hu/tanfolyam/ ---
# Ugyanaz a lap, ugyanazzal a szoveggel; csak a fejlec cimkei masok,
# es betoltes utan egyenesen a tanfolyam-szakaszra nyit.
TANF_CIM = u"Öt irány felé fordulva — 52 heti lecke nőknek"
TANF_LEIRAS = (u"Ötvenkét heti lecke napfordulótól napfordulóig, nyolc ünnep, "
               u"7×7 rítus a Fonóban. Bármikor bekapcsolódhatsz. "
               u"Minden tétel mellett kötet, évszám, oldalszám.")
TANF_OG_CIM = u"Öt irány felé fordulva"
TANF_OG_LEIR = u"Két kör fut egyszerre. Az egyik kint, a másik benned."

TANF_GORGETO = u"""<script>
/* A /tanfolyam/ lap egyenesen a tanfolyam-szakaszra nyit. */
(function(){
  function oda(){
    if (!/\\/tanfolyam\\/?$/.test(location.pathname)) return;
    var el = document.getElementById("tanfolyam");
    if (el) el.scrollIntoView();
  }
  if (document.readyState === "complete") { oda(); }
  else { window.addEventListener("load", oda); }
})();
</script>
</body>"""


# A /tanfolyam/ lapon tobb all, mint a fooldalon: mit ad, es mi lesz,
# ha vegigmesz rajta. A rendszer vaza szandekosan nincs benne.
TANF_HORGONY = u'    <div class="vegen">\n      <p class="blokk-cim">Mit tudsz a végén</p>'

TANF_BOVITES = u"""    <div class="vegen">
      <p class="blokk-cim">Mi lesz, ha végigmész rajta</p>
      <p>Volt már olyan éved, ami elment melletted? Hogy decemberben visszanézel, és nem tudod megmondani, mi történt? Hogy tudod, mit kellene, és mégsem arra megy el a napod?</p>
      <p>Nem fogsz mást csinálni, mint eddig. Ugyanúgy dolgozol, ugyanúgy főzöl, ugyanúgy viszed a gyereket. A különbség annyi, hogy a hét elején ott lesz egy mondat arról, mi az az egy dolog, amire abban a hétben figyelsz, és a hét végén tudni fogod, megcsináltad-e.</p>
      <p>Öt perc, azzal, ami már a házban van.</p>
      <p>A nyolc ünnep pedig megfog. Nem ünneplés: nyolc pont az évben, ahol megállsz, és megkérdezed magadtól azt, amit egyébként nem szoktál.</p>
      <p>És mivel minden lecke mellett ott áll, honnan való, végig a magadé marad a döntés, mit kezdesz vele.</p>
    </div>
"""

TANF_ZAR_HORGONY = (u'<p class="v-zar">Egy mondatban: <strong>hogy tudd, mennyi erőd van, '
                    u'és használd is.</strong></p>')
TANF_ZAR = (u'<p class="v-zar">Megtanulsz az örvény közepén állni. '
            u'Ott mindig csend van, és onnantól minden melletted sodródik.</p>')


def tanfolyam_lap(index, alap):
    url = "%s/tanfolyam/" % alap
    e = html.escape
    vag = index.find("</head>")
    fej, torzs = index[:vag], index[vag:]

    fej = csere(fej, r"<title>.*?</title>",
                "<title>%s — Ikana</title>" % e(TANF_CIM))
    fej = csere(fej, r'<meta name="description" content="[^"]*">',
                '<meta name="description" content="%s">' % e(TANF_LEIRAS))
    fej = csere(fej, r'<link rel="canonical" href="[^"]*">',
                '<link rel="canonical" href="%s">' % e(url))
    fej = csere(fej, r'<meta property="og:url" content="[^"]*">',
                '<meta property="og:url" content="%s">' % e(url))
    fej = csere(fej, r'<meta property="og:title" content="[^"]*">',
                '<meta property="og:title" content="%s">' % e(TANF_OG_CIM))
    fej = csere(fej, r'<meta property="og:description" content="[^"]*">',
                '<meta property="og:description" content="%s">' % e(TANF_OG_LEIR))
    for nev, ertek in (("twitter:title", TANF_OG_CIM),
                       ("twitter:description", TANF_OG_LEIR)):
        minta = r'<meta name="%s" content="[^"]*">' % nev
        if re.search(minta, fej):
            fej = csere(fej, minta,
                        '<meta name="%s" content="%s">' % (nev, e(ertek)))

    lap_szoveg = fej + torzs

    if TANF_HORGONY not in lap_szoveg:
        sys.exit("Nem talalom a 'Mit tudsz a vegen' blokkot.")
    lap_szoveg = lap_szoveg.replace(TANF_HORGONY, TANF_BOVITES + TANF_HORGONY, 1)

    if TANF_ZAR_HORGONY not in lap_szoveg:
        sys.exit("Nem talalom a tanfolyam zaromondatat.")
    lap_szoveg = lap_szoveg.replace(TANF_ZAR_HORGONY, TANF_ZAR_HORGONY + "\n      " + TANF_ZAR, 1)

    if lap_szoveg.count("</body>") != 1:
        sys.exit("A tanfolyam-lapon %d darab </body> van." % lap_szoveg.count("</body>"))
    return lap_szoveg.replace("</body>", TANF_GORGETO, 1)


def main():
    if not os.path.exists(ADAT):
        sys.exit("Eloszor: node scripts/irasok-kigyujt.js")
    cikkek = json.load(io.open(ADAT, encoding="utf-8"))
    index = io.open(os.path.join(GYOKER, "index.html"), encoding="utf-8").read()
    alap = alap_url(index)

    kesz = 0
    for a in cikkek:
        konyvtar = os.path.join(GYOKER, "irasok", a["id"])
        os.makedirs(konyvtar, exist_ok=True)
        io.open(os.path.join(konyvtar, "index.html"), "w", encoding="utf-8").write(
            lap(index, a, alap))
        kesz += 1

    tk = os.path.join(GYOKER, "tanfolyam")
    os.makedirs(tk, exist_ok=True)
    io.open(os.path.join(tk, "index.html"), "w", encoding="utf-8").write(
        tanfolyam_lap(index, alap))

    print("%d iraslap kesz + tanfolyam lap (%s)" % (kesz, alap))


if __name__ == "__main__":
    main()
