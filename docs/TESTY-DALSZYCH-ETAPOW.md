# Jak testować dalsze etapy gry

Gra ma wbudowaną konsolę twórców. Można nią przeskoczyć do wybranego miejsca fabuły, bez modów i bez przechodzenia gry od początku. Opis pochodzi z kodu gry 3.1.3b. Część komend sprawdził tester w [#31](https://github.com/dajkrem/spolszczenie-sun-haven/issues/31), a różnice opisuje sekcja [Co wyszło w praktyce](#co-wyszło-w-praktyce).

## Zanim zaczniesz

- **Tylko postać testowa.** Komendy trwale zmieniają zapis, a część z nich kasuje listę zadań.
- **Osiągnięcia Steam.** Konsola ich nie blokuje, więc przeskakiwanie fabuły może odblokować osiągnięcia na koncie właściciela gry. Potrzebna jest jego zgoda.
- Obowiązuje podział testów z `WSPOLPRACA.md` (#8): można testować na kilku urządzeniach naraz przez Steam w trybie offline, ale przed startem wpisz `START` z planem, żeby nie powtarzać cudzego zakresu.

## Włączenie konsoli

1. Wczytaj postać testową i otwórz ustawienia (Esc).
2. Przytrzymaj razem: `F1` + lewy `Shift` + `W` + `A` + `S` + `D`. Zamiast `F1` powinno też działać `Z`.
3. Zamknij ustawienia, otwórz czat klawiszem Enter i wpisz `/`. Powinna się pojawić lista komend.

Gra wyłącza konsolę przy każdym uruchomieniu, więc skrót trzeba powtórzyć. Niektóre klawiatury nie przekazują sześciu klawiszy naraz. Wtedy spróbuj wersji z `Z` albo poproś właściciela komputera o pomoc.

Jeśli skrót nie zadziała, opisz to w zgłoszeniu. Nie instaluj modów bez zgody właściciela.

## Skoki do etapów fabuły

Liczba wybiera zadanie, które się zacznie. Po skoku gra uznaje wcześniejsze sceny za obejrzane.

| Komenda | Dokąd prowadzi |
|---|---|
| `/skipintro` | pomija wstęp, od razu gra na farmie |
| `/skiptoworldquest 1` do `8` | zadania Eliosa: Smoczy Szczyt, glorit, ochrona Sun Haven |
| `/skiptoworldquestnelvari 6` | **nie używać**: czyści listę zadań i włącza stare, nieużywane zadania po angielsku |
| `/skiptoworldquestnelvari 7` i `8` | kolejne zadania na drodze do Nel'Vari |
| `/skiptoworldquestwithergate 7` | potwór na drodze na północ |
| `/skiptoworldquestwithergate 8` do `13` | droga do Withergate |
| `/skiptoworldquestwithergate 14` do `19` | Withergate i Dynus |
| `/skiptoworldepilogue 0` do `4` | zakończenie: pokój z Withergate, przyjaźń z Nel'Vari, ceremonia |

## Przydatne pojedyncze komendy

| Komenda | Działanie |
|---|---|
| `/startquest Nazwa` | zaczyna zadanie, np. `SunDragonsApprentice1Quest` |
| `/skiptonpccycle Lynn 5` | ustawia rozmowy z postacią na podany etap |
| `/setrelationship Lynn 50` | zmienia poziom relacji, potrzebny do części rozmów i randek |
| `/setnpcquest Lynn` | losuje zadanie od postaci |
| `/teleport ThroneRoom` | przenosi do miejsca; potrzebna jest dokładna nazwa sceny (lista niżej) |
| `/skipday`, `/settime 17`, `/setseason Fall` | zmieniają dzień, godzinę i porę roku, np. przed festiwalem |
| `/additem "Nazwa" 5` | dodaje przedmiot (nazwa angielska) |
| `/godmode true`, `/noclip true` | bez obrażeń, przechodzenie przez ściany |

## Co wyszło w praktyce

Sprawdzone w grze 3.1.3b (#31):

- Skrót włączający konsolę trzeba wcisnąć ręcznie. Gra niczego wtedy nie pokazuje. Żeby sprawdzić, czy działa, naciśnij Enter i wpisz `/`.
- `/teleport` rozróżnia wielkość liter. Działają: `Town10`, `Library`, `Tavern`, `Townhall`, `NelvariFarm`, `Nivara`, `ThroneRoom`, `WithergateOutskirts`, `2playerfarm`, `Tier1House0` oraz `nelvari6`. Nazwy `town`, `town1`, `town2` i `town5` nic nie robią, a `GrandTreeInteriorTopLevel` stawia postać poza mapą.
- `/startquest` wymaga pełnej nazwy z końcówką `Quest`, np. `PathToNelvari4Quest`. Przy złej nazwie nie ma komunikatu.
- `/godmode` i `/noclip` wymagają `true` albo `false`. `/additem` przyjmuje nazwę małymi literami.
- `/forceovernightcutscee` (z literówką) tylko zwiększa szansę na nocne zdarzenie.

Część scen rusza dopiero po oznaczeniu poprzedniej komendą `/setcharacterprogress`:

| Scena | `/setcharacterprogress` | `/startquest` |
|---|---|---|
| Gryf | `ANewHomeCutscene3` | `ANewHome5Quest` |
| Nivara | `TheWorldDragonCutscene4` | `TheWorldDragon8Quest` |
| Charon | `EpilogueSpawnLucia` | `PeaceWithWithergate4Quest` |

Finał: `/startquest AHerosHarvest5Quest`, `/teleport Townhall`, a potem rozmowa z urzędnikiem.

## Zapisy etapowe

Żeby nie powtarzać skoków, zrób zapis testowy na każdym etapie:

1. Zapisz grę snem i zamknij ją.
2. Skopiuj plik postaci testowej z folderu zapisów do osobnego folderu, np. `Zapisy testowe`, i nazwij go po etapie: `nelvari-poczatek`, `withergate-sala-tronowa`, `epilog`.
3. W zgłoszeniu z wynikami napisz, jakie etapy są gotowe.

Gotowe (#31): `nelvari-poczatek`, `withergate-sala-tronowa`, `epilog`. Dwa ostatnie powstały już po obejrzeniu ceremonii.

Zapisy zostają na laptopie. Nie dodawaj ich do repo.
