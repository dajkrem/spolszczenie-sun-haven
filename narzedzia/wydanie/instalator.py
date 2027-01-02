#!/usr/bin/env python3
"""Instalator dla graczy: buduje spolszczenie z plików gry gracza i wgrywa je do gry.

Gracz uruchamia go plikiem "Zainstaluj spolszczenie.cmd" z paczki wydania:
  python instalator.py zainstaluj [--gra "D:\\...\\Sun Haven"]
  python instalator.py odinstaluj [--gra "D:\\...\\Sun Haven"]

Przed podmianą oryginały trafiają do folderu KOPIA w folderze gry. Plik stan.json
pamięta sumy SHA-256 oryginału i naszej wersji, dlatego instalację można przerwać,
powtórzyć albo cofnąć, a pliki zmienione później przez aktualizację gry zostają.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
ROBOCZY = REPO / "robocze"
KOPIA = "Spolszczenie - kopia oryginalnych plikow"
STAN = "stan.json"
APPID = "1432860"
DANE = Path("Sun Haven_Data")
AA = DANE / "StreamingAssets/aa"
# Kod gry jest pierwszy, bo ten skrypt od razu rozpoznaje pliki już podmienione.
KROKI = [
    ("kod_gry.py", "Teksty z kodu gry"),
    ("sunhaven.py", "Dialogi, zadania, przedmioty i interfejs"),
    ("sceny.py", "Napisy ze scen i przedmiotów"),
]
POTRZEBNE_MIEJSCE = 2 * 1024 ** 3
SPRAWDZ_PLIKI = ("W Steam kliknij grę prawym przyciskiem: Właściwości > Zainstalowane pliki > "
                 "Zweryfikuj spójność plików gry. Potem uruchom instalator jeszcze raz.")


class Blad(Exception):
    """Problem, który pokazujemy graczowi bez śladu stosu."""


def suma(plik):
    with open(plik, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def czy_gra(folder):
    return (folder / DANE / "data.unity3d").is_file() and (folder / DANE / "Managed/SunHaven.Core.dll").is_file()


def foldery_steam():
    try:
        import winreg
    except ImportError:
        return
    for galaz, klucz, nazwa in (
        (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
    ):
        try:
            with winreg.OpenKey(galaz, klucz) as k:
                yield Path(winreg.QueryValueEx(k, nazwa)[0])
        except OSError:
            pass


def znajdz_gre(foldery):
    """Szuka gry we wszystkich bibliotekach Steam."""
    for steam in foldery:
        biblioteki = [steam]
        spis = steam / "steamapps/libraryfolders.vdf"
        if spis.is_file():
            tekst = spis.read_text(encoding="utf-8", errors="replace")
            biblioteki += [Path(p.replace("\\\\", "\\")) for p in re.findall(r'"path"\s+"([^"]+)"', tekst)]
        for b in biblioteki:
            nazwa = "Sun Haven"
            opis = b / f"steamapps/appmanifest_{APPID}.acf"
            if opis.is_file():
                m = re.search(r'"installdir"\s+"([^"]+)"', opis.read_text(encoding="utf-8", errors="replace"))
                nazwa = m.group(1) if m else nazwa
            if czy_gra(b / "steamapps/common" / nazwa):
                return b / "steamapps/common" / nazwa
    return None


def wybierz_gre(podana):
    if podana:
        if not czy_gra(podana):
            raise Blad(f"W tym folderze nie ma gry Sun Haven: {podana}")
        return podana.resolve()
    gra = znajdz_gre(foldery_steam())
    while not gra:
        print("Nie udało się samodzielnie znaleźć gry.")
        print("W Steam kliknij ją prawym przyciskiem: Zarządzaj > Przeglądaj pliki lokalne.")
        odp = input("Skopiuj ścieżkę tego folderu, wklej ją tutaj i naciśnij Enter: ").strip().strip('"')
        if odp and czy_gra(Path(odp)):
            gra = Path(odp)
        else:
            print("W tym folderze nie ma gry Sun Haven.\n")
    return gra.resolve()


def sprawdz_dostep(gra):
    if os.name == "nt":
        wynik = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Sun Haven.exe", "/NH"],
                               capture_output=True, text=True, errors="replace").stdout
        if "Sun Haven.exe" in (wynik or ""):
            raise Blad("Gra jest uruchomiona. Zamknij ją i spróbuj jeszcze raz.")
    try:
        with open(gra / DANE / "Managed/SunHaven.Core.dll", "r+b"):
            pass
        proba = gra / "spolszczenie-proba.tmp"
        proba.write_bytes(b"")
        proba.unlink()
    except OSError as e:
        raise Blad("Nie można zapisywać w folderze gry. Zamknij grę, a jeśli to nie pomoże, kliknij plik .cmd "
                   f"prawym przyciskiem i wybierz „Uruchom jako administrator”.\n({e})")


def skopiuj(zrodlo, cel):
    """Cel pojawia się dopiero po skopiowaniu całości, więc przerwanie go nie uszkodzi."""
    cel.parent.mkdir(parents=True, exist_ok=True)
    tmp = cel.with_name(cel.name + ".spolszczenie-tmp")
    try:
        shutil.copyfile(zrodlo, tmp)
        os.replace(tmp, cel)
    finally:
        tmp.unlink(missing_ok=True)


def wczytaj_stan(gra):
    plik = gra / KOPIA / STAN
    if not plik.is_file():
        return None
    try:
        return json.loads(plik.read_text(encoding="utf-8"))["pliki"]
    except (ValueError, KeyError):
        raise Blad(f"Plik {plik} jest uszkodzony. {SPRAWDZ_PLIKI}")


def przywroc(gra):
    """Przywraca oryginały. Zwraca liczbę przywróconych i zmienionych w międzyczasie przez grę albo None."""
    stan = wczytaj_stan(gra)
    if stan is None:
        return None
    do_zmiany, inne = [], 0
    for nazwa, s in stan.items():
        plik, kopia = gra / nazwa, gra / KOPIA / nazwa
        teraz = suma(plik) if plik.is_file() else None
        if teraz == s["nasz"]:
            if not kopia.is_file() or suma(kopia) != s["oryginal"]:
                raise Blad(f"Brakuje kopii oryginału: {nazwa}. {SPRAWDZ_PLIKI}")
            do_zmiany.append((kopia, plik))
        elif teraz != s["oryginal"]:
            inne += 1  # nowa wersja z aktualizacji gry: zostaje
    for kopia, plik in do_zmiany:
        skopiuj(kopia, plik)
    # Usuwamy tylko to, co sami zapisaliśmy, a na końcu puste foldery.
    for nazwa in stan:
        (gra / KOPIA / nazwa).unlink(missing_ok=True)
    (gra / KOPIA / STAN).unlink()
    for folder, _, _ in os.walk(gra / KOPIA, topdown=False):
        try:
            os.rmdir(folder)
        except OSError:
            pass
    return len(do_zmiany), inne


def buduj(gra, dist, dziennik):
    print("Przygotowywanie polskich plików. Całość trwa zwykle około 5 minut.")
    with open(dziennik, "w", encoding="utf-8") as log:
        for nr, (skrypt, opis) in enumerate(KROKI, 1):
            print(f"[{nr}/{len(KROKI)}] {opis}")
            log.write(f"== {skrypt}\n")
            log.flush()
            start = time.monotonic()
            p = subprocess.Popen(
                [sys.executable, "-E", "-s", "-X", "utf8", str(REPO / "narzedzia" / skrypt),
                 "buduj", "--gra", str(gra), "--wyjscie", str(dist)],
                stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=REPO)
            try:
                while p.poll() is None:
                    time.sleep(0.5)
                    print(f"\r      {int(time.monotonic() - start)} s", end="", flush=True)
            except BaseException:
                p.kill()
                raise
            print("\r      gotowe    " if p.returncode == 0 else "\r      błąd      ")
            if p.returncode:
                powod = dziennik.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-1]
                raise Blad(
                    "Nie udało się przygotować spolszczenia z plików Twojej gry. Niczego w niej nie podmieniono.\n"
                    f"Powód: {powod}\n\n"
                    f"1. {SPRAWDZ_PLIKI}\n"
                    "2. Jeśli to nie pomoże, gra ma pewnie nowszą wersję niż spolszczenie. Sprawdź, czy jest nowe "
                    "wydanie:\n   https://github.com/dajkrem/spolszczenie-sun-haven/releases\n"
                    f"3. Możesz też zgłosić błąd i dołączyć plik {dziennik}")


def lista_plikow(dist):
    """Zwraca {ścieżka w folderze gry: zbudowany plik}."""
    pliki = {
        (AA / "StandaloneWindows64/otherassets_assets_polish.bundle").as_posix():
            dist / "otherassets_assets_polish.bundle",
        (DANE / "Managed/SunHaven.Core.dll").as_posix(): dist / "SunHaven.Core.dll",
        (DANE / "data.unity3d").as_posix(): dist / "data.unity3d",
    }
    for p in sorted((dist / "aa").rglob("*.bundle")):
        nazwa = (AA / p.relative_to(dist / "aa")).as_posix()
        if nazwa in pliki:
            raise Blad(f"Dwa skrypty zbudowały ten sam plik: {nazwa}")
        pliki[nazwa] = p
    return pliki


def wgraj(gra, pliki):
    stan = {n: {"oryginal": suma(gra / n), "nasz": suma(p)} for n, p in pliki.items()}
    kopia = gra / KOPIA
    kopia.mkdir(exist_ok=True)
    # Najpierw stan, potem kopie, na końcu podmiana: po przerwaniu zawsze wiadomo, co cofnąć.
    tmp = kopia / (STAN + ".tmp")
    tmp.write_text(json.dumps({"pliki": stan}, indent=1), encoding="utf-8")
    os.replace(tmp, kopia / STAN)
    for n in pliki:
        skopiuj(gra / n, kopia / n)
    for n, p in pliki.items():
        skopiuj(p, gra / n)
    zle = [n for n, s in stan.items() if suma(gra / n) != s["nasz"] or suma(kopia / n) != s["oryginal"]]
    if zle:
        raise Blad(f"Te pliki nie zapisały się poprawnie: {', '.join(zle[:5])}. "
                   "Uruchom „Odinstaluj spolszczenie”, a potem zainstaluj je jeszcze raz.")


def zainstaluj(gra):
    if ROBOCZY.is_relative_to(gra):
        raise Blad("Folder ze spolszczeniem leży w folderze gry. Przenieś go w inne miejsce, np. na pulpit.")
    for miejsce in {gra.anchor: gra, REPO.anchor: REPO}.values():
        if shutil.disk_usage(miejsce).free < POTRZEBNE_MIEJSCE:
            raise Blad(f"Za mało miejsca na dysku {miejsce.anchor} Potrzeba około 2 GB.")
    if przywroc(gra):
        print("Poprzednia wersja spolszczenia została zdjęta.\n")
    shutil.rmtree(ROBOCZY, ignore_errors=True)
    dist = ROBOCZY / "dist"
    dist.mkdir(parents=True)
    buduj(gra, dist, ROBOCZY / "dziennik.txt")
    print("Wgrywanie do gry i kopia oryginalnych plików...")
    pliki = lista_plikow(dist)
    wgraj(gra, pliki)
    shutil.rmtree(dist, ignore_errors=True)
    print(f"\nGotowe! Podmieniono {len(pliki)} plików.")
    print("Uruchom grę i w ustawieniach wybierz język polski. Miłej gry!")


def odinstaluj(gra):
    wynik = przywroc(gra)
    if wynik is None:
        print("W tej grze nie ma spolszczenia wgranego tym instalatorem. Nic nie zmieniono.")
        return
    print(f"Gotowe! Przywrócono oryginalne pliki ({wynik[0]}).")
    if wynik[1]:
        print(f"Pliki zmienione w międzyczasie przez aktualizację gry zostały bez zmian ({wynik[1]}).")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("polecenie", choices=("zainstaluj", "odinstaluj"))
    p.add_argument("--gra", type=Path, help="folder z Sun Haven.exe, domyślnie szukany w Steam")
    a = p.parse_args()
    gra = wybierz_gre(a.gra)
    print(f"Folder gry: {gra}\n")
    sprawdz_dostep(gra)
    (zainstaluj if a.polecenie == "zainstaluj" else odinstaluj)(gra)


if __name__ == "__main__":
    try:
        main()
    except Blad as e:
        sys.exit(f"\nNie udało się.\n{e}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nPrzerwano. Aby cofnąć zmiany, uruchom „Odinstaluj spolszczenie”.")
    except OSError as e:
        sys.exit(f"\nNie udało się zapisać albo odczytać pliku: {e}\n"
                 "Zamknij grę i Steam, a potem spróbuj jeszcze raz.")
