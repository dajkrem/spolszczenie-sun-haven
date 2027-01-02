#!/usr/bin/env python3
"""Podmiana angielskich napisów zapisanych w scenach (data.unity3d) i paczkach gry.

Użycie (z katalogu głównego repozytorium):
  python narzedzia/sceny.py sprawdz [--gra "D:\\...\\Sun Haven"]
  python narzedzia/sceny.py buduj    --gra "D:\\...\\Sun Haven"

Polskie teksty są w sceny/teksty.json: {"Klasa": {"pole": {skrót oryginału: wpis}}}.
Wpis to {"pl": "tekst"} albo {"klucz": "Klucz"}, gdy oryginał jest taki sam jak
pod kluczem z folderu tlumaczenie/. Pole może mieć dopisek:
  "pole^"       tylko początek tekstu, do pierwszego ": " albo końca linii,
  "pole$"       tylko ostatnia linia tekstu,
  "pole>inne"   pole zostaje bez zmian (jest nazwą techniczną), a tekst trafia do
                pola "inne". Wpis {"id": "Klucz"} wstawia tam sam klucz gry,
  "pole@nazwa"  tylko w obiekcie sceny o tej nazwie albo leżącym wprost w takim
                obiekcie (np. litery dni tygodnia).
Poza tekstami skrypt włącza jedną rzecz w czcionce (CZCIONKA), bo bez niej na ekranie
"Zmień sterowanie" zamiast polskich liter są kwadraciki.
Klasa "Texture2D" to napisy na obrazkach przycisków: {"nazwa obrazka": {skrót pikseli: wpis}}.
Litery rysuje napis_na_obrazku, dostępne są tylko te z LITERY. Spacja dzieli napis na dwie linie.
Książkom (Wish.Book, Wish.BookShelf) skrypt sam nadaje układ jak uklad_ksiazek.py.

Skrypt czyta pliki gry i zapisuje wynik w dist/: data.unity3d i folder aa ze zmienionymi
paczkami (*.bundle, m.in. przedmioty stawiane na farmie). Niczego nie zmienia w folderze gry.
Wynik buduj zawsze z oryginalnych plików, także paczek.
"""
import argparse
import bisect
import hashlib
import io
import json
import re
import struct
import sys
from pathlib import Path

from sunhaven import BRAK_W_CZCIONCE, REPO, folder_wyjscia, skrot, wczytaj_tlumaczenie, znaczniki

TEKSTY = REPO / "sceny" / "teksty.json"
PLIK = Path("Sun Haven_Data/data.unity3d")
MANAGED = Path("Sun Haven_Data/Managed")
PACZKI = Path("Sun Haven_Data/StreamingAssets/aa")
KSIAZKI = {("Wish.Book", "text"), ("Wish.BookShelf", "page[].text")}
SKRYPTY = "globalgamemanagers.assets"
BLOK = 0x20000
# Zapasowa czcionka ma zapełniony obrazek z literami. To pozwala grze dodać następny.
CZCIONKA = "TMPro.TMP_FontAsset", "LiberationSans SDF - Fallback", "m_IsMultiAtlasTexturesEnabled"
# Przyciski w oknach skrzyń: trzy kadry 30x29 obok siebie, napis ma litery wysokie na 5 pikseli.
OBRAZEK = "Texture2D"
KADR, RAMKA = (30, 29), (4, 17, 26, 24)
LITERY = {
    "A": ("###", "#.#", "###", "#.#", "#.#"),
    "E": ("###", "#..", "##.", "#..", "###"),
    "I": ("#", "#", "#", "#", "#"),
    "K": ("#.#", "#.#", "##.", "#.#", "#.#"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#"),
    "O": ("###", "#.#", "#.#", "#.#", "###"),
    "S": ("####", "#...", "####", "...#", "####"),
    "T": ("###", ".#.", ".#.", ".#.", ".#."),
    "W": ("#.#.#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "Z": ("####", "...#", ".##.", "#...", "####"),
    ".": (".", ".", ".", ".", "#"),
}
WYKONAWCA = {}


class Blad(Exception):
    """Problem, przy którym trzeba przerwać. Wyjątek przechodzi też z procesów puli."""


def wczytaj_teksty():
    """Zwraca {klasa: {pole: {skrót: (rodzaj, tekst)}}} i listę błędów."""
    tlum, bledy = wczytaj_tlumaczenie()
    wynik = {}
    for klasa, pola in json.loads(TEKSTY.read_text(encoding="utf-8")).items():
        for pole, wpisy in pola.items():
            cel = wynik.setdefault(klasa, {})[pole] = {}
            for en, wpis in wpisy.items():
                gdzie = f"{klasa}.{pole}: {en}"
                rodzaj = next(iter(wpis), None)
                if len(wpis) != 1 or rodzaj not in ("pl", "klucz", "id") or (rodzaj == "id" and ">" not in pole):
                    bledy.append(f"{gdzie}: potrzebne jest jedno pole: pl, klucz albo id (tylko przy \">\")")
                    continue
                tekst = wpis[rodzaj]
                if rodzaj != "pl" and tekst not in tlum:
                    bledy.append(f"{gdzie}: nie ma klucza {tekst}")
                    continue
                if rodzaj == "klucz":
                    if tlum[tekst][0]["en"] != en:
                        bledy.append(f"{gdzie}: inny oryginał niż pod kluczem {tekst}")
                    tekst = tlum[tekst][0]["pl"]
                if not tekst.strip() or set(tekst) & set(BRAK_W_CZCIONCE):
                    bledy.append(f"{gdzie}: pusty tekst albo znak spoza czcionki")
                cel[en] = rodzaj, tekst
    return wynik, bledy


def uloz_ksiazki(teksty):
    from uklad_ksiazek import para

    for klasa, pole in KSIAZKI:
        for en, (rodzaj, pl) in teksty.get(klasa, {}).get(pole, {}).items():
            if rodzaj == "pl":
                pl = "".join(c if c in ("\n", "<page>") else para(c) for c in re.split(r"(\n|<page>)", pl))
                teksty[klasa][pole][en] = rodzaj, pl


# --- pliki UnityFS: data.unity3d i *.bundle ---

class Paczka:
    """Plik UnityFS czytany po kawałku: data.unity3d po rozpakowaniu ma prawie 9 GB."""

    def __init__(self, zrodlo):
        """Przyjmuje ścieżkę albo całą treść pliku."""
        if isinstance(zrodlo, bytes):
            self.f = io.BytesIO(zrodlo)
        elif zrodlo.is_file():
            self.f = open(zrodlo, "rb")
        else:
            raise Blad(f"Nie znaleziono pliku: {zrodlo}")
        podpis = self.f.read(8)
        if podpis != b"UnityFS\0":
            raise Blad("To nie jest plik UnityFS")
        self.wstep = podpis + self.f.read(4)
        for _ in range(2):  # wersja odtwarzacza i silnika
            while True:
                z = self.f.read(1)
                self.wstep += z
                if z == b"\0":
                    break
        self.pole_rozmiaru = len(self.wstep)
        self.rozmiar, spak, rozp, self.flagi = struct.unpack(">QIII", self.f.read(20))
        if struct.unpack(">I", self.wstep[8:12])[0] < 7 or self.flagi & 0x80:
            raise Blad("Nieznany układ pliku UnityFS. Gra się zmieniła, skrypt trzeba dostosować.")
        self.f.seek(_wyrownaj(self.f.tell(), 16))
        info = _rozpakuj(self.f.read(spak), rozp, self.flagi)
        if self.flagi & 0x200:
            self.f.seek(_wyrownaj(self.f.tell(), 16))
        self.start = self.f.tell()
        self.skrot_danych, p = info[:16], 16
        n, = struct.unpack_from(">I", info, p)
        p += 4
        self.bloki = [struct.unpack_from(">IIH", info, p + 10 * i) for i in range(n)]
        p += 10 * n
        n, = struct.unpack_from(">I", info, p)
        p += 4
        self.pliki = {}
        for _ in range(n):
            poz, rozm, fl = struct.unpack_from(">QQI", info, p)
            k = info.index(b"\0", p + 20)
            self.pliki[info[p + 20:k].decode()] = poz, rozm, fl
            p = k + 1
        self.u, self.s = [0], [self.start]
        for a, b, _ in self.bloki:
            self.u.append(self.u[-1] + a)
            self.s.append(self.s[-1] + b)
        if any(a != BLOK for a, _, _ in self.bloki[:-1]):
            raise Blad("Nieznany podział na bloki w pliku UnityFS. Skrypt trzeba dostosować.")

    def blok(self, i):
        a, b, fl = self.bloki[i]
        self.f.seek(self.s[i])
        return _rozpakuj(self.f.read(b), a, fl)

    def czytaj(self, nazwa, od=0, ile=None):
        poz, rozm, _ = self.pliki[nazwa]
        poz, rozm = poz + od, rozm - od if ile is None else ile
        i = bisect.bisect_right(self.u, poz) - 1
        pocz, dane, zebrane = self.u[i], [], 0
        while zebrane < poz - pocz + rozm:
            d = self.blok(i)
            dane.append(d)
            zebrane += len(d)
            i += 1
        return b"".join(dane)[poz - pocz:poz - pocz + rozm]

    def zapisz(self, g, zmienione):
        """Kopiuje bloki bez zmian, a zmienione pliki dopisuje na końcu.

        Spis treści wskazuje potem nowe miejsca. Stara treść tych plików zostaje
        w pliku, ale nic się już do niej nie odwołuje.
        """
        import lz4.block

        ogon = bytearray(self.blok(len(self.bloki) - 1))
        poz0 = self.u[-2]
        pliki = dict(self.pliki)
        for nazwa, dane in sorted(zmienione.items()):
            ogon += bytes(-(poz0 + len(ogon)) % 16)
            pliki[nazwa] = poz0 + len(ogon), len(dane), self.pliki[nazwa][2]
            ogon += dane
        nowe = []
        for i in range(0, len(ogon), BLOK):
            k = bytes(ogon[i:i + BLOK])
            s = lz4.block.compress(k, store_size=False)
            nowe.append((len(k), s, 2) if len(s) < len(k) else (len(k), k, 0))
        bloki = self.bloki[:-1] + [(a, len(b), fl) for a, b, fl in nowe]
        info = bytearray(self.skrot_danych + struct.pack(">I", len(bloki)))
        for b in bloki:
            info += struct.pack(">IIH", *b)
        info += struct.pack(">I", len(pliki))
        for nazwa, (poz, rozm, fl) in pliki.items():
            info += struct.pack(">QQI", poz, rozm, fl) + nazwa.encode() + b"\0"
        spak = lz4.block.compress(bytes(info), mode="high_compression", store_size=False)
        start = _wyrownaj(_wyrownaj(self.pole_rozmiaru + 20, 16) + len(spak), 16 if self.flagi & 0x200 else 1)
        rozmiar = start + self.s[-2] - self.start + sum(len(b) for _, b, _ in nowe)
        g.write(self.wstep + struct.pack(">QIII", rozmiar, len(spak), len(info), self.flagi & ~0x3F | 3))
        g.write(bytes(-g.tell() % 16) + spak)
        g.write(bytes(start - g.tell()))
        self.f.seek(self.start)
        zostalo = self.s[-2] - self.start
        while zostalo:
            k = self.f.read(min(zostalo, 1 << 24))
            g.write(k)
            zostalo -= len(k)
        for _, b, _ in nowe:
            g.write(b)
        assert g.tell() == rozmiar


def _wyrownaj(n, a):
    return (n + a - 1) // a * a


def _rozpakuj(dane, rozmiar, flagi):
    import lz4.block

    rodzaj = flagi & 0x3F
    if rodzaj == 0:
        return dane
    if rodzaj not in (2, 3):
        raise Blad("Nieznany sposób kompresji w pliku UnityFS. Skrypt trzeba dostosować.")
    return lz4.block.decompress(dane, uncompressed_size=rozmiar)


# --- obiekty w scenach ---

def ustaw(gra, teksty, klasy=None):
    """Zwykła funkcja, bo na Windows proces dostałby kopię metody WYKONAWCA.update."""
    WYKONAWCA.update(gra=gra, teksty=teksty, klasy=klasy)


def przygotuj():
    """Raz w każdym procesie: spis klas i opis ich pól z plików .dll gry."""
    import UnityPy
    from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

    gra, teksty = WYKONAWCA["gra"], WYKONAWCA["teksty"]
    if not (gra / MANAGED).is_dir():
        raise Blad(f"Nie znaleziono folderu: {gra / MANAGED}")
    paczka = Paczka(gra / PLIK)
    skrypty = {}
    for i, o in _obiekty(UnityPy, paczka.czytaj(SKRYPTY)).objects.items():
        if o.type.name == "MonoScript":
            d = o.read()
            klasa = f"{d.m_Namespace}.{d.m_ClassName}" if d.m_Namespace else d.m_ClassName
            if klasa in teksty or klasa == CZCIONKA[0]:
                skrypty[i] = d.m_AssemblyName, klasa
    gen = TypeTreeGenerator("2022.3.62f2")
    for p in sorted((gra / MANAGED).glob("*.dll")):
        gen.load_dll(p.read_bytes())
    WYKONAWCA.update(UnityPy=UnityPy, paczka=paczka, skrypty=skrypty, gen=gen, wezly={})


def _obiekty(UnityPy, dane):
    return next(iter(UnityPy.load(dane).files.values()))


def _pola(wartosc, wzor):
    """Zwraca (słownik, nazwa) dla tekstów pod ścieżką "a.b[].c"."""
    nazwa, _, reszta = wzor.partition(".")
    lista = nazwa.endswith("[]")
    nazwa = nazwa[:-2] if lista else nazwa
    if not isinstance(wartosc, dict) or nazwa not in wartosc:
        return
    if not reszta and not lista:
        yield wartosc, nazwa
        return
    for w in wartosc[nazwa] if lista else [wartosc[nazwa]]:
        yield from _pola(w, reszta)


def nazwy_obiektow(plik, nr):
    """Zwraca nazwę obiektu sceny i nazwę obiektu, w którym leży."""
    go = plik.objects[nr].read()
    rodzic = go.m_Component[0].component.read().m_Father
    return go.m_Name, rodzic.read().m_GameObject.read().m_Name if rodzic.path_id else None


def podmien(drzewo, klasa, wpisy, slady, nazwa_obiektu):
    """Zmienia teksty w obiekcie. Do slady dopisuje (klasa, pole, skrót, oryginał, wpis)."""
    zmiana = False
    for pole, mapa in wpisy.items():
        pole_en, _, obiekt = pole.partition("@")
        if obiekt and obiekt not in nazwa_obiektu(drzewo["m_GameObject"]["m_PathID"]):
            continue
        pole_en, _, cel = pole_en.partition(">")
        koncowka = pole_en[-1] if pole_en[-1] in "^$" else ""
        for d, nazwa in list(_pola(drzewo, pole_en.rstrip("^$"))):
            en = d[nazwa]
            if not isinstance(en, str) or not en:
                continue
            a, b = 0, len(en)
            if koncowka == "^":
                m = re.search(r": |\n", en)
                b = m.end() if m else b
            elif koncowka == "$":
                a = en.rfind("\n") + 1
            s = skrot(en[a:b])
            if s not in mapa:
                continue
            if cel and cel not in d:
                raise Blad(f"{klasa}: nie ma pola {cel}")
            d[cel or nazwa] = mapa[s][1] if cel else en[:a] + mapa[s][1] + en[b:]
            slady.append((klasa, pole, s, en[a:b], mapa[s]))
            zmiana = True
    return zmiana


def napis_na_obrazku(piksele, szer, wys, napis):
    """Zamienia napis na przycisku. Kolory liter i cienia bierze z samego obrazka."""
    def adres(x, y):
        return 4 * ((wys - 1 - y) * szer + x)  # Unity zapisuje wiersze od dołu

    wynik, (kadr, wysokosc), (x0, y0, x1, y1) = bytearray(piksele), KADR, RAMKA
    linie = napis.split(" ")
    if wys != wysokosc or szer % kadr or len(linie) > 2 or set("".join(linie)) - set(LITERY):
        raise Blad(f"Obrazek z napisem {napis}: inny rozmiar albo brak litery w LITERY")
    linie = [[".".join(LITERY[z][w] for z in linia) for w in range(5)] for linia in linie]
    if max(len(litery[0]) for litery in linie) > x1 - x0 - 2:
        raise Blad(f"Napis {napis} nie mieści się na przycisku")
    for k in range(szer // kadr):
        lewy, dol = k * kadr, k // 2  # wciśnięty przycisk jest piksel niżej
        # Kolor litery: środek strzałki. Kolor cienia: pierwszy inny piksel nad nim.
        y = 11 + dol
        jasny = bytes(piksele[adres(lewy + 14, y):][:4])
        while (cien := bytes(piksele[adres(lewy + 14, y):][:4])) == jasny:
            y -= 1
        if len(linie) == 2:  # miejsce na górną linię: strzałka niższa o dwa wiersze i wyżej
            for cel, skad in enumerate((7, 8, 9, 11, 13, 14, 15) + (16,) * 6, 4):
                a, b = adres(lewy + 8, cel + dol), adres(lewy + 8, skad + dol)
                wynik[a:a + 56] = piksele[b:b + 56]
        for nr, litery in enumerate(reversed(linie)):
            gora, poczatek = y0 - 6 * nr + dol, x0 + (x1 - x0 - len(litery[0])) // 2
            # Pod dolną linią cień na całą szerokość, pod górną tylko pod literami.
            lewa, prawa, dolna = (poczatek - 1, poczatek + len(litery[0]) + 1, 6) if nr else (x0, x1, y1 - y0)
            for y in range(gora, gora + dolna):
                for x in range(lewa, prawa):
                    a = adres(lewy + x, y)
                    wynik[a:a + 4] = cien
            for w, wiersz in enumerate(litery):
                for x, z in enumerate(wiersz):
                    if z == "#":
                        a = adres(lewy + poczatek + x, gora + 1 + w)
                        wynik[a:a + 4] = jasny
    return bytes(wynik)


def podmien_obraz(drzewo, wpisy, slady, czytaj):
    """Wpisuje zmieniony obrazek wprost do obiektu, więc plik .resS zostaje bez zmian."""
    nazwa, dane = drzewo["m_Name"], drzewo["m_StreamData"]
    piksele = czytaj(dane["path"].rsplit("/", 1)[-1], dane["offset"], dane["size"])
    s = hashlib.sha256(piksele).hexdigest()[:8]
    if s not in wpisy[nazwa]:
        return False
    if drzewo["m_TextureFormat"] != 4 or drzewo["m_MipCount"] != 1:
        raise Blad(f"{nazwa}: inny format obrazka. Skrypt trzeba dostosować.")
    nowe = napis_na_obrazku(piksele, drzewo["m_Width"], drzewo["m_Height"], wpisy[nazwa][s][1])
    drzewo.update({"image data": nowe, "m_StreamData": {"offset": 0, "size": 0, "path": ""}})
    slady.append((OBRAZEK, nazwa, s, "", wpisy[nazwa][s]))
    return True


def podmien_plik(plik, nazwa, UnityPy, klasa_skryptu, opis_pol, czytaj):
    """Podmienia teksty w jednym pliku z obiektami. Zwraca ślady podmian i nową treść albo None."""
    from UnityPy.helpers import TypeTreeHelper
    from UnityPy.streams import EndianBinaryWriter

    slady = []

    def bajty(o, drzewo, wezly):
        zapis = EndianBinaryWriter(endian=o.reader.endian)
        TypeTreeHelper.write_typetree(drzewo, wezly, zapis, plik)
        return zapis.bytes

    zmienione = {}
    for i, o in plik.objects.items():
        surowe = b""
        if o.type.name == OBRAZEK and o.peek_name() in WYKONAWCA["teksty"].get(OBRAZEK, ()):
            surowe, klasa, wezly = o.get_raw_data(), OBRAZEK, o._get_typetree_node()
        elif o.type.name == "MonoBehaviour":
            surowe = o.get_raw_data()
            klasa = klasa_skryptu(*struct.unpack_from("<iq", surowe, 16))
            wezly = opis_pol(o, klasa) if klasa else None
        if not surowe or not klasa:
            continue
        drzewo = o.read_typetree(wezly)
        nowe = []
        if klasa == OBRAZEK:
            if not podmien_obraz(drzewo, WYKONAWCA["teksty"][OBRAZEK], nowe, czytaj):
                continue
        elif klasa == CZCIONKA[0]:
            if drzewo["m_Name"] != CZCIONKA[1]:
                continue
            drzewo[CZCIONKA[2]] = 1
            nowe.append(CZCIONKA)
        elif not podmien(drzewo, klasa, WYKONAWCA["teksty"][klasa], nowe, lambda nr: nazwy_obiektow(plik, nr)):
            continue
        # Nietknięty obiekt musi dać się zapisać bajt w bajt, inaczej opis pól jest zły.
        if bajty(o, o.read_typetree(wezly), wezly) != surowe:
            raise Blad(f"{nazwa}, obiekt {i} ({klasa}): zapis różni się od oryginału, przerywam")
        zmienione[i] = bajty(o, drzewo, wezly)
        slady += nowe
    if not zmienione:
        return [], None
    zew = [x.path for x in plik.externals]
    stare = {i: zmienione.get(i) or o.get_raw_data() for i, o in plik.objects.items()}
    for i, b in zmienione.items():
        plik.objects[i].set_raw_data(b)
    nowa = plik.save()
    po = _obiekty(UnityPy, nowa)
    if [x.path for x in po.externals] != zew or {i: o.get_raw_data() for i, o in po.objects.items()} != stare:
        raise Blad(f"{nazwa}: po zapisie zmieniło się coś poza tekstami, przerywam")
    return slady, nowa


def plik_sceny(nazwa):
    """Zwraca (nazwa, nowa treść albo None, ślady podmian)."""
    w = WYKONAWCA
    if "gen" not in w:
        przygotuj()
    plik = _obiekty(w["UnityPy"], w["paczka"].czytaj(nazwa))
    zew = [x.path for x in plik.externals]

    def klasa_skryptu(nr, skrypt):
        obcy = zew[nr - 1].endswith(SKRYPTY) if nr else nazwa == SKRYPTY
        return w["skrypty"][skrypt][1] if obcy and skrypt in w["skrypty"] else None

    def opis_pol(o, klasa):
        if klasa not in w["wezly"]:
            dll = next(d for d, k in w["skrypty"].values() if k == klasa)
            w["wezly"][klasa] = w["gen"].get_nodes_up(dll if dll.endswith(".dll") else dll + ".dll", klasa)
        return w["wezly"][klasa]

    slady, nowa = podmien_plik(plik, nazwa, w["UnityPy"], klasa_skryptu, opis_pol, w["paczka"].czytaj)
    return nazwa, nowa, slady


# --- paczki (*.bundle) ---

def skrypty_paczki(sciezka):
    """Zwraca (ścieżka, {numer skryptu: klasa}, numery użytych skryptów, czy jest obrazek z napisem)."""
    import UnityPy

    skrypty, uzyte, obrazek = {}, set(), False
    for o in UnityPy.load(str(sciezka)).objects:
        if o.type.name == "MonoScript":
            d = o.read()
            skrypty[o.path_id] = f"{d.m_Namespace}.{d.m_ClassName}" if d.m_Namespace else d.m_ClassName
        elif o.type.name == "MonoBehaviour":
            uzyte.add(struct.unpack_from("<q", o.get_raw_data(), 20)[0])
        elif o.type.name == OBRAZEK:
            obrazek |= o.peek_name() in WYKONAWCA["teksty"].get(OBRAZEK, ())
    return sciezka, skrypty, uzyte, obrazek


def plik_paczki(sciezka):
    """Zwraca (ścieżka od folderu aa, nowa treść albo None, ślady podmian)."""
    import UnityPy

    w = WYKONAWCA
    nazwa = sciezka.relative_to(w["gra"] / PACZKI)
    paczka = Paczka(sciezka)
    slady, zmienione = [], {}
    for cab in paczka.pliki:
        if cab.endswith((".resS", ".resource")):
            continue
        # Paczki mają w sobie opis pól, więc pliki .dll nie są potrzebne.
        nowe, zmienione[cab] = podmien_plik(
            _obiekty(UnityPy, paczka.czytaj(cab)), f"{nazwa}/{cab}", UnityPy,
            lambda nr, skrypt: w["klasy"].get(skrypt), lambda o, klasa: o.serialized_type.node,
            paczka.czytaj)
        slady += nowe
    zmienione = {n: d for n, d in zmienione.items() if d}
    if not zmienione:
        return nazwa, None, []
    wynik = io.BytesIO()
    paczka.zapisz(wynik, zmienione)
    nowa = Paczka(wynik.getvalue())
    if set(nowa.pliki) != set(paczka.pliki) or any(
            nowa.czytaj(n) != (zmienione.get(n) or paczka.czytaj(n)) for n in paczka.pliki):
        raise Blad(f"{nazwa}: zapisana paczka ma inną treść, niż powinna, przerywam")
    return nazwa, wynik.getvalue(), slady


def _porownywalne(tekst):
    # Książki mają własny układ: podział na strony i odstępy między słowami.
    return sorted(z for z in znaczniki(tekst) if z not in ("<br>", "<page>", "<space=0.1em>"))


def porownaj(gra, teksty):
    """Zwraca {plik w data.unity3d: nowa treść}, {paczka: nowa treść}, liczbę miejsc i błędy."""
    import multiprocessing

    nazwy = [n for n in Paczka(gra / PLIK).pliki if not n.endswith((".resS", ".resource"))]
    pliki = sorted((gra / PACZKI).rglob("*.bundle"))
    if not pliki:
        raise Blad(f"Nie znaleziono paczek w folderze: {gra / PACZKI}")
    bledy, uzyte, miejsca, czcionki = [], set(), 0, 0
    sceny, paczki = {}, {}

    def zbierz(wyniki, cel):
        nonlocal miejsca, czcionki
        for nazwa, nowa, slady in wyniki:
            if nowa is None:
                continue
            cel[nazwa] = nowa
            if CZCIONKA in slady:
                slady.remove(CZCIONKA)
                czcionki += 1
            miejsca += len(slady)
            for klasa, pole, s, en, (rodzaj, pl) in slady:
                if (klasa, pole, s) not in uzyte and rodzaj != "id" and _porownywalne(en) != _porownywalne(pl):
                    bledy.append(f"{klasa}.{pole}: {s}: inne znaczniki niż w oryginale")
                uzyte.add((klasa, pole, s))

    procesy = min(4, multiprocessing.cpu_count())
    with multiprocessing.Pool(procesy, ustaw, (gra, teksty)) as pula:
        zbierz(pula.imap_unordered(plik_sceny, nazwy, 4), sceny)
    with multiprocessing.Pool(procesy, ustaw, (gra, teksty)) as pula:
        spis = list(pula.imap_unordered(skrypty_paczki, pliki, 16))
    klasy = {nr: klasa for _, skrypty, _, _ in spis for nr, klasa in skrypty.items() if klasa in teksty}
    wybrane = sorted(p for p, _, numery, obrazek in spis if obrazek or numery & klasy.keys())
    with multiprocessing.Pool(procesy, ustaw, (gra, teksty, klasy)) as pula:
        zbierz(pula.imap_unordered(plik_paczki, wybrane, 16), paczki)
    bledy += [f"{klasa}.{pole}: {s}: nie ma takiego tekstu w grze"
              for klasa, pola in teksty.items() for pole, mapa in pola.items()
              for s in mapa if (klasa, pole, s) not in uzyte]
    if czcionki != 1:
        bledy.append(f"Zapasowa czcionka: znaleziono {czcionki}, powinna być 1. Popraw CZCIONKA.")
    return sceny, paczki, miejsca, bledy


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="polecenie", required=True)
    for nazwa in ("sprawdz", "buduj"):
        q = s.add_parser(nazwa)
        q.add_argument("--gra", type=Path, required=nazwa == "buduj", help="folder z Sun Haven.exe")
        if nazwa == "buduj":
            q.add_argument("--wyjscie", type=Path, default=REPO / "dist")
    a = p.parse_args()
    teksty, bledy = wczytaj_teksty()
    if a.gra:
        uloz_ksiazki(teksty)
        zmienione, paczki, miejsca, nowe = porownaj(a.gra, teksty)
        bledy += nowe
    print("\n".join(bledy))
    print(f"Teksty: {sum(len(m) for x in teksty.values() for m in x.values())}, błędy: {len(bledy)}"
          + (f", miejsca w grze: {miejsca}" if a.gra else " (bez porównania z grą)"))
    if bledy:
        sys.exit(1)
    if a.polecenie == "buduj":
        folder_wyjscia(a.gra, a.wyjscie)
        cel = a.wyjscie / PLIK.name
        paczka = Paczka(a.gra / PLIK)
        with open(cel, "wb") as g:
            paczka.zapisz(g, zmienione)
        nowa = Paczka(cel)
        if set(nowa.pliki) != set(paczka.pliki) or any(nowa.czytaj(n) != d for n, d in zmienione.items()):
            raise Blad("Zapisany plik ma inną treść, niż powinien. Nie wgrywaj go do gry.")
        print(f"Gotowy plik: {cel} (zmienione pliki w środku: {len(zmienione)})")
        aa = a.wyjscie / PACZKI.name
        # Usuwa tylko to, co sam zapisał poprzednio. Inne paczki w tym folderze zostają.
        spis = a.wyjscie / "aa-spis.json"
        for stara in json.loads(spis.read_text(encoding="utf-8")) if spis.is_file() else []:
            (aa / stara).unlink(missing_ok=True)
        spis.write_text(json.dumps(sorted(n.as_posix() for n in paczki), indent=0), encoding="utf-8")
        for nazwa, dane in paczki.items():
            (aa / nazwa).parent.mkdir(parents=True, exist_ok=True)
            (aa / nazwa).write_bytes(dane)
        print(f"Gotowy folder: {aa} (zmienione paczki: {len(paczki)})")


if __name__ == "__main__":
    try:
        main()
    except Blad as e:
        sys.exit(str(e))
