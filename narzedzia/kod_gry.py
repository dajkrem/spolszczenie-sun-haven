#!/usr/bin/env python3
"""Podmiana angielskich tekstów zapisanych w kodzie gry (SunHaven.Core.dll).

Użycie (z katalogu głównego repozytorium):
  python narzedzia/kod_gry.py sprawdz [--gra "D:\\...\\Sun Haven"]
  python narzedzia/kod_gry.py buduj    --gra "D:\\...\\Sun Haven"

Polskie teksty są w kod/teksty.json: {"Klasa": {skrót oryginału: wpis}}.
Wpis to {"pl": "tekst"} albo {"klucz": "Klucz"}, gdy oryginał jest taki sam jak
pod kluczem z folderu tlumaczenie/. "Klasa.metoda" zawęża podmianę do metody,
bo ten sam tekst bywa też nazwą animacji albo zapisem postępu.

W miejscach z listy PORY_ROKU gra wstawia angielską nazwę pory roku wprost z kodu.
Skrypt zamienia to na funkcję gry, która zwraca nazwę z pliku językowego.

Skrypt nigdy nie zapisuje niczego w folderze gry.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

from sunhaven import BRAK_W_CZCIONCE, REPO, folder_wyjscia, skrot, wczytaj_tlumaczenie, znaczniki

TEKSTY = REPO / "kod" / "teksty.json"
DLL = Path("Sun Haven_Data/Managed/SunHaven.Core.dll")
LDSTR = 0x72
PORY_ROKU = [("SavePanel", "DisplaySaveData"), ("Seeds", "Use1")]


def wczytaj_teksty():
    """Zwraca {(klasa, metoda lub None): {skrót: polski tekst}} i listę błędów."""
    tlum, bledy = wczytaj_tlumaczenie()
    wynik = {}
    for miejsce, wpisy in json.loads(TEKSTY.read_text(encoding="utf-8")).items():
        klasa, _, metoda = miejsce.partition(".")
        cel = wynik[klasa, metoda or None] = {}
        for en, wpis in wpisy.items():
            gdzie = f"{miejsce}: {en}"
            if set(wpis) == {"pl"}:
                pl = wpis["pl"]
            elif set(wpis) == {"klucz"} and wpis["klucz"] in tlum:
                pl = tlum[wpis["klucz"]][0]["pl"]
                if tlum[wpis["klucz"]][0]["en"] != en:
                    bledy.append(f"{gdzie}: inny oryginał niż pod kluczem {wpis['klucz']}")
            else:
                bledy.append(f"{gdzie}: potrzebne jest pole pl albo istniejący klucz")
                continue
            if not pl.strip() or set(pl) & set(BRAK_W_CZCIONCE):
                bledy.append(f"{gdzie}: pusty tekst albo znak spoza czcionki")
            cel[en] = pl
    return wynik, bledy


class Modul:
    """Plik .NET z listą instrukcji ldstr w wybranych klasach."""

    def __init__(self, sciezka):
        try:
            import dnfile
            from dncil.cil.body import CilMethodBody
            from dncil.cil.body.reader import CilMethodBodyReaderBase
        except ImportError:
            sys.exit("Brak bibliotek dnfile i dncil. Zainstaluj: pip install -r narzedzia/requirements.txt")
        if not sciezka.is_file():
            sys.exit(f"Nie znaleziono pliku: {sciezka}")

        class Czytnik(CilMethodBodyReaderBase):
            def __init__(self, dane, poz):
                self.dane, self.poz = dane, poz

            def read(self, n):
                self.poz += n
                return self.dane[self.poz - n:self.poz]

            def tell(self):
                return self.poz

            def seek(self, poz):
                self.poz = poz
                return poz

        self.dane = sciezka.read_bytes()
        self.pe = dnfile.dnPE(data=self.dane)
        self._cialo = lambda poz: CilMethodBody(Czytnik(self.dane, poz)).instructions
        if self.pe.net.struct.MetaDataRva > self.pe.sections[-1].VirtualAddress:
            sys.exit("Ten plik jest już podmieniony. Przywróć oryginał (Steam: sprawdź spójność plików).")

    def teksty(self, klasy):
        """Zwraca (klasa, metoda, pozycja operandu w pliku, tekst) dla ldstr w klasach."""
        tab = self.pe.net.mdtables
        nad = {n.NestedClass.row_index: n.EnclosingClass.row_index for n in tab.NestedClass.rows}
        for i, typ in enumerate(tab.TypeDef.rows, 1):
            zagniezdzona = i in nad
            while i in nad:
                i = nad[i]
            klasa = str(tab.TypeDef.rows[i - 1].TypeName)
            if klasa not in klasy:
                continue
            for m in typ.MethodList:
                if not m.row.Rva:
                    continue
                # Metody klas pomocniczych (korutyny, lambdy) nie mają własnej nazwy.
                metoda = None if zagniezdzona else str(m.row.Name)
                for ins in self._cialo(self.pe.get_offset_from_rva(m.row.Rva)):
                    if ins.opcode.value == LDSTR:
                        yield klasa, metoda, ins.offset + 1, self.pe.net.user_strings.get(ins.operand.rid).value

    def pory_roku(self):
        """Zwraca {pozycja w pliku: nowe bajty} tej samej długości co stare."""
        tab = self.pe.net.mdtables
        typy = {str(t.TypeName): (i, t) for i, t in enumerate(tab.TypeDef.rows, 1)
                if str(t.TypeNamespace) == "Wish" and str(t.TypeName) in ("Season", "Utilities", "SavePanel", "Seeds")}
        funkcja = [m.row_index for m in typy["Utilities"][1].MethodList if str(m.row.Name) == "TranslateSeason"]
        wynik = {}
        if "Season" not in typy or len(funkcja) != 1:
            return wynik
        sezon = struct.pack("<I", 0x02000000 | typy["Season"][0])
        wywolanie = b"\x28" + struct.pack("<I", 0x06000000 | funkcja[0])
        for klasa, metoda in PORY_ROKU:
            for m in typy[klasa][1].MethodList:
                if str(m.row.Name) != metoda:
                    continue
                for ins in self._cialo(self.pe.get_offset_from_rva(m.row.Rva)):
                    p = ins.offset
                    if self.dane[p:p + 5] == b"\x8c" + sezon:  # box Season
                        wynik[p] = wywolanie
                    elif self.dane[p:p + 1] == b"\x12" and self.dane[p + 2:p + 9] == b"\xfe\x16" + sezon + b"\x6f":
                        # ldloca.s, constrained. Season, callvirt ToString
                        wynik[p] = b"\x11" + self.dane[p + 1:p + 2] + wywolanie + bytes(6)
        return wynik

    def zapisz(self, zmiany, kod):
        """Zwraca plik, w którym operandy z {pozycja: tekst} wskazują nowe teksty.

        kod to {pozycja: bajty} z pory_roku().

        Metadane z powiększoną stertą #US trafiają na koniec pliku.
        Reszta pliku, z wyjątkiem nagłówka i samych operandów, się nie zmienia.
        """
        pe, d = self.pe, bytearray(self.dane)
        for p, b in kod.items():
            d[p:p + len(b)] = b
        meta = pe.net.struct
        rva, dl = meta.MetaDataRva, meta.MetaDataSize
        poz = pe.get_offset_from_rva(rva)
        nowe = bytearray(self.dane[poz:poz + dl])
        us = pe.net.user_strings.struct
        sterta = bytearray(nowe[us.Offset:us.Offset + us.Size])
        indeks = {}
        for miejsce, tekst in zmiany.items():
            if tekst not in indeks:
                indeks[tekst] = len(sterta)
                b = tekst.encode("utf-16-le")
                n = len(b) + 1
                sterta += bytes([n]) if n < 0x80 else struct.pack(">H", 0x8000 | n) if n < 0x4000 \
                    else struct.pack(">I", 0xC0000000 | n)
                sterta += b + bytes([any(ord(c) > 0x7E or ord(c) < 0x20 or c in "'-" for c in tekst)])
            struct.pack_into("<I", d, miejsce, 0x70000000 | indeks[tekst])
        if len(sterta) >= 1 << 24:
            sys.exit("Za dużo tekstów: sterta przekracza 16 MB.")
        sterta += bytes(-len(sterta) % 4)
        nowe += bytes(-len(nowe) % 4)
        naglowek = us.get_file_offset() - poz
        struct.pack_into("<II", nowe, naglowek, len(nowe), len(sterta))
        nowe += sterta

        # W nagłówku nie ma miejsca na nową sekcję, więc rozszerzamy ostatnią.
        opt, ost = pe.OPTIONAL_HEADER, pe.sections[-1]
        wyr = lambda n, a: (n + a - 1) // a * a
        podpis = opt.DATA_DIRECTORY[4]
        if podpis.VirtualAddress:  # podpis cyfrowy i tak przestaje pasować
            struct.pack_into("<II", d, podpis.get_file_offset(), 0, 0)
        del d[ost.PointerToRawData + ost.SizeOfRawData:]
        przed = ost.SizeOfRawData
        nowa_rva = ost.VirtualAddress + przed
        surowe = wyr(przed + len(nowe), opt.FileAlignment)
        d += nowe + bytes(surowe - przed - len(nowe))
        pole = ost.get_file_offset()
        struct.pack_into("<I", d, pole + 8, przed + len(nowe))
        struct.pack_into("<I", d, pole + 16, surowe)
        struct.pack_into("<I", d, pole + 36, 0x40000040)  # dane do odczytu
        struct.pack_into("<I", d, opt.get_file_offset() + 56, wyr(nowa_rva + len(nowe), opt.SectionAlignment))
        struct.pack_into("<II", d, meta.get_file_offset() + 8, nowa_rva, len(nowe))
        return bytes(d)


def porownaj(gra, teksty):
    """Zwraca moduł, {pozycja: polski tekst} i błędy."""
    modul = Modul(gra / DLL)
    zmiany, uzyte, bledy = {}, set(), []
    for klasa, metoda, miejsce, en in modul.teksty({k for k, _ in teksty}):
        for cel in ((klasa, metoda), (klasa, None)):
            pl = teksty.get(cel, {}).get(skrot(en))
            if pl is None:
                continue
            zmiany[miejsce] = pl
            if (cel, skrot(en)) not in uzyte and znaczniki(en) != znaczniki(pl):
                bledy.append(f"{klasa}: {skrot(en)}: inne znaczniki niż w oryginale")
            uzyte.add((cel, skrot(en)))
            break
    for cel, wpisy in teksty.items():
        bledy += [f"{'.'.join(filter(None, cel))}: {en}: nie ma takiego tekstu w grze"
                  for en in wpisy if (cel, en) not in uzyte]
    return modul, zmiany, bledy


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
        modul, zmiany, nowe = porownaj(a.gra, teksty)
        bledy += nowe
        kod = modul.pory_roku()
        if len(kod) != len(PORY_ROKU):
            bledy.append("Nie znaleziono miejsc z porą roku. Gra się zmieniła, popraw PORY_ROKU.")
    print("\n".join(bledy))
    print(f"Teksty: {sum(map(len, teksty.values()))}, błędy: {len(bledy)}"
          + (f", miejsca w kodzie: {len(zmiany)}" if a.gra else " (bez porównania z grą)"))
    if bledy:
        sys.exit(1)
    if a.polecenie == "buduj":
        folder_wyjscia(a.gra, a.wyjscie)
        cel = a.wyjscie / DLL.name
        cel.write_bytes(modul.zapisz(zmiany, kod))
        print(f"Gotowy plik: {cel}")


if __name__ == "__main__":
    main()
