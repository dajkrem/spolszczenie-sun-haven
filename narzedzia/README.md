# Narzędzia

Potrzebne są Python 3.9 lub nowszy i własna kopia gry.

```
pip install -r narzedzia/requirements.txt
```

`--gra` wskazuje folder z plikiem `Sun Haven.exe`. Narzędzia tylko go odczytują.

| Polecenie | Działanie |
|---|---|
| `python narzedzia/sunhaven.py eksport --gra "..."` | zapisuje w `exports/` pliki CSV: klucz, skrót, oryginał, stare i nowe tłumaczenie |
| `python narzedzia/sunhaven.py sprawdz --gra "..."` | sprawdza znaczniki, znaki spoza czcionki, powtórzone klucze i zmiany oryginału |
| `python narzedzia/sunhaven.py buduj --gra "..."` | tworzy `dist/otherassets_assets_polish.bundle` |
| `python narzedzia/sunhaven.py postep --gra "..."` | pokazuje postęp w każdej tabeli |

`sprawdz` działa też bez `--gra`, ale wtedy nie porównuje tekstów z oryginałem.

## Test w grze

1. Zamknij grę.
2. Zrób kopię pliku `Sun Haven_Data/StreamingAssets/aa/StandaloneWindows64/otherassets_assets_polish.bundle`.
3. Wstaw w jego miejsce plik z `dist/`.
4. Uruchom grę i wybierz język polski.

Nieprzetłumaczone wpisy zachowują dotychczasowe polskie brzmienie. Aby wrócić do oryginału, przywróć kopię albo sprawdź spójność plików gry w Steam.
