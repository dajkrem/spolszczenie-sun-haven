#!/usr/bin/env python3
"""Testy instalatora na udawanym folderze gry. Uruchom: python narzedzia/wydanie/test_instalator.py"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import instalator as i

POLSKI = (i.AA / "StandaloneWindows64/otherassets_assets_polish.bundle").as_posix()
DLL = (i.DANE / "Managed/SunHaven.Core.dll").as_posix()
SCENY = (i.DANE / "data.unity3d").as_posix()
PACZKA = (i.AA / "StandaloneWindows64/stol.bundle").as_posix()


class Test(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.gra, self.dist = Path(t.name) / "gra", Path(t.name) / "dist"
        for n in (POLSKI, DLL, SCENY, PACZKA, "inny.txt"):
            (self.gra / n).parent.mkdir(parents=True, exist_ok=True)
            (self.gra / n).write_text(f"oryginał {n}")
        self.przed = self.stan_gry()
        (self.dist / "aa/StandaloneWindows64").mkdir(parents=True)
        for n in ("otherassets_assets_polish.bundle", "SunHaven.Core.dll", "data.unity3d",
                  "aa/StandaloneWindows64/stol.bundle"):
            (self.dist / n).write_text(f"polski {n}")
        self.pliki = i.lista_plikow(self.dist)

    def stan_gry(self):
        return {p.relative_to(self.gra).as_posix(): p.read_text() for p in self.gra.rglob("*") if p.is_file()}

    def test_instalacja_i_cofniecie(self):
        i.wgraj(self.gra, self.pliki)
        for n in (POLSKI, DLL, SCENY, PACZKA):
            self.assertTrue((self.gra / n).read_text().startswith("polski"))
        self.assertEqual(i.przywroc(self.gra), (4, 0))
        self.assertEqual(self.stan_gry(), self.przed)
        self.assertFalse((self.gra / i.KOPIA).exists())
        self.assertIsNone(i.przywroc(self.gra))

    def test_przerwanie_w_kazdym_miejscu(self):
        prawdziwe = i.skopiuj
        for ile in range(8):
            licznik = iter(range(ile))

            def skopiuj(a, b):
                if next(licznik, None) is None:
                    raise KeyboardInterrupt
                prawdziwe(a, b)

            with mock.patch.object(i, "skopiuj", skopiuj), self.assertRaises(KeyboardInterrupt):
                i.wgraj(self.gra, self.pliki)
            i.przywroc(self.gra)
            self.assertEqual(self.stan_gry(), self.przed, f"przerwane po {ile} kopiach")

    def test_aktualizacja_gry_zostaje(self):
        i.wgraj(self.gra, self.pliki)
        (self.gra / DLL).write_text("nowa wersja gry")
        self.assertEqual(i.przywroc(self.gra), (3, 1))
        self.assertEqual(self.stan_gry(), self.przed | {DLL: "nowa wersja gry"})

    def test_brak_kopii_niczego_nie_zmienia(self):
        i.wgraj(self.gra, self.pliki)
        (self.gra / i.KOPIA / SCENY).unlink()
        po = self.stan_gry()
        with self.assertRaises(i.Blad):
            i.przywroc(self.gra)
        self.assertEqual(self.stan_gry(), po)

    def test_ponowna_instalacja(self):
        import shutil

        def buduj(gra, dist, dziennik):
            # Budowa musi zawsze zaczynać się od oryginałów.
            self.assertEqual(self.stan_gry(), self.przed)
            shutil.copytree(self.dist, dist, dirs_exist_ok=True)

        with mock.patch.object(i, "buduj", buduj), \
                mock.patch.object(i, "ROBOCZY", self.gra.parent / "robocze"), \
                mock.patch.object(i, "POTRZEBNE_MIEJSCE", 0), mock.patch("builtins.print"):
            i.zainstaluj(self.gra)
            i.zainstaluj(self.gra)
            self.assertTrue((self.gra / DLL).read_text().startswith("polski"))
            i.odinstaluj(self.gra)
        self.assertEqual(self.stan_gry(), self.przed)

    def test_blad_budowy_podaje_powod(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(i, "REPO", Path(t)), mock.patch("builtins.print"):
            (Path(t) / "narzedzia").mkdir()
            (Path(t) / "narzedzia/kod_gry.py").write_text("import sys; sys.exit('Ten plik jest już podmieniony.')")
            with self.assertRaisesRegex(i.Blad, "Powód: Ten plik jest już podmieniony."):
                i.buduj(self.gra, self.dist, Path(t) / "dziennik.txt")
            for s, _ in i.KROKI:
                (Path(t) / "narzedzia" / s).write_text("")
            i.buduj(self.gra, self.dist, Path(t) / "dziennik.txt")

    def test_szukanie_w_bibliotekach_steam(self):
        steam, dysk = self.gra.parent / "steam", self.gra.parent / "dysk"
        (steam / "steamapps").mkdir(parents=True)
        (steam / "steamapps/libraryfolders.vdf").write_text(f'"1" {{ "path"\t\t"{dysk}" }}'.replace("\\", "\\\\"))
        (dysk / "steamapps/common").mkdir(parents=True)
        (dysk / f"steamapps/appmanifest_{i.APPID}.acf").write_text('"installdir"\t\t"SH"')
        self.assertIsNone(i.znajdz_gre([steam]))
        self.gra.rename(dysk / "steamapps/common/SH")
        self.assertEqual(i.znajdz_gre([steam]), dysk / "steamapps/common/SH")


if __name__ == "__main__":
    unittest.main()
