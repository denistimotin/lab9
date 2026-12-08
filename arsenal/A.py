import base64
import hashlib
import re
import json
import argparse

from pathlib import Path
from urllib.parse import unquote_to_bytes


def citibil(date):
    return all(32 <= b <= 126 or b in (9, 10, 13) for b in date)


def detectare(text):
    if re.search(r"%[0-9a-fA-F]{2}", text):
        return "URL encoding"

    if len(text) >= 2 and len(text) % 2 == 0:
        if re.fullmatch(r"[0-9a-fA-F]+", text):
            return "HEX"

    if len(text) >= 4 and len(text) % 4 == 0:
        try:
            date = base64.b64decode(text, validate=True)

            if base64.b64encode(date).decode() == text:
                return "Base64"

        except ValueError:
            pass

    return "necunoscut"


def desfa(text):
    tip = detectare(text)

    if tip == "URL encoding":
        return tip, unquote_to_bytes(text)

    if tip == "HEX":
        return tip, bytes.fromhex(text)

    if tip == "Base64":
        return tip, base64.b64decode(text)

    return tip, text.encode("utf-8")


def decodare_straturi(text, maxim=20):
    rezultat = text

    for pas in range(1, maxim + 1):
        if rezultat.startswith("FLAG{"):
            break

        tip, date = desfa(rezultat)

        if tip == "necunoscut":
            break

        print("Pasul", pas, "- Strat:", tip, "- Rezultat:", date)

        try:
            urmator = date.decode("utf-8")
        except UnicodeDecodeError:
            return date.hex()

        if urmator == rezultat:
            break

        rezultat = urmator

    print("Mesaj final:", rezultat)

    return rezultat


def spargere_xor(fisier):
    date = Path(fisier).read_bytes()

    for k in range(256):
        clar = bytes(b ^ k for b in date)

        if citibil(clar) and b"FLAG{" in clar:
            mesaj = clar.decode()

            print("Cheie:", k)
            print("Mesaj:", mesaj)

            return {
                "cheie": k,
                "mesaj": mesaj
            }

    print("Mesajul nu a fost gasit")
    return None


def detectare_hash(hash_text):
    if not re.fullmatch(r"[0-9a-fA-F]+", hash_text):
        return "necunoscut"

    algoritmi = {
        32: "md5",
        40: "sha1",
        64: "sha256",
        128: "sha512"
    }

    return algoritmi.get(len(hash_text), "necunoscut")


def verifica_hash(hash_text, wordlist):
    algoritm = detectare_hash(hash_text)

    print("Lungimea hash-ului:", len(hash_text))
    print("Algoritm identificat:", algoritm.upper())

    if algoritm == "necunoscut":
        return None

    with open(wordlist, encoding="utf-8") as f:
        for linie in f:
            cuvant = linie.rstrip("\r\n")

            rezultat = hashlib.new(
                algoritm,
                cuvant.encode()
            ).hexdigest()

            if rezultat.lower() == hash_text.lower():
                print("Cuvant gasit:", cuvant)
                return cuvant

    print("Cuvantul nu a fost gasit")
    return None


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "text",
        nargs="?",
        default="U2FsdXQ="
    )

    parser.add_argument("--json", default="rezultate.json")

    args = parser.parse_args()

    rezultate = {}

    print("\n--- A1: Octeti ---")

    text = "Salut"
    octeti = text.encode("utf-8")

    print("Octeti:", octeti)
    print("Primul octet:", octeti[0])
    print("Hex:", octeti.hex())
    print("Refacut:", bytes.fromhex(octeti.hex()))

    print("\n--- A2: Recunoasterea codarii ---")

    exemple = [
        "%2Fetc%2Fpasswd",
        "48656c6c6f",
        "U2FsdXQ=",
        "text simplu"
    ]

    for exemplu in exemple:
        print(detectare(exemplu))

    print("\n--- A3: Decodarea mesajelor ---")

    print(desfa("U2FsdXQ="))
    print(desfa("48656c6c6f"))
    print(desfa("%2Fetc%2Fpasswd"))

    tip, date = desfa(args.text)

    rezultate["codare"] = tip
    rezultate["mesaj"] = date.decode(
        "utf-8",
        errors="replace"
    )

    print("\n--- A4: Decodarea straturilor multiple ---")

    mesaj = b"FLAG{straturi_de_encoding}"

    strat1 = base64.b64encode(mesaj)
    strat2 = strat1.hex().encode()
    strat3 = base64.b64encode(strat2).decode()

    rezultate["straturi"] = decodare_straturi(strat3)

    print("\n--- A5: Spargerea XOR ---")

    if Path("xor.bin").exists():
        rezultate["xor"] = spargere_xor("xor.bin")
    else:
        print("Fisierul xor.bin lipseste")

    print("\n--- A6: Verificarea unui hash prin dictionar ---")

    hash_text = "5f4dcc3b5aa765d61d8327deb882cf99"

    if Path("wordlist.txt").exists():
        rezultate["hash"] = verifica_hash(
            hash_text,
            "wordlist.txt"
        )
    else:
        print("Fisierul wordlist.txt lipseste")

    print("\n--- A7: Export JSON si testare ---")

    assert desfa("U2FsdXQ=") == ("Base64", b"Salut")

    print("Testul Base64 a trecut!")

    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(
            rezultate,
            f,
            ensure_ascii=False,
            indent=4
        )

    print("Rezultatele au fost salvate in", args.json)


if __name__ == "__main__":
    main()