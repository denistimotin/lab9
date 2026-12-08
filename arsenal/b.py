import re

from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


def semnatura(fisier):
    with open(fisier, "rb") as f:
        date = f.read(16)

    print("Semnatura HEX:", date.hex())

    if date.startswith(b"\xff\xd8\xff"):
        return "JPEG"

    if date.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"

    if date.startswith(b"PK\x03\x04"):
        return "ZIP"

    if date.startswith(b"%PDF"):
        return "PDF"

    return "Necunoscut"


def strings(fisier, lungime=4):
    date = Path(fisier).read_bytes()

    model = rb"[\x20-\x7e]{" + str(lungime).encode() + rb",}"

    rezultate = re.findall(model, date)

    return [
        rezultat.decode("ascii")
        for rezultat in rezultate
    ]


def coordonate(valori, directie):
    grade = float(valori[0])
    minute = float(valori[1])
    secunde = float(valori[2])

    rezultat = grade + minute / 60 + secunde / 3600

    if directie in ("S", "W"):
        rezultat = -rezultat

    return rezultat


def analiza_exif(fisier):
    with Image.open(fisier) as img:
        exif = img.getexif()

        if not exif:
            print("Imaginea nu contine date EXIF")
            return

        for id, valoare in exif.items():
            print(TAGS.get(id, id), ":", valoare)

        gps = exif.get_ifd(34853)

        if not gps:
            print("Imaginea nu contine date GPS")
            return

        print("Date GPS:")

        for id, valoare in gps.items():
            print(GPSTAGS.get(id, id), ":", valoare)

        if all(k in gps for k in (1, 2, 3, 4)):
            latitudine = coordonate(gps[2], gps[1])
            longitudine = coordonate(gps[4], gps[3])

            print("Latitudine:", latitudine)
            print("Longitudine:", longitudine)


def extrage_zip(fisier, destinatie="extras.zip"):
    date = Path(fisier).read_bytes()

    pozitie = date.find(b"PK\x03\x04")

    if pozitie == -1:
        print("Semnatura ZIP nu a fost gasita")
        return False

    print("ZIP gasit la pozitia:", pozitie)

    Path(destinatie).write_bytes(date[pozitie:])

    print("Arhiva extrasa:", destinatie)

    return True


def ascunde_mesaj(imagine, rezultat, mesaj):
    with Image.open(imagine) as sursa:
        img = sursa.convert("RGB")

    canale = bytearray(img.tobytes())

    mesaj_bytes = mesaj.encode("utf-8") + b"\x00"

    biti = "".join(
        format(octet, "08b")
        for octet in mesaj_bytes
    )

    if len(biti) > len(canale):
        print("Mesajul este prea mare")
        return False

    for i, bit in enumerate(biti):
        canale[i] = (canale[i] & ~1) | int(bit)

    stego = Image.frombytes(
        "RGB",
        img.size,
        bytes(canale)
    )

    stego.save(rezultat, format="PNG")

    print("Mesaj ascuns:", mesaj)
    print("Imaginea", rezultat, "a fost creata cu succes")

    return True


def extrage_mesaj(imagine):
    with Image.open(imagine) as sursa:
        img = sursa.convert("RGB")

    canale = img.tobytes()

    rezultat = bytearray()
    valoare = 0
    numar_biti = 0

    for canal in canale:
        bit = canal & 1

        valoare = (valoare << 1) | bit
        numar_biti += 1

        if numar_biti == 8:
            if valoare == 0:
                mesaj = rezultat.decode(
                    "utf-8",
                    errors="replace"
                )

                print("Mesaj extras:", mesaj)

                return mesaj

            rezultat.append(valoare)

            valoare = 0
            numar_biti = 0

    print("Terminatorul mesajului nu a fost gasit")

    return None


def main():
    print("\n--- B1: Semnaturile fisierelor ---")

    for fisier in ["image.jpg", "image.png"]:
        if Path(fisier).exists():
            print(fisier, ":", semnatura(fisier))
        else:
            print("Fisierul", fisier, "lipseste")

    print("\n--- B2: Extragerea secventelor ASCII ---")

    if Path("sample.bin").exists():
        rezultate = strings("sample.bin")

        for rezultat in rezultate:
            print(rezultat)
    else:
        print("Fisierul sample.bin lipseste")

    print("\n--- B3: Analiza EXIF si GPS ---")

    if Path("image.jpg").exists():
        analiza_exif("image.jpg")
    else:
        print("Fisierul image.jpg lipseste")

    print("\n--- B4: File carving ---")

    if Path("hidden.jpg").exists():
        extrage_zip("hidden.jpg")
    else:
        print("Fisierul hidden.jpg lipseste")

    print("\n--- B5: Ascunderea unui mesaj prin LSB ---")

    if Path("image.png").exists():
        ascunde_mesaj(
            "image.png",
            "stego.png",
            "FLAG{ascuns_in_pixeli}"
        )
    else:
        print("Fisierul image.png lipseste")

    print("\n--- B6: Extragerea mesajului LSB ---")

    if Path("stego.png").exists():
        extrage_mesaj("stego.png")
    else:
        print("Fisierul stego.png lipseste")


if __name__ == "__main__":
    main()
