import argparse
import json

from parse_auth import citeste_esecuri, pe_ip


def suspecti(counts, prag=10):
    if prag < 1:
        raise ValueError(
            f"prag invalid: {prag} (cel putin 1)"
        )

    return sorted(
        [(ip, n) for ip, n in counts.items() if n >= prag],
        key=lambda x: x[1],
        reverse=True
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "cale",
        nargs="?",
        default="start/auth.log"
    )

    parser.add_argument(
        "--prag",
        type=int,
        default=10
    )

    parser.add_argument(
        "--json",
        action="store_true"
    )

    args = parser.parse_args()

    try:
        esecuri = citeste_esecuri(args.cale)
        counts = pe_ip(esecuri)
        rezultate = suspecti(counts, args.prag)

        if args.json:
            raport = {
                "fisier": args.cale,
                "total_esecuri": len(esecuri),
                "prag": args.prag,
                "esecuri_per_ip": dict(counts),
                "suspecti": [
                    {
                        "ip": ip,
                        "incercari": n,
                        "status": "BRUTE FORCE"
                    }
                    for ip, n in rezultate
                ]
            }

            print(json.dumps(
                raport,
                indent=4,
                ensure_ascii=False
            ))

        else:
            print("Analiza detectie suspiciuni:", args.cale)
            print("Total incercari esuate:", len(esecuri))
            print("Incercari esuate per IP:")

            for ip, n in counts.most_common():
                print(ip, ":", n)

            print(f"\nSuspecti (prag {args.prag}):")

            if rezultate:
                for ip, n in rezultate:
                    print(f"{ip} ({n} incercari) BRUTE FORCE")
            else:
                print("Nu exista IP-uri suspecte")

    except ValueError as e:
        print("Eroare:", e)


if __name__ == "__main__":
    main()