#!/usr/bin/env python3
"""Składa paczkę ZIP dla graczy do wydania na GitHubie.

Użycie (z katalogu głównego repozytorium, na dowolnym systemie, wymaga pip i sieci):
  python narzedzia/wydanie/zbuduj.py 1.0

Paczka zawiera tłumaczenie, skrypty, instalator oraz Pythona z bibliotekami dla
Windows. Nie ma w niej plików gry: buduje je instalator na komputerze gracza.
Wynik: dist/spolszczenie-sun-haven-<wersja>.zip
"""
import hashlib
import io
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

TU = Path(__file__).resolve().parent
REPO = TU.parent.parent
# Oficjalna paczka Pythona od python.org, publikowana w NuGet.
PYTHON = "https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg"
PYTHON_SHA256 = "0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8"
ZBEDNE = re.compile(r"(include|libs|Scripts)/|Lib/(test|idlelib|tkinter|turtledemo|ensurepip|venv|lib2to3|"
                    r"pydoc_data|site-packages)/|DLLs/(tcl|tk|_tkinter|_test|_ctypes_test)|.*(\.pdb|\.pyc)$")
BIBLIOTEKI_C = ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll")
SKRYPTY = ("sunhaven.py", "kod_gry.py", "sceny.py", "uklad_ksiazek.py", "wydanie/instalator.py")


def python():
    with urllib.request.urlopen(PYTHON) as o:
        dane = o.read()
    if hashlib.sha256(dane).hexdigest() != PYTHON_SHA256:
        sys.exit("Pobrany Python ma inną sumę SHA-256, niż powinien.")
    with zipfile.ZipFile(io.BytesIO(dane)) as z:
        for n in z.namelist():
            w = n.removeprefix("tools/")
            if w != n and not n.endswith("/") and not ZBEDNE.match(w):
                yield w, z.read(n)


def biblioteki():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "-m", "pip", "download", "-q", "-d", t, "--no-deps", "--require-hashes",
                        "--only-binary=:all:", "--platform", "win_amd64", "--python-version", "3.12",
                        "--implementation", "cp", "-r", str(TU / "biblioteki.txt")], check=True)
        for p in sorted(Path(t).glob("*.whl")):
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if p.name.startswith("msvc_runtime"):
                        # Biblioteki C++ Microsoftu potrzebne UnityPy. Nie każdy gracz ma je w systemie.
                        if "/Scripts/" in n and n.rsplit("/", 1)[1] in BIBLIOTEKI_C:
                            yield n.rsplit("/", 1)[1], z.read(n)
                    elif not n.endswith("/"):
                        yield f"Lib/site-packages/{n}", z.read(n)


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"\d+(\.\d+)+", sys.argv[1]):
        sys.exit(__doc__)
    wersja = sys.argv[1]
    subprocess.run([sys.executable, str(REPO / "narzedzia/sunhaven.py"), "sprawdz"], check=True)
    pliki = {f"pliki/python/{n}": d for zrodlo in (python(), biblioteki()) for n, d in zrodlo}
    for folder in ("tlumaczenie", "kod", "sceny"):
        for p in sorted((REPO / folder).rglob("*.json")):
            pliki[f"pliki/{p.relative_to(REPO).as_posix()}"] = p.read_bytes()
    for s in SKRYPTY:
        pliki[f"pliki/narzedzia/{s}"] = (REPO / "narzedzia" / s).read_bytes()

    def windows(nazwa, kodowanie, **pola):
        tekst = (TU / nazwa).read_text(encoding="utf-8")
        for k, v in pola.items():
            tekst = tekst.replace(f"@{k}@", v)
        return tekst.replace("\n", "\r\n").encode(kodowanie)

    pliki["CZYTAJ.txt"] = windows("CZYTAJ.txt", "utf-8-sig", WERSJA=wersja)
    pliki["Zainstaluj spolszczenie.cmd"] = windows("start.cmd", "ascii", POLECENIE="zainstaluj")
    pliki["Odinstaluj spolszczenie.cmd"] = windows("start.cmd", "ascii", POLECENIE="odinstaluj")

    nazwa = f"spolszczenie-sun-haven-{wersja}"
    cel = REPO / "dist" / f"{nazwa}.zip"
    cel.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(cel, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n, d in sorted(pliki.items()):
            z.writestr(zipfile.ZipInfo(f"{nazwa}/{n}", (2027, 1, 1, 0, 0, 0)), d, zipfile.ZIP_DEFLATED)
    print(f"Gotowa paczka: {cel} ({cel.stat().st_size / 1e6:.0f} MB, {len(pliki)} plików)")
    print(f"SHA-256: {hashlib.sha256(cel.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
