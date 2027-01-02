# Jak zbudowana jest gra i jej teksty

Ustalone na plikach wersji Steam na Windows z 1 stycznia 2027 (Unity 2022.3.62f2). Podmiana pliku została potwierdzona w grze. Wyniki testów są na końcu.

## Budowa gry

Sun Haven działa na silniku Unity. Kod jest w zwykłych bibliotekach .NET (Mono), a nie w IL2CPP, więc można go przejrzeć na przykład w ILSpy.

| Plik lub folder | Zawartość |
|---|---|
| `Sun Haven_Data/StreamingAssets/aa/StandaloneWindows64/*.bundle` | prawie 22 tysiące paczek: każdy przedmiot, ozdoby na pory roku, nazwy miejsc. Część ma w sobie angielskie napisy |
| `Sun Haven_Data/data.unity3d` | sceny i zasoby podstawowe, w tym główny zasób `I2Languages` |
| `Sun Haven_Data/Managed/SunHaven.Core.dll` | logika gry: dialogi, zadania, interfejs |
| `Sun Haven_Data/Managed/I2Localization.dll` | wczytywanie języków i wyszukiwanie tekstów |
| `Sun Haven_Data/StreamingAssets/aa/catalog.json` | katalog Addressables: która paczka zawiera który zasób |
| `Sun Haven_Data/StreamingAssets/aa/StandaloneWindows64/` | około 22 tysięcy paczek: przedmioty, grafiki, czcionki i języki |

Droga tekstu na ekran:

1. Kod prosi o tekst kluczem, na przykład `RNPC.Lynn.Cycle01.D`.
2. I2 Localization szuka klucza w tabelach wczytanego języka.
3. Gra podmienia znaczniki, takie jak `XX`, i dzieli dialog na strony w miejscach `[]`.
4. TextMeshPro wyświetla tekst z formatowaniem.

## Gdzie są teksty

Każdy język ma osobny plik w `Sun Haven_Data/StreamingAssets/aa/StandaloneWindows64/`:

- `otherassets_assets_english.bundle`: oryginał,
- `otherassets_assets_polish.bundle`: obecne polskie tłumaczenie.

Gra wczytuje wybrany język klasą `I2.Loc.LanguageLoader` przez Addressables. W pliku jest osiem tabel tekstów I2 Localization:

| Tabela | Wpisy | Angielskie słowa | Zawartość |
|---|---:|---:|---|
| Items | 17 931 | 135 tys. | przedmioty, książki, część interfejsu |
| RNPCs | 9 895 | 186 tys. | dialogi postaci, z którymi można nawiązać romans |
| Cutscenes | 7 559 | 127 tys. | sceny fabularne |
| NPCs | 5 539 | 82 tys. | dialogi pozostałych postaci |
| World | 3 846 | 71 tys. | świat i obiekty |
| Quests | 2 864 | 46 tys. | zadania |
| UIAndMail | 2 117 | 30 tys. | interfejs, umiejętności, poczta |
| DLCStore | 294 | 11 tys. | sklep z dodatkami |

Część kluczy powtarza się w kilku tabelach, zawsze z tym samym tekstem. Unikalnych kluczy jest około 48 tysięcy. Narzędzie podmienia wszystkie wystąpienia.

## Jak wczytać nasze tłumaczenie

Wystarczy podmienić `otherassets_assets_polish.bundle`. Katalog Addressables ma dla niego `m_Crc: 0`, czyli gra nie powinna sprawdzać sumy kontrolnej. Mod ani BepInEx nie są potrzebne. Teksty zapisane w kodzie gry wymagają jeszcze podmiany `SunHaven.Core.dll`, a teksty zapisane w scenach podmiany `data.unity3d` (niżej).

Oryginał przywraca kopia zapasowa pliku albo sprawdzenie spójności plików w Steam. Aktualizacja gry może nadpisać spolszczenie.

## Czcionka

Plik źródłowy czcionki (`Gurajada-Regular`) zawiera wszystkie polskie litery. Atlas znaków jest dynamiczny, więc gra dorysowuje je w razie potrzeby.

Czcionka **nie ma** znaków: `„` `”` `–` `—` `…` `’` `♥` `™`. Kontrola odrzuca je automatycznie.

## Znaczniki

| Znacznik | Znaczenie |
|---|---|
| `[]` | następna strona dialogu |
| `XX` | imię postaci gracza |
| `PPP` | „mama” albo „tata”, gdy do gracza mówi jego dziecko |
| `1111`, `2222`, `3333`, `4444` | wartości wstawiane przez grę |
| `ITEM1`, `ITEMA`, `UNLOCK`, `KEYBIND` | wartości w opisach umiejętności |
| `{0}`, `{1}` | wartości wstawiane przez grę |
| `<color=...>`, `<i>`, `<sprite=...>` | formatowanie TextMeshPro |

Gra dokleja też własne fragmenty. Przykłady:

- `RequiresLevel`: za tekstem pojawia się liczba,
- `SkillLevelNotHighEnough`: za tekstem pojawiają się nazwa przedmiotu i wykrzyknik,
- `A.M.` i `P.M.`: stoją za godziną w formacie 12-godzinnym.

## Ograniczenia

- Nie znaleźliśmy znaczników płci postaci gracza. Trzeba pisać neutralnie (zobacz [STYL.md](STYL.md)).
- Część angielskich tekstów jest zapisana na stałe w `SunHaven.Core.dll`, na przykład `Right-Clicking` wstawiane za `KEYBIND`. Podmiana pliku językowego ich nie zmieni, robi to `narzedzia/kod_gry.py` (niżej).

## Co wyszło w testach w grze (#12)

- Podmiana jednego pliku działa. Polskie litery i znaczniki wyświetlają się poprawnie.
- W samouczkach gra wstawia spację po nazwie klawisza. Tekst po klawiszu nie może zaczynać się od przecinka: pisz "Naciśnij [klawisz] i otwórz mapę".
- Przyciski i podsumowanie dnia mają mało miejsca. Krótki tekst jest ważniejszy niż dosłowny, np. "ODBIERZ I ZAMKNIJ", "Dalej: E".
- Klucz `Chest` to zakładka tułowia w kreatorze postaci, a skrzynia to `Chest.Name`. W `sceny/teksty.json` ten sam angielski napis ma więc dwa tłumaczenia, zależnie od obiektu (dopisek `@nazwa`).

Tych napisów nie ma w pliku językowym, więc sama podmiana pliku ich nie zmieni: ekran "Zmień sterowanie", okno zgody przy zmianie języka, "Loading Scenes..", nagłówek "Food Stats", "Chest" w polu nazwy skrzyni, litery dni tygodnia w kalendarzu, przyciski SAME i ALL. Większość podmienia `narzedzia/sceny.py` (niżej).

## Co wyszło w testach fabuły (#31)

- W scenie z gryfem (`ANewHome4`) gra wstawia ikonę jagody, a nie jej nazwę. Nazwa musi być w tekście, a dwukropek przed ikoną jest zbędny.
- `Tooltips.Armor.Text`, `Tooltips.FishingNet.Text` i `Food.BuffDescription.02` mają w oryginale dosłowne `\n\n`, a samouczek pokazuje te znaki graczowi. Błąd widziano w grze tylko przy pierwszym z nich. Po polsku wstawiamy spację. Kontrola zna te trzy klucze (`DOSLOWNE_N` w `sunhaven.py`).
- `BonusReward` musi być krótki, inaczej łamie się i nachodzi na dopisek.
- Studnia życzeń: `ChildrenWishing.X.Y` to odpowiedź po zgodzie, a `.N` po odmowie. U Elyssii i Thoriana angielskie teksty są zamienione, dlatego polskie celowo nie odpowiadają oryginałowi pod tym samym kluczem.

## Angielskie teksty w kodzie gry

Podmienia je `narzedzia/kod_gry.py` na podstawie `kod/teksty.json`. Gra działa z podmienionym plikiem: uruchamia się, wczytuje postać i zapisuje dzień (#8). Zmianę pory roku trzeba jeszcze sprawdzić w grze.

- Przetłumaczone: nocne sceny Karisha i Zarii, rozmowa z Lynn (`LynnHangoutCutscene1`), gryf w `ANewHome4`, "I understand." u Nivary, "So tell me, XX." na łodzi, "Thanks!" u Amandy, pojedyncze odpowiedzi w innych scenach, powiadomienia, burzenie i ulepszanie budynków, kreator dziecka, `Right-Clicking` za `KEYBIND`.
- `ItemData` szuka w opisach słów "right click" i "left click", żeby wstawić ikonę pada. Po podmianie szuka "prawy przycisk" i "lewy przycisk", więc tak pisz w opisach przedmiotów.
- Pominięte: stare sceny, które zastąpiły nowsze wersje (`TrainIntroCutscene`, `IntroCutscene`, `LuciaCutscene`, `AnneCutscene`, `ConfrontingDynusCutscene1-5`, `JourneyToWithergateCutscene2-5`, `NelvariGate` i podobne). Nie ma pewności, że żadna nie jest używana. Jeśli ktoś zobaczy taką kwestię w grze, trzeba ją dopisać.
- Nazwy umiejętności w kilku powiadomieniach (np. "Farming") zostają angielskie, bo gra bierze je z nazw w kodzie. Porę roku na liście zapisów i przy sadzeniu skrypt podmienia osobno (`PORY_ROKU`).
- Podmieniony plik pokazuje polskie teksty w każdym języku gry.
- W kodzie nie ma "Kid" pod portretem dziecka ani większości napisów z listy w części o testach (#12). Są w scenach (niżej).

## Angielskie teksty w scenach i paczkach gry

Gra szuka tłumaczenia po kluczu wpisanym w scenie albo w przedmiocie. Gdy klucza brakuje albo ma literówkę, pokazuje angielski tekst zapisany obok, nawet jeśli w pliku językowym jest polski. Te teksty są w `Sun Haven_Data/data.unity3d` i w paczkach `*.bundle`. Podmienia je `narzedzia/sceny.py` na podstawie `sceny/teksty.json`. Gra uruchamia się z podmienionym plikiem i wczytuje nową postać.

- Przetłumaczone: ekran "Zmień sterowanie", okno zgody przy zmianie języka, nagłówek "Food Stats", "Chest" w nazwie skrzyni, litery dni tygodnia w kalendarzu, podpisy przejść i przedmiotów, tablice pamiątkowe, podpisy pod portretami ("Kid", "Bully"), 15 ksiąg Obserwatora Orphiela, dziennik z biura fabryki, pięć stron dziennika Xyli, pojedyncze odpowiedzi w rozmowach (np. pierwsza rozmowa z Clemmettem w Nel'Vari) i stare zadania, których gra już raczej nie daje.
- Nazwy techniczne zostają angielskie, bo po nich gra rozpoznaje postacie, wrogów i zakupy: `_npcName`, `enemyName`, `vendorName`, `npcToTurnInTo`, `m_Name`, `_name` w ustawieniach klawiszy. Polska nazwa trafia do osobnego pola.
- Beetle Boss i Tentacle nie mają klucza w pliku językowym, więc `sceny.py` zmienia samo `enemyName`. Gra szuka tych przeciwników po `enemySpawnerName`, a żadne zadanie ich nie liczy. Innym przeciwnikom nie zmieniaj `enemyName`, bo na nim stoi licznik pokonanych w zadaniach. Wpisuj im klucz w `keyEnemyName`.
- Przyciski SAME w oknach skrzyń to obrazki (klasa `Texture2D` w `sceny/teksty.json`), jeden raz w `data.unity3d` i drugi raz w dwóch paczkach `otherassets_assets_button_*`. `sceny.py` rysuje na nich TO SAMO w dwóch liniach. Przycisk ALL zostaje bez zmian: WSZYSTKO się na nim nie mieści (decyzja właściciela). Pełny opis ("Wyjmij wszystko") gra pokazuje w dymku.
- `Chest` to część zbroi ("Tułów"), a `Chest.Name` to skrzynia. Gra myli te klucze w kreatorze postaci i w nagłówku okna skrzyni, dlatego `sceny.py` zamienia je w `I2.Loc.Localize`.
- Lista miejsc obok mapy zmniejsza litery, gdy nazwa ma ponad ok. 22 znaki. Nie dopisuj do nazw "w Withergate".
- Po angielsku zostają nazwy klawiszy i myszy na ekranie "Zmień sterowanie", bo podaje je biblioteka `Rewired_Core.dll`.
- Ekran "Zmień sterowanie" używa innej czcionki, bez polskich liter. Pokazuje je zapasowa czcionka, w której `sceny.py` włącza dokładanie liter (`CZCIONKA`).
- Przedmioty postawione przez gracza (skrzynie, stoły, szafy, zwierzęta) gra bierze z paczek, a nie ze scen. Okno skrzyni stojącej w domu od początku gry i okno skrzyni z plecaka to dwa różne pliki, dlatego podmieniamy oba.
- Nazwy miejsc na mapie (`SceneSettings.formalSceneName`) nie mają kluczy. Gra dokleja je po "Obecnie tutaj: " i "miejsce: ", więc muszą być w mianowniku. Nazwę "Greenhouse" kod porównuje w `GreenhouseUtilities`, ale wszystkie szklarnie rozpoznaje wcześniej po nazwie sceny, więc można ją przetłumaczyć.
- Nie podmieniaj w paczkach: `CraftingTab.FilterBy` (filtr w stole), `Animal.animalName`, `decorationName` (zapis postępu). Napisy typu "Really long name" i "30 Minutes" to wartości zastępcze, gra wpisuje w ich miejsce własne.
- Podmieniony plik pokazuje polskie teksty w każdym języku gry.
