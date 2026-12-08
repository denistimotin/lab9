from httptools import PATHS, report


def main():
    rezultate = []

    for path in PATHS:
        r = report(path)
        r["path"] = path
        rezultate.append(r)

    reusite = [r for r in rezultate if r["status"] == 200]
    reusite.sort(key=lambda r: r["seconds"], reverse=True)

    for r in reusite:
        print(f"{r['path']} -> {r['status']}, {r['seconds']:.2f} secunde")

    esuate = len(rezultate) - len(reusite)
    print(f"Reușite: {len(reusite)} | Eșuate: {esuate}")


if __name__ == "__main__":
    main()
