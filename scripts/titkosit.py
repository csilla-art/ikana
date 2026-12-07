#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ikana — lecketitkosító.

Fog egy HTML-darabot, és jelszóval titkosítja úgy, hogy a böngésző
a saját beépített kriptográfiájával (Web Crypto) vissza tudja fejteni.
Nem kell hozzá se szerver, se külső könyvtár.

    python3 titkosit.py lecke.html "a jelszó" > lecke.json

A kimenet egy JSON, ami bemegy a honlapba. Aki nem tudja a jelszót,
annak a forrásban is csak értelmetlen karakterek állnak.
"""

import base64
import hashlib
import unicodedata
import json
import os
import sys

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ISMETLES = 600_000          # PBKDF2-kör; lassú szándékosan, hogy ne lehessen próbálgatni
SO_HOSSZ = 16
IV_HOSSZ = 12


def egysegesit(jelszo: str) -> str:
    """Ekezet es kis-nagybetu ne szamitson: aki telefonrol ir, ne akadjon el."""
    bontva = unicodedata.normalize("NFD", jelszo)
    ekezet_nelkul = "".join(c for c in bontva if not unicodedata.combining(c))
    return ekezet_nelkul.lower().strip()


def titkosit(szoveg: str, jelszo: str) -> dict:
    so = os.urandom(SO_HOSSZ)
    iv = os.urandom(IV_HOSSZ)
    kulcs = hashlib.pbkdf2_hmac("sha256", egysegesit(jelszo).encode("utf-8"), so, ISMETLES, 32)
    titok = AESGCM(kulcs).encrypt(iv, szoveg.encode("utf-8"), None)
    return {
        "v": 1,
        "so": base64.b64encode(so).decode(),
        "iv": base64.b64encode(iv).decode(),
        "adat": base64.b64encode(titok).decode(),
        "ism": ISMETLES,
    }


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("használat: titkosit.py <fájl> <jelszó>")
    with open(sys.argv[1], encoding="utf-8") as f:
        szoveg = f.read()
    print(json.dumps(titkosit(szoveg, sys.argv[2]), ensure_ascii=False))


if __name__ == "__main__":
    main()
