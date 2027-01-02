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

## Automatyczny test wszystkich tekstów

`autotest.py` porównuje zbudowany plik z oryginałem, także stare teksty, których nie ma jeszcze w repozytorium. Szuka zgubionych znaczników i liczb, cudzej treści, powtórzeń, angielskich zdań, męskich form wobec gracza i długich nazw.

```
python narzedzia/sunhaven.py buduj --gra "D:\...\Sun Haven"
python narzedzia/autotest.py . "D:\...\Sun Haven" local/stan.json > local/wynik.md
```

Folder `local/` utwórz wcześniej. Git go pomija, bo wynik i plik stanu zawierają fragmenty oryginału. Z plikiem stanu następny przebieg pokazuje tylko nowe problemy. Wyniki to podejrzenia, więc sprawdź je przed poprawką.

## Konsola twórców jednym klawiszem

`konsola/Konsola Sun Haven.cmd` (Windows) zastępuje skrót włączający konsolę. Uruchom go i zostaw okno otwarte, otwórz ustawienia w grze i przytrzymaj F8 przez około pół sekundy. Działa tylko, gdy okno gry jest na wierzchu, i nie zmienia plików gry. Konsoli używaj tylko na postaci testowej.

## Układ książek

Gra rozciąga każdą linijkę książki do pełnej szerokości. Skrypt dzieli długie słowa, wyrównuje odstępy i łączy strony w ciągły tekst. Uruchom go po każdej zmianie tekstu książek:

```
pip install pyphen
python narzedzia/uklad_ksiazek.py
```

Łączników i znaczników układu nie pisz ręcznie. Skrypt można uruchamiać wiele razy.
