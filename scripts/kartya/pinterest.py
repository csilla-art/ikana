#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pinterest-csomag: minden kartyahoz cim, leiras, alt-szoveg, link, tabla."""
import csv
import html
import io
import json
import os
import re

GYOKER = "/home/claude/ikana"
ALAP = "https://ikana.hu"
HIVAS = ("Az Öt irány felé fordulva: ötvenkét heti lecke, "
         "napfordulótól napfordulóig. Gyere a körbe: ikana.hu")

TABLA_IRAS = "Írások a női vonalról"
TABLA_MONDAT = "Mondatok"
TABLA_UNNEP = "Az évkör — nyolc ünnep"
TABLA_KOR = "Öt irány felé fordulva"


def tiszta(x):
    x = re.sub(r"<[^>]+>", " ", x or "")
    x = re.sub(r"\s+", " ", html.unescape(x)).strip()
    return re.sub(r"\s+([.,;:!?])", r"\1", x)


# --- 1. Iraskartyak: a cim kulcsszoval kezdodik, a leiras az iras sajat mondata
IRAS_CIM = {
    "majd-ha-lesz-idom": "Miért nincs soha időd magadra",
    "kikelet": "Kikelet — a magyar szó, amiben benne van egy égtáj",
    "jobb-anya": "Boszorkány — a szó, ami előtt más neve volt",
    "boldog": "A boldog szó jelentése a magyar nyelvben",
    "soos-peter": "A kisalföldi népmondák névtelen asszonyai",
    "ukapa-full": "Az ük szó jelentése és története",
    "lattad-szoltal": "Amikor szólsz, és utána te leszel a probléma",
    "ket-szo": "Asszony, szépasszony, boszorkány — mit jelentettek",
    "kerdes-1885": "Nagyboldogasszony — mit mondtak róla 1885-ben",
    "najduk": "Egy 1900-ban feljegyzett asszony, aki dobolt",
    "perekben-no": "A táltos a boszorkányperekben nő volt",
    "elso-szint": "Az első szint, amit mindenki átlép",
    "masodik-szint": "A második szint, ami működik — és ezért csapda",
    "szabadsag": "Mikor adod át a saját szabadságodat",
    "magam": "A magam szó jelentése: a testem",
    "magyarazod": "Hogyan mondj nemet indoklás nélkül",
    "villamharito": "A segítő szerep csapdája",
}

# --- 2. Tomeny kartyak: cim a mondat temajarol
TOMENY_CIM = {
    "ido-elveszik": "Az időt nem megtalálni kell",
    "feltetel": "A feltétel, ami évekig halasztja",
    "vihar": "Mások viharát nem kell elvinned",
    "villamharito": "A segítő szerep csapdája",
    "nev-nelkul": "A tudó asszonyok, akiknek nincs nevük",
    "nevere-nem": "Akire emlékszel, de a nevére nem",
    "indokolt-nem": "Az indokolt nem nem döntés",
    "test-veled": "A test nem szerszám, hanem lakhely",
    "rael-utolsonak": "A nő, aki ráér utolsónak",
    "bizol-a-szemedben": "Amikor már a saját szemednek sem hiszel",
    "allapotod": "Amikor a hangulatod valaki mástól függ",
    "masodik-mukodik": "Miért áll meg a legtöbb nő a második szinten",
    "test-otthon": "Az érzés nem tart meg, ha a test nincs otthon",
    "perekben": "Táltos a perekben, férfi a mondákban",
    "uk": "Az ük hatszáz éve nagyanyát jelent",
    "harom-eljaras": "Három szó, három eljárás, egy cél",
    "jobb-anya": "A jobb anyából lett a boszorkány",
    "doboló": "A nő, aki dobolt, és az anyja, aki tartotta a tüzet",
    "akadaly-datum": "Akadály vagy kifogás — hogyan dől el",
    "ami-otthon": "Ami otthon van, azzal kell kezdeni",
    "halasztas": "A halasztás, ami jól van öltözve",
    "egy-dolog-volt": "Amit a magyar szavak még őriznek",
    "nyelv-orzi": "A nyelv őrzi, amit az ember elfelejtett",
    "ige-irany": "Egy ige, egy irány, egy évszak",
    "magunkon": "Amikor már magunkon végezzük el",
    "aznap-kezdodik": "Aznap kezdődik, amikor előveszed",
    "anyanal-jobb": "A szó, ami azt jelentette: az anyánál is jobb",
}

MISZTIKUS_CIM = {
    "valtozas": "Téli napforduló — egy dolgot végigvinni",
    "szabaly": "Fény ünnepe — a szabály, aminek nincs gazdája",
    "nevezni": "A nevén nevezni valamit",
    "fa": "Tavaszi napéjegyenlőség — amit meg kell metszeni",
    "letetted": "Amit letettél, az hely, nem veszteség",
    "hely": "Helyet adni annak, ami jön",
    "szel": "Életfa ünnep — először a szélnek mondd ki",
    "kerdezni": "Amíg van kitől kérdezni",
    "telefon": "Egy telefon, hogy egy név ne vesszen el",
    "hatranezni": "Évente egyszer hátranézni",
    "meresed": "Ami először jut eszedbe, az a te mérésed",
    "elfujhatod": "A küszöb ünnepe — kimondani és elengedni",
    "bezarult": "Itt bezárult a kör",
    "nyolc-nap": "Nyolc ünnep egy évben — a magyar évkör",
}

TANFOLYAM_CIM = {
    "ot-irany": "Öt irány felé fordulva — ötvenkét heti lecke",
    "ket-kor": "Az év járása kint, a saját rended benned",
    "napkor-holdkor": "Napkör és holdkör — a két kör, ami együtt jár",
    "irany": "Miért kell irány a ritmushoz",
    "mi-van-soron": "A kör megmondja, mi van soron",
    "ritmus": "Egy ritmust nem kell megértened",
    "tartottak": "Az asszonyok tartották, de nem magyarázták",
    "nem-kell": "Nem kell mindig mindenre képesnek lenned",
    "tarto-szerep": "A tartó szerep nem alárendelt szerep",
    "ket-no": "Két nő, két szerep, egy munka",
    "birtokaban": "Az erődnek a birtokában lenni",
    "megdicser": "Amit nem csinálsz meg, azt senki nem dicséri meg",
    "mindent-megtesz": "Miért nem látod, mit szeretnél",
    "fogyo-hold": "A fogyó hold hete — az elengedés ideje",
    "dobot-melegitette": "A másik szerep a tűz körül",
    "tarto-volt": "A tartó szerep a női vonalban",
    "nelkuled": "Aki nélkül a másik nem tudta volna",
    "kilencedike": "Három nap a hónapban, ami csak a tiéd",
    "harom-nap": "Három kijelölt nap minden hónapban",
}


def mondatok(fajl):
    """A kartyaszkriptekbol kiszedi: azonosito -> (mondat, honnan)."""
    s = io.open(os.path.join("/tmp/kartya", fajl), encoding="utf-8").read()
    # csak a MONDATOK tomb, hogy a fuggvenytorzsek ne kerüljenek bele
    s = s.split("MONDATOK = [", 1)[1].split("\n]", 1)[0]
    ki = {}
    for azon, mondat, honnan, _kep in re.findall(
            r'\("([^"]+)", "(.*?)",\n\s*"(.*?)", (.*?)\),', s, flags=re.S):
        ki[azon] = (tiszta(mondat.replace("<br>", " ")), honnan)
    return ki


def main():
    cikkek = {a["id"]: a for a in json.load(open("/tmp/articles.json", encoding="utf-8"))}
    sorok = []

    # 1. iraskartyak
    for f in sorted(os.listdir("/tmp/kartya/ki-pin")):
        if not f.endswith(".jpg"):
            continue
        slug = f.rsplit("-", 1)[0]
        a = cikkek.get(slug)
        if not a:
            continue
        leir = tiszta(a.get("teaser") or a.get("sub"))
        valt = f.rsplit("-", 1)[1][0]
        # valtozatonkent mas cim, hogy ne legyen ket egyforma pin
        if valt == "1":
            cim = IRAS_CIM.get(slug, tiszta(a["title"]))
        elif valt == "2":
            cim = tiszta(a["title"])
        else:
            cim = tiszta(a.get("sub") or a.get("teaser")) or tiszta(a["title"])
        sorok.append({
            "Fájl": "ki-pin/" + f,
            "Tábla": TABLA_IRAS,
            "Pin címe": cim[:100],
            "Leírás": (leir + " " + HIVAS)[:480],
            "Alt-szöveg": "Ikana-kártya: " + tiszta(a["title"]),
            "Link": "%s/irasok/%s" % (ALAP, slug),
        })

    # 2. tomeny kartyak
    tm = mondatok("tomeny.py")
    for azon, (mondat, forras) in tm.items():
        sorok.append({
            "Fájl": "tomeny-pin/%s.jpg" % azon,
            "Tábla": TABLA_MONDAT,
            "Pin címe": TOMENY_CIM.get(azon, mondat)[:100],
            "Leírás": (mondat + " " + HIVAS)[:480],
            "Alt-szöveg": "Ikana-mondat sötétzöld kártyán: " + mondat,
            "Link": "%s/irasok/%s" % (ALAP, forras),
        })

    # 3. misztikus kartyak
    mk = mondatok("misztikus.py")
    for azon, (mondat, honnan) in mk.items():
        sorok.append({
            "Fájl": "misztikus-pin/%s.jpg" % azon,
            "Tábla": TABLA_UNNEP,
            "Pin címe": MISZTIKUS_CIM.get(azon, mondat)[:100],
            "Leírás": (mondat + " " + honnan + ". " + HIVAS)[:480],
            "Alt-szöveg": "Ikana-kártya az ünnepkörből: " + mondat,
            "Link": "%s/unnep/" % ALAP,
        })

    # 4. tanfolyam kartyak
    tk = mondatok("tanfolyam.py")
    for azon, (mondat, honnan) in tk.items():
        sorok.append({
            "Fájl": "tanfolyam-pin/%s.jpg" % azon,
            "Tábla": TABLA_KOR,
            "Pin címe": TANFOLYAM_CIM.get(azon, mondat)[:100],
            "Leírás": (mondat + " " + HIVAS)[:480],
            "Alt-szöveg": "Ikana-kártya a tanfolyamból: " + mondat,
            "Link": "%s/#tanfolyam" % ALAP,
        })

    sorok.insert(0, {
        "Fájl": "evkor-pin/nyolc-unnep.jpg",
        "Tábla": TABLA_UNNEP,
        "Pin címe": "A magyar évkör nyolc ünnepe — dátumokkal",
        "Leírás": ("A nyolc ünnep és a napjuk egy lapon: téli napforduló, Fény ünnepe, "
                   "tavaszi napéjegyenlőség, Életfa ünnep, Ispiláng, Ikana ünnepe, "
                   "őszi napéjegyenlőség, a küszöb ünnepe. Tedd el, egész évre szól. " + HIVAS),
        "Alt-szöveg": "Ikana-kártya: a magyar évkör nyolc ünnepe dátumokkal, holdas tóparti képen",
        "Link": "%s/unnep/" % ALAP,
    })

    # ket pin ne vigye ugyanazt a cimet
    latott = {}
    for sor in sorok:
        c = sor["Pin címe"]
        if c in latott:
            latott[c] += 1
            toldat = [" — a női vonalról", " — Ikana", " — írás"][min(latott[c] - 1, 2)]
            sor["Pin címe"] = (c + toldat)[:100]
        else:
            latott[c] = 1

    mezok = ["Fájl", "Tábla", "Pin címe", "Leírás", "Alt-szöveg", "Link"]
    with io.open("/tmp/ikana-pinterest.csv", "w", encoding="utf-8-sig", newline="") as f:
        iro = csv.DictWriter(f, fieldnames=mezok)
        iro.writeheader()
        iro.writerows(sorok)

    print("%d pin" % len(sorok))
    for t in (TABLA_IRAS, TABLA_MONDAT, TABLA_UNNEP, TABLA_KOR):
        print("  %-28s %d" % (t, sum(1 for s in sorok if s["Tábla"] == t)))


if __name__ == "__main__":
    main()
