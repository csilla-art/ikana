#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kilenc pin cikkenkent: kilenc kulon fotoval es kilenc kulon cimmel."""
import html
import json
import os
import re
import shutil

from playwright.sync_api import sync_playwright

GYOKER = "/home/claude/ikana"
KI = "/tmp/kartya/ki-kilences"
MUNKA = "/tmp/kartya"

# A 100 keples leirasbol szuletett uj fotok, cikkenkent, a leirasok sorrendjeben.
UJ = {
    "taltos-ma": ["kave-gyogyfuvekkel", "kez-koti-a-csokrot", "faluut-kutyaval",
                  "borszatyor-fuvekkel", "ures-szek-kenyer", "lovak-parolgo-reten"],
    "raolvasas-nyelvtana": ["konyokre-fuj", "tal-viz-morzsa", "kez-gyerek-feje",
                            "paras-ablak", "harom-csomo-piros-fonal", "sutogo-szaj"],
    "varazslas-szavai": ["negy-ko-tonkon", "nyitott-szotar", "fuvek-piros-fonallal",
                         "orso-gyapjuval", "gyertya-tukor", "porba-irt-szo"],
    "ukapa-full": ["fotoalbum", "kezzel-irt-nevek", "negy-koteny",
                   "ket-kez-olben", "rovatkas-palca", "kopott-sirko"],
    "ot-hagyomany": ["ot-agyagtal", "folyo-elagazas", "homok-egtajak", "ot-gyertya",
                     "utkereszt-legi", "ot-ko-gabona", "regi-terkep-kovekkel"],
    "fuzfa-odva": ["fuzfa-odva", "fagyokerek-vizben", "kod-a-reten",
                   "kilatas-a-faodubol", "gyerek-az-oreg-fanal"],
    "nem-betegseg": ["gyogyfu-tal-az-agynal", "vaszonkendo-a-talon", "tojas-pohar-vizben",
                     "kuszob-soval", "ures-bolcso-szalaggal", "kez-a-homlokon"],
    "bucsu": ["nyitott-fakapu", "szek-az-avarban", "osszekotott-batyu", "szekernyom-a-sarban",
              "gyertya-a-kuszobon", "ures-kabatakaszto", "levelkoteg-a-fiokban"],
    "tunet-valodi": ["ket-par-cipo", "varoterem-szeksora", "esos-ablak-belulrol",
                     "pohar-viz-oraval", "kezek-az-olben", "uvegek-a-polcon"],
    "jobb-anya": ["koteny-papuccsal", "babaasszony-kosara", "tuzhely-parazzsal",
                  "komozsar-toroval", "bolcsotakaro-himzessel"],
    "boldog": ["ko-a-reten-viraggal", "tenyer-gabonaval", "megteritett-ures-asztal",
               "napfeny-a-falon"],
}

# Kilenc kulon cim cikkenkent: kilenc kulon bejarat ugyanahhoz az irashoz.
CIMEK = {
    "taltos-ma": [
        "Ismerek valakit, aki táltos. Kávézunk.",
        "A nagyanyáink még láttak egyet",
        "Aki tud valamit, nem beszél róla",
        "Jégeső, aszály, vihar — valaki elvitte",
        "Nem haltak ki. Csak nem szólnak.",
        "Hol maradt meg a legtovább?",
        "Mi tűnt el, és mi az, ami nem tudott",
        "A táltos ma is ott van a faludban",
        "Minden forrás arról szól, aki nyilvános lett",
    ],
    "raolvasas-nyelvtana": [
        "Beütöd a könyököd, ráfújsz. Ez ráolvasás.",
        "A ráolvasásnak nyelvtana van",
        "Ahogyan — úgy. Ez az első forma.",
        "Amikor — akkor. Ez a második.",
        "Van egy harmadik is: a tagadás",
        "Ugyanez a mondat kétezer kilométerre",
        "Egyetlen mondaton válik el a kettő",
        "Három mondatforma, ezer éve",
        "Minden nap kimondod, és nem tudsz róla",
    ],
    "varazslas-szavai": [
        "Négy szót használsz. Mind varázslás volt.",
        "A báj eredetileg kötelet jelentett",
        "A bűbáj kétszer ugyanaz a szó",
        "Az ige legősibb jelentése: varázsszó",
        "Igéz: szóval megkötni valakit",
        "Az ígér azt jelentette, hogy ráolvas",
        "A varázslás szavai a konyhába költöztek",
        "Ma is kimondod. Csak nem tudod, mit.",
        "Négy szó, ami túlélte a tiltást",
    ],
    "ukapa-full": [
        "Az ük hatszáz éve nagyanyát jelentett",
        "1395-ben az ük még nagyanya volt",
        "Férfira csak kétszáz éve mondjuk",
        "Egy szó, ami kitágult, és elcsúszott",
        "Ükapa vagy ükanya — melyik volt előbb?",
        "A szó, amivel az ősödet nevezed",
        "Hatszáz év egy szó életében",
        "Innen jön ennek az oldalnak a neve",
        "Mit jelentett, mielőtt ezt jelentette?",
    ],
    "ot-hagyomany": [
        "Öt hagyomány ugyanott vágja ketté az embert",
        "Öt hagyomány, egyetlen egyezés",
        "Ugyanaz a vágás, nagyon messziről",
        "És a jin meg a jang. Ugyanott.",
        "Miben ért egyet öt hagyomány?",
        "Hol kezdődik köztük a hit?",
        "Egy magyar, aki Indián át jutott oda",
        "Egyformán kezdik. Aztán ötfelé mennek.",
        "A mondat, amitől más lesz az egész",
    ],
    "fuzfa-odva": [
        "Egy fűzfa odvában jött rá a látomás",
        "Giczi János és a fűzfa odva",
        "Látta a háborút, mielőtt eljött",
        "Egy fa a föld szélén",
        "Én is ültem benne",
        "Amiről a könyv egy szót sem ír",
        "Aki ismeri a Hanyt, nem csodálkozik",
        "A családban tudják. A könyvben nincs.",
        "Egynapos kirándulás a Hanyba",
    ],
    "nem-betegseg": [
        "Tíz dolog, amit rontásnak hívtak",
        "Ha együtt olvasod, a stresszre ismersz",
        "Először azt nézték, mi történt veled",
        "Nem a tünetet nézték meg először",
        "A rontás tíz fajtája",
        "A szívre igazuk volt. A rákra nem.",
        "Amit ma stressznek hívunk",
        "Kik voltak a rábaközi tudók?",
        "A tíz végén ott egy összegzés",
    ],
    "bucsu": [
        "Amit nem zártál le, az nyitva van",
        "A búcsú először engedélyt jelentett",
        "Mielőtt szomorú lett",
        "Öt évszám, és látszik, merre ment",
        "Ugyanabból a tőből három szó",
        "Amiről a szótár hallgat",
        "A búcsú nem a szomorúságról szólt",
        "Elbúcsúzni annyi volt: engedélyt kérni",
        "Egy szó, ami közben megfordult",
    ],
    "tunet-valodi": [
        "Két lány, akiknek semmi nem használt",
        "Két évig mankóval járt. Aztán eldobta.",
        "Miért hatott, csalás nélkül?",
        "Ennek ma neve van",
        "Mit csinált a patonai tudós?",
        "Miért számít, hogy ki mondja ki",
        "Az orvost ez nem váltja ki",
        "Rángott a keze. Semmi nem segített.",
        "Két lány a Kisalföldön",
    ],
    "jobb-anya": [
        "A jobb anyából lett a boszorkány",
        "Egy szó útja 1562-től 1791-ig",
        "Senki nem döntött róla. Mégis megtörtént.",
        "Ami közben a nőkkel történt",
        "Évszámokkal végig követhető",
        "A bábát hívták jobb anyának",
        "Amit ma mondunk magunkra",
        "Hogy lett a segítőből boszorkány?",
        "Egy szó, amit elvettek a nőktől",
    ],
    "boldog": [
        "Negyven évig azt hittem: jókedvű",
        "Mondd ki, mielőtt továbbolvasod",
        "A boldog nem azt jelenti, amit hiszel",
        "Az első repedés",
        "A legrégebbi alak",
        "És a tő, ami alatta van",
        "Itt a szótár is megáll",
        "Évente néhány százszor kimondod",
        "És akkor mi ez a név?",
    ],
}


def tiszta(x):
    x = re.sub(r"<[^>]+>", " ", x or "")
    return re.sub(r"\s+", " ", html.unescape(x)).strip()


def alcimek(a):
    sor = []
    for forras in (a.get("sub"), a.get("teaser")):
        s = tiszta(forras)
        if s and s not in sor:
            sor.append(s)
    for p in re.findall(r"<p>(.*?)</p>", a["body"], flags=re.S):
        s = tiszta(p)
        if 40 <= len(s) <= 95 and s not in sor and not s.endswith(":"):
            sor.append(s)
        if len(sor) >= 4:
            break
    return sor or [tiszta(a["title"])]


def kepek(a):
    sajat = [k for k in dict.fromkeys(
        re.findall(r'<img[^>]+src="(img/[^"]+\.jpg)"', a["body"]))
        if os.path.exists(os.path.join(GYOKER, k))]
    uj = ["img/keptar/%s.jpg" % n for n in UJ.get(a["id"], [])]
    hianyzo = [k for k in uj if not os.path.exists(os.path.join(GYOKER, k))]
    if hianyzo:
        print("  ! hianyzo kep:", a["id"], hianyzo)
    return sajat + [k for k in uj if k not in hianyzo]


def main():
    cikkek = {a["id"]: a for a in json.load(open("/tmp/articles.json", encoding="utf-8"))}
    shutil.rmtree(KI, ignore_errors=True)
    os.makedirs(KI, exist_ok=True)

    munka = []
    for cid, cimsor in CIMEK.items():
        a = cikkek[cid]
        ks = kepek(a)
        alc = alcimek(a)
        if len(ks) != len(cimsor):
            print("  ! %s: %d kep, %d cim" % (cid, len(ks), len(cimsor)))
        for i, (kep, cim) in enumerate(zip(ks, cimsor)):
            cel = os.path.join(MUNKA, "k9_%s_%d.jpg" % (cid, i + 1))
            shutil.copy(os.path.join(GYOKER, kep), cel)
            munka.append({
                "fajl": os.path.basename(cel),
                "cimke": tiszta(a["tag"]) or "Ikana",
                "cim": cim,
                "alcim": alc[i % len(alc)],
                "ki": os.path.join(KI, "%s-%d.jpg" % (cid, i + 1)),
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

    from PIL import Image
    for m in munka:
        p = m["ki"].replace(".jpg", ".png")
        Image.open(p).convert("RGB").save(m["ki"], "JPEG", quality=88,
                                          optimize=True, progressive=True)
        os.remove(p)

    print("%d pin kesz, %d irashoz" % (len(munka), len(CIMEK)))


if __name__ == "__main__":
    main()
