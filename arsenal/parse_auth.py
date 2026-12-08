import re
import argparse

from collections import Counter

TIPAR = re.compile(
    r"Failed password for (?:invalid user )?(\S+) from (\S+) port"
)


def esec(linie):
    m = TIPAR.search(linie)

    if m is None:
        return None

    return m.group(1), m.group(2)


def citeste_esecuri(cale):
    esecuri = []

    try:
        with open(cale, "r", encoding="utf-8") as f:
            for linie in f:
                rezultat = esec(linie)

                if rezultat is not None:
                    esecuri.append(rezultat)

    except FileNotFoundError:
        print("Fisierul nu exista:", cale)

    return esecuri


def pe_ip(esecuri):
    return Counter(ip for user, ip in esecuri)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "cale",
        nargs="?",
        default="start/auth.log"
    )

    args = parser.parse_args()

    esecuri = citeste_esecuri(args.cale)
    counts = pe_ip(esecuri)

    print("Analiza jurnal:", args.cale)
    print("Total incercari esuate:", len(esecuri))
    print("Numar incercari esuate per IP:")

    for ip, n in counts.most_common():
        print(ip, ":", n)


if __name__ == "__main__":
    main()