# Jak Sun Haven wczytuje teksty

Ustalone na plikach wersji Steam na Windows z 1 stycznia 2027 (Unity 2022.3.62f2). Nie zostało to jeszcze sprawdzone w uruchomionej grze.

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

Wystarczy podmienić `otherassets_assets_polish.bundle`. Katalog Addressables ma dla niego `m_Crc: 0`, czyli gra nie powinna sprawdzać sumy kontrolnej. Mod ani BepInEx nie są potrzebne.

Oryginał przywraca kopia zapasowa pliku albo sprawdzenie spójności plików w Steam. Aktualizacja gry może nadpisać spolszczenie.

## Czcionka

Plik źródłowy czcionki (`Gurajada-Regular`) zawiera wszystkie polskie litery. Atlas znaków jest dynamiczny, więc gra dorysowuje je w razie potrzeby.

Czcionka **nie ma** znaków: `„` `”` `–` `—` `…` `’` `♥`. Kontrola odrzuca je automatycznie.

## Znaczniki

| Znacznik | Znaczenie |
|---|---|
| `[]` | następna strona dialogu |
| `XX` | imię postaci gracza |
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
- Część angielskich tekstów jest zapisana na stałe w `SunHaven.Core.dll`, na przykład `Right-Clicking` wstawiane za `KEYBIND`. Podmiana pliku językowego ich nie zmieni.
