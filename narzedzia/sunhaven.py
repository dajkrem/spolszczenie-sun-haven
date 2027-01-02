#!/usr/bin/env python3
"""Narzędzia spolszczenia Sun Haven: eksport, kontrola i budowanie pliku gry.

Użycie (z katalogu głównego repozytorium):
  python narzedzia/sunhaven.py eksport  --gra "D:\\...\\Sun Haven"
  python narzedzia/sunhaven.py sprawdz [--gra "D:\\...\\Sun Haven"]
  python narzedzia/sunhaven.py buduj    --gra "D:\\...\\Sun Haven"
  python narzedzia/sunhaven.py postep   --gra "D:\\...\\Sun Haven"

Skrypt nigdy nie zapisuje niczego w folderze gry.
"""
import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TLUMACZENIE = REPO / "tlumaczenie"
PACZKI = Path("Sun Haven_Data/StreamingAssets/aa/StandaloneWindows64")
PLIK_EN = "otherassets_assets_english.bundle"
PLIK_PL = "otherassets_assets_polish.bundle"
PREFIKS = "Source_I2Languages_"

# Znaki, których nie ma czcionka gry (Gurajada-Regular).
BRAK_W_CZCIONCE = "„”–—…’‘“♥™\u00a0"

# Fragmenty, które gra podmienia lub interpretuje. Muszą przetrwać tłumaczenie.
ZNACZNIKI = re.compile(
    r"\[\]|</?(?:color|style|i|b|size|alpha|line-height|align|sprite|s|u|space|page|reward)\b[^>]*>"
    r"|</?(?:temp|perm|item|count)_?\w*>|<STALL>"
    r"|\{\w+\}|(?-i:\bXX\b|\bPPP\b|ITEM(?:\d|[ABC])|\bKEYBIND\b|\bUNLOCK\b)"
    r"|(?:1111|2222|3333|4444)|\n|\\n",
    re.IGNORECASE,
)

# Pary kluczy z zamienioną treścią w oryginale (#31). Polskie teksty stoją
# odwrotnie niż angielskie, więc znaczniki porównujemy z drugim kluczem pary.
ZAMIENIONE = {
    f"ChildrenWishing.{kto}.{a}": f"ChildrenWishing.{kto}.{b}"
    for kto in ("Elyssia", "Thorian") for a, b in ("YN", "NY")
}

# Gra pokazuje tu dosłowne "\n\n" z oryginału zamiast nowej linii (#31, A8).
# W polskim tekście zastępuje je spacja.
DOSLOWNE_N = {"Tooltips.Armor.Text", "Tooltips.FishingNet.Text", "Food.BuffDescription.02"}


# Gra justuje strony książek, więc długie polskie słowa rozjeżdżają się na
# szerokość linijki. Układ sprawdzony w grze (#65) dodaje do polskich stron
# tylko cztery rzeczy i tylko te przepuszcza kontrola:
STRONA = re.compile(r"(?:\.Page\d+|\.Book[A-C]?\d+|Page\d+)$")
UKLAD_STRONY = re.compile(
    r"\u00ad"                               # miękki łącznik w słowie
    r"|<space=0\.1em>(?= )"                 # odstęp, zawsze tuż przed spacją
    r"|\A</line-height>"                    # dalszy ciąg poprzedniej strony
    r"|(?:\n|<page>)<line-height=0>(?=\n?\Z)"  # przejście do następnej strony
)

# W oryginale znacznik nie jest domknięty: "<i>" zamiast "</i>" (#65).
NIEDOMKNIETE = {"Vaan.Book15"}


def bez_ukladu(klucz, pl):
    """Zdejmuje z polskiej strony książki dozwolone znaczniki układu."""
    if klucz in NIEDOMKNIETE:
        pl = re.sub(r"</i>(?=(?:(?:\n|<page>)<line-height=0>)?\Z)", "<i>", pl)
    return UKLAD_STRONY.sub("", pl) if STRONA.search(klucz) else pl


def znaczniki(tekst):
    # W kilku oryginałach brakuje ">" po "</color". Traktujemy je jak poprawne.
    tekst = re.sub(r"</color(?!>)", "</color>", tekst)
    return collections.Counter(z.lower() for z in ZNACZNIKI.findall(tekst))


def skrot(tekst):
    """Krótki skrót oryginału. Pozwala wykryć zmianę tekstu po aktualizacji gry."""
    return hashlib.sha256(tekst.encode("utf-8")).hexdigest()[:8]


def wczytaj_paczke(sciezka):
    try:
        import UnityPy
    except ImportError:
        sys.exit("Brak biblioteki UnityPy. Zainstaluj: pip install -r narzedzia/requirements.txt")
    if not sciezka.is_file():
        sys.exit(f"Nie znaleziono pliku: {sciezka}")
    return UnityPy.load(str(sciezka))


def zrodla(paczka):
    """Zwraca (nazwa grupy, obiekt, drzewo) dla każdej tabeli tekstów w paczce."""
    obiekty = {o.path_id: o for o in paczka.objects}
    for o in paczka.objects:
        if o.type.name != "MonoBehaviour":
            continue
        drzewo = o.read_typetree()
        if "mSource" not in drzewo:
            continue
        nazwa = obiekty[drzewo["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
        yield nazwa.removeprefix(PREFIKS), o, drzewo


def teksty(paczka):
    return {
        grupa: {t["Term"]: t["Languages"][0] for t in d["mSource"]["mTerms"] if t["TermType"] == 0}
        for grupa, _, d in zrodla(paczka)
    }


def wczytaj_tlumaczenie():
    """Scala wszystkie pliki JSON. Zwraca {klucz: (wpis, plik)} i listę błędów."""
    wynik, bledy = {}, []

    def bez_powtorzen(pary):
        d = {}
        for k, v in pary:
            if k in d:
                raise ValueError(f"powtórzony klucz {k}")
            d[k] = v
        return d

    for plik in sorted(TLUMACZENIE.rglob("*.json")):
        nazwa = plik.relative_to(REPO).as_posix()
        try:
            dane = json.loads(plik.read_text(encoding="utf-8"), object_pairs_hook=bez_powtorzen)
        except ValueError as e:
            bledy.append(f"{nazwa}: {e}")
            continue
        for klucz, wpis in dane.items():
            if not isinstance(wpis, dict) or set(wpis) != {"en", "pl"}:
                bledy.append(f"{nazwa}: {klucz}: wpis musi mieć dokładnie pola en i pl")
            elif klucz in wynik:
                bledy.append(f"{nazwa}: {klucz}: klucz jest już w {wynik[klucz][1]}")
            else:
                wynik[klucz] = (wpis, nazwa)
    return wynik, bledy


def sprawdz(tlum, en=None):
    bledy = []
    for klucz, (wpis, plik) in tlum.items():
        pl = wpis["pl"]
        zle = sorted({z for z in pl if z in BRAK_W_CZCIONCE})
        if zle:
            bledy.append(f"{plik}: {klucz}: znaki spoza czcionki gry: {' '.join(map(repr, zle))}")
        if not pl.strip():
            bledy.append(f"{plik}: {klucz}: puste tłumaczenie")
        if en is None:
            continue
        if klucz not in en:
            bledy.append(f"{plik}: {klucz}: nie ma takiego klucza w grze")
            continue
        if wpis["en"] != skrot(en[klucz]):
            bledy.append(f"{plik}: {klucz}: oryginał się zmienił, sprawdź tłumaczenie")
        a = znaczniki(en[ZAMIENIONE.get(klucz, klucz)])
        if klucz in DOSLOWNE_N:
            del a["\\n"]
        b = znaczniki(bez_ukladu(klucz, pl))
        if a != b:
            bledy.append(f"{plik}: {klucz}: znaczniki: brakuje {dict(a - b)}, nadmiar {dict(b - a)}")
    return bledy


def folder_wyjscia(gra, wyjscie):
    """Tworzy folder na wynik. Odmawia, gdy leży w folderze gry albo go zawiera."""
    cel, gra = wyjscie.resolve(), gra.resolve()
    if cel == gra or gra in cel.parents or cel in gra.parents:
        sys.exit(f"Folder na wynik nie może się nakładać z folderem gry: {cel}")
    wyjscie.mkdir(parents=True, exist_ok=True)


def plaski(grupy):
    return {k: v for g in grupy.values() for k, v in g.items()}


def cmd_eksport(a):
    en = teksty(wczytaj_paczke(a.gra / PACZKI / PLIK_EN))
    pl = plaski(teksty(wczytaj_paczke(a.gra / PACZKI / PLIK_PL)))
    nowe, _ = wczytaj_tlumaczenie()
    folder_wyjscia(a.gra, a.wyjscie)
    for grupa, wpisy in en.items():
        if not wpisy:
            continue
        with open(a.wyjscie / f"{grupa}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["klucz", "skrot_en", "angielski", "obecny_polski", "nowy_polski"])
            for k, v in wpisy.items():
                w.writerow([k, skrot(v), v, pl.get(k, ""), nowe[k][0]["pl"] if k in nowe else ""])
        print(f"{grupa}: {len(wpisy)} wpisów")
    print(f"Zapisano w {a.wyjscie}. To teksty gry: nie dodawaj ich do repozytorium.")


def cmd_sprawdz(a):
    tlum, bledy = wczytaj_tlumaczenie()
    en = plaski(teksty(wczytaj_paczke(a.gra / PACZKI / PLIK_EN))) if a.gra else None
    bledy += sprawdz(tlum, en)
    print("\n".join(bledy))
    print(f"Wpisy: {len(tlum)}, błędy: {len(bledy)}" + ("" if a.gra else " (bez porównania z grą)"))
    sys.exit(bool(bledy))


def cmd_buduj(a):
    tlum, bledy = wczytaj_tlumaczenie()
    en = plaski(teksty(wczytaj_paczke(a.gra / PACZKI / PLIK_EN)))
    bledy += sprawdz(tlum, en)
    if bledy:
        print("\n".join(bledy))
        sys.exit("Budowanie przerwane: popraw błędy.")
    paczka = wczytaj_paczke(a.gra / PACZKI / PLIK_PL)
    uzyte = set()
    for _, obiekt, drzewo in zrodla(paczka):
        zmiana = False
        for t in drzewo["mSource"]["mTerms"]:
            if t["Term"] in tlum and t["TermType"] == 0:
                t["Languages"][0] = tlum[t["Term"]][0]["pl"]
                uzyte.add(t["Term"])
                zmiana = True
        if zmiana:
            obiekt.save_typetree(drzewo)
    if len(uzyte) != len(tlum):
        sys.exit(f"Brak w polskiej paczce: {sorted(set(tlum) - uzyte)[:10]}")
    folder_wyjscia(a.gra, a.wyjscie)
    cel = a.wyjscie / PLIK_PL
    cel.write_bytes(paczka.file.save(packer="lz4"))
    print(f"Podmieniono {len(uzyte)} wpisów. Gotowy plik: {cel}")


def cmd_postep(a):
    tlum, _ = wczytaj_tlumaczenie()
    wszystkie = set()
    for grupa, wpisy in teksty(wczytaj_paczke(a.gra / PACZKI / PLIK_EN)).items():
        if wpisy:
            n = sum(k in tlum for k in wpisy)
            wszystkie |= set(wpisy)
            print(f"{grupa:12} {n:6} / {len(wpisy):6}  {100 * n / len(wpisy):5.1f}%")
    n = len(wszystkie & set(tlum))
    # Część kluczy powtarza się w kilku grupach, dlatego suma liczy unikalne.
    print(f"{'Unikalne':12} {n:6} / {len(wszystkie):6}  {100 * n / len(wszystkie):5.1f}%")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="polecenie", required=True)
    for nazwa, funkcja, wymaga_gry, wyjscie in (
        ("eksport", cmd_eksport, True, "exports"),
        ("sprawdz", cmd_sprawdz, False, None),
        ("buduj", cmd_buduj, True, "dist"),
        ("postep", cmd_postep, True, None),
    ):
        q = s.add_parser(nazwa)
        q.add_argument("--gra", type=Path, required=wymaga_gry, help="folder z Sun Haven.exe")
        if wyjscie:
            q.add_argument("--wyjscie", type=Path, default=REPO / wyjscie)
        q.set_defaults(funkcja=funkcja)
    a = p.parse_args()
    a.funkcja(a)


if __name__ == "__main__":
    main()
