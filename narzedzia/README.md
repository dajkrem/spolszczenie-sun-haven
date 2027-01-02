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

## Angielskie teksty w kodzie gry

Około 300 kwestii i powiadomień jest zapisanych w `SunHaven.Core.dll`, a nie w pliku językowym. Ich polskie wersje są w `kod/teksty.json`, a podmienia je osobny skrypt:

| Polecenie | Działanie |
|---|---|
| `python narzedzia/kod_gry.py sprawdz --gra "..."` | sprawdza, czy teksty nadal są w grze i mają te same znaczniki |
| `python narzedzia/kod_gry.py buduj --gra "..."` | tworzy `dist/SunHaven.Core.dll` z pliku w Twojej kopii gry |

Wpis wygląda tak: `"Klasa": {"skrót oryginału": {"pl": "tekst"}}`. Gdy oryginał jest taki sam jak w pliku językowym, zamiast `pl` podaj `"klucz": "NazwaKlucza"`. Krótkie słowa, np. "Open", bywają też nazwą animacji, więc zawęź je do metody: `"Klasa.metoda"`. Nazw, porównań i zapisów postępu nie wolno podmieniać.

Nie dodawaj pliku DLL do repozytorium. Po aktualizacji gry zbuduj go od nowa z nowego pliku, bo stary może nie działać.

## Angielskie teksty w scenach i paczkach gry

Około 950 napisów jest zapisanych w scenach (`data.unity3d`) i w paczkach z przedmiotami (`StreamingAssets/aa/StandaloneWindows64/*.bundle`). Gra pokazuje je, gdy scena albo przedmiot nie ma klucza tłumaczenia albo ma błędny. Ich polskie wersje są w `sceny/teksty.json`:

| Polecenie | Działanie |
|---|---|
| `python narzedzia/sceny.py sprawdz --gra "..."` | sprawdza, czy teksty nadal są w grze i mają te same znaczniki |
| `python narzedzia/sceny.py buduj --gra "..."` | tworzy `dist/data.unity3d` (około 620 MB) i folder `dist/aa` ze zmienionymi paczkami. Trwa kilka minut |

Wpis wygląda tak: `"Klasa": {"pole": {"skrót oryginału": {"pl": "tekst"}}}`. Zamiast `pl` podaj `"klucz": "NazwaKlucza"`, gdy oryginał jest taki sam jak w pliku językowym. Dopiski przy nazwie pola (`^`, `$`, `>`, `@`) opisuje początek skryptu. Nazw technicznych nie wolno podmieniać, ich listę podaje `docs/USTALENIA.md`. Książkom skrypt sam nadaje układ.

Nie dodawaj tych plików do repozytorium. Buduj je zawsze z oryginałów, a po aktualizacji gry od nowa. Na już podmienionych plikach skrypt zgłosi, że nie ma takich tekstów w grze, więc przed pierwszą podmianą zachowaj kopię `data.unity3d` i całego folderu `StreamingAssets/aa` (około 670 MB).

## Test w grze

1. Zamknij grę.
2. Zrób kopię pliku `Sun Haven_Data/StreamingAssets/aa/StandaloneWindows64/otherassets_assets_polish.bundle`.
3. Wstaw w jego miejsce plik z `dist/`.
4. Jeśli testujesz też teksty z kodu, tak samo zrób kopię i podmień `Sun Haven_Data/Managed/SunHaven.Core.dll`. Dla tekstów ze scen i paczek zrób kopie, podmień `Sun Haven_Data/data.unity3d` i skopiuj zawartość `dist/aa` do `Sun Haven_Data/StreamingAssets/aa`.
5. Uruchom grę i wybierz język polski.

Nieprzetłumaczone wpisy zachowują dotychczasowe polskie brzmienie. Aby wrócić do oryginału, przywróć kopię albo sprawdź spójność plików gry w Steam.

## Automatyczny test wszystkich tekstów

`autotest.py` porównuje zbudowany plik z oryginałem, także stare teksty, których nie ma jeszcze w repozytorium. Szuka zgubionych znaczników i liczb, cudzej treści, powtórzeń, angielskich zdań, męskich form wobec gracza i długich nazw.

```
python narzedzia/sunhaven.py buduj --gra "D:\...\Sun Haven"
python narzedzia/autotest.py . "D:\...\Sun Haven" local/stan.json > local/wynik.md
```

Folder `local/` utwórz wcześniej. Git go pomija, bo wynik i plik stanu zawierają fragmenty oryginału. Z plikiem stanu następny przebieg pokazuje tylko nowe problemy. Wyniki to podejrzenia, więc sprawdź je przed poprawką.

## Konsola twórców jednym klawiszem

`konsola/Konsola Sun Haven.cmd` (Windows) zastępuje skrót włączający konsolę. Uruchom go i zostaw okno otwarte, otwórz ustawienia w grze i przytrzymaj F8 przez około pół sekundy. Działa tylko, gdy okno gry jest na wierzchu, i nie zmienia plików gry. Konsoli używaj tylko na postaci testowej. Po każdym wczytaniu postaci włącz ją od nowa. Przydatne: `/additembyid 10110` (skrzynia; `/additem` z nazwą bywa zawodne) i `/noclip true`, po którym trzeba dać `/noclip false`, bo bez tego nie ma dymków z klawiszem E.

## Układ książek

Gra rozciąga każdą linijkę książki do pełnej szerokości. Skrypt dzieli długie słowa, wyrównuje odstępy i łączy strony w ciągły tekst. Uruchom go po każdej zmianie tekstu książek:

```
pip install pyphen
python narzedzia/uklad_ksiazek.py
```

Łączników i znaczników układu nie pisz ręcznie. Skrypt można uruchamiać wiele razy.

## Paczka dla graczy

`wydanie/zbuduj.py` składa ZIP do [wydań](https://github.com/dajkrem/spolszczenie-sun-haven/releases): tłumaczenie, skrypty, instalator oraz Pythona z bibliotekami dla Windows. Nie ma w nim plików gry, bo instalator buduje je z kopii gry gracza.

```
python narzedzia/wydanie/test_instalator.py
python narzedzia/wydanie/zbuduj.py 1.0
```

Wynik to `dist/spolszczenie-sun-haven-1.0.zip`. Przed publikacją zainstaluj i odinstaluj go na kopii gry: `"Zainstaluj spolszczenie.cmd" --gra "..."`. Instalator robi kopię oryginałów w folderze gry i pamięta sumy plików, więc instalację można powtórzyć, przerwać i cofnąć.
