# Jak zabrać się do tłumaczenia

Przewodnik dla osób i agentów AI, które chcą od razu zacząć. Budowę plików gry opisuje [USTALENIA.md](USTALENIA.md), a zasady języka [STYL.md](STYL.md).

## W skrócie

1. Wyeksportuj teksty: `python narzedzia/sunhaven.py eksport --gra "..."`.
2. Otwórz odpowiedni plik z `exports/` i wybierz spójny fragment, na przykład wszystkie klucze jednej postaci.
3. Zapisz tłumaczenie w `tlumaczenie/<dział>/<temat>.json`.
4. Uruchom `sprawdz` i popraw błędy.
5. Wyślij pull request z jednym tematem.

Nie trzeba tłumaczyć wszystkiego naraz. Wpisy bez nowego tłumaczenia zachowują w grze dotychczasowe polskie brzmienie, więc każda częściowa wersja nadaje się do grania.

## Jak czytać klucze

Klucz mówi, kto i kiedy wypowiada tekst. To ważne, bo decyduje o rodzaju gramatycznym.

### Rozmowy

Przykład: `RNPC.Lynn.Cycle02.R1a`

| Część | Znaczenie |
|---|---|
| `RNPC` | postać, z którą można nawiązać romans; `NPC` to pozostali mieszkańcy |
| `Lynn` | rozmówca |
| `Cycle02` | druga rozmowa z tą postacią |
| `R1a` | miejsce w rozmowie |

Rozmowa przebiega tak:

```
D                    postać zaczyna
├── O1               gracz wybiera pierwszą kwestię
│   └── R1           postać odpowiada
│       ├── O1a  →  R1a
│       └── O1b  →  R1b
└── O2               gracz wybiera drugą kwestię
    └── R2
        ├── O2a  →  R2a
        └── O2b  →  R2b
```

- `D` i `R...` mówi postać: używaj jej rodzaju.
- `O...` mówi gracz: pisz bez rodzaju.
- `R1ab` to wspólna odpowiedź na `O1a` i `O1b`.

Tłumacz całą rozmowę razem, w kolejności z drzewka. Kolejność alfabetyczna w pliku CSV rozdziela pytania i odpowiedzi.

### Pozostałe wzorce

| Wzorzec | Znaczenie |
|---|---|
| `RNPC.X.CycleP10` | wariant późniejszej rozmowy w relacji koleżeńskiej |
| `RNPC.X.OL.Fall1`, `NPC.X.OL1` | pojedyncza kwestia, często zależna od pory roku |
| `...OL.Dating1`, `...OL.MarriedFall1`, `...OL.Platonic1` | kwestia w związku, w małżeństwie i w przyjaźni |
| `RNPC.X.GR.Love.00` | reakcja na prezent (`Love`, `Like`, `Good`, `Dislike`, `Birthday`, `Unique`) |
| `RNPC.X.MLP` | reakcja na miksturę utraty pamięci |
| `HO1.X.Block01.Opener` | wspólne wyjście z postacią |
| `NazwaSceny.D1`, `.O1A`, `.R1` | scena fabularna |
| `Quest.X.Name`, `.Description` | nazwa i opis zadania w dzienniku |
| `Quest.X.BBDescription` | treść ogłoszenia na tablicy |
| `Quest.X.EndText` | wypowiedź postaci po oddaniu zadania |
| `X.Name`, `X.Description` | nazwa i opis przedmiotu |
| `Mail.X.00` | list od postaci |

Znaczenie wzorców wynika z nazw kluczy i treści tekstów. Jeśli coś w grze działa inaczej, popraw tę tabelę.

## Od czego zacząć

Kolejność według tego, jak szybko gracz zobaczy efekt:

| Etap | Zakres | Gdzie | Angielskie słowa |
|---|---|---|---:|
| 1 | interfejs, umiejętności, poczta | UIAndMail | 30 tys. |
| 2 | zadania | Quests | 46 tys. |
| 3 | nazwy i opisy przedmiotów | Items | ok. 120 tys. |
| 4 | główna fabuła | Cutscenes bez `HO` | 90 tys. |
| 5 | dialogi mieszkańców | NPCs | 82 tys. |
| 6 | dialogi 25 postaci z romansem | RNPCs | 186 tys. |
| 7 | wspólne wyjścia | Cutscenes `HO` | 36 tys. |
| 8 | festiwale, książki, obiekty | World | 71 tys. |
| 9 | sklep z dodatkami | DLCStore | 11 tys. |

Nazwy przedmiotów z etapu 3 pojawiają się w zadaniach i dialogach. Zanim przetłumaczysz taki tekst, sprawdź, czy nazwa jest już w `tlumaczenie/`. Jeśli nie, dodaj ją od razu do `tlumaczenie/przedmioty/`.

Najdłuższe dialogi ma jedna postać z romansem: od 5,5 do 9,7 tys. słów. To dobry rozmiar na kilka mniejszych pull requestów, na przykład po pięć rozmów.

## Podział plików

| Folder | Zawartość |
|---|---|
| `tlumaczenie/interfejs/` | menu, komunikaty, umiejętności, mapa, wrogowie |
| `tlumaczenie/poczta/` | listy |
| `tlumaczenie/przedmioty/` | przedmioty, podzielone na kategorie |
| `tlumaczenie/zadania/` | zadania |
| `tlumaczenie/dialogi/` | jeden plik na postać |
| `tlumaczenie/fabula/` | jeden plik na wątek |
| `tlumaczenie/swiat/` | festiwale, książki, obiekty |

Małe pliki tematyczne zmniejszają ryzyko konfliktów, gdy kilka osób pracuje jednocześnie.

## Stare tłumaczenie

Kolumna `obecny_polski` w eksporcie pomaga zrozumieć kontekst, ale nie warto jej kopiować bez sprawdzenia. Typowe błędy:

- złe znaczenie: `Special Swing` to tam „Specjalna huśtawka”,
- zgubione lub puste znaczniki, na przykład `<color=#39CCFF></color>`,
- brak `<align="left">…</align>` wokół strony książki (gra justuje tekst i rozciąga słowa, zobacz #65),
- rodzaj męski u kobiet i zwroty w rodzaju męskim do gracza,
- mieszanie angielskich i polskich nazw tego samego przedmiotu,
- powielone wpisy: wszystkie odcienie skóry nazywają się „Odcień skóry 1”.

## Lista kontrolna pull requesta

- [ ] `sprawdz --gra "..."` nie zgłasza błędów.
- [ ] Kwestie gracza nie zdradzają płci.
- [ ] Postacie mówią w swoim rodzaju.
- [ ] Nazwy zgadzają się ze [słownikiem](SLOWNIK.md). Nowe terminy są do niego dopisane.
- [ ] Nie ma plików gry ani eksportów.
- [ ] W opisie jest informacja, czy tekst był sprawdzony w grze.

## Po aktualizacji gry

1. Uruchom `sprawdz --gra "..."`. Wpisy ze zmienionym oryginałem dostaną komunikat „oryginał się zmienił”.
2. Popraw tłumaczenie i wpisz nowy skrót z kolumny `skrot_en`.
3. Zbuduj plik od nowa z aktualnej wersji gry. Nie używaj paczki zbudowanej dla starszej wersji, bo może w niej brakować nowych tekstów.
