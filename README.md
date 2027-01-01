# Sun Haven — spolszczenie

Poprawiamy polską wersję [Sun Haven](https://store.steampowered.com/app/1432860/Sun_Haven/) na Steam dla Windows. Tłumaczymy z angielskiego i sprawdzamy w grze, czy dialogi brzmią naturalnie, a napisy mieszczą się w oknach.

**Trwają prace i testy.** Nie ma jeszcze gotowej paczki do instalacji. Wersje dla graczy pojawią się w [wydaniach](https://github.com/dajkrem/spolszczenie-sun-haven/releases). Do gry będzie potrzebna własna kopia Sun Haven.

<!-- status:start -->
## Postęp prac

**23 369 z 48 156 unikalnych wpisów (48,53%)** jest już na gałęzi `main`. Do opracowania pozostaje 24 787 wpisów.

Stan na 1 stycznia 2027 r. dla wersji 3.1.3b. Liczymy każdy identyfikator tylko raz. Krótka nazwa i długi dialog mają tę samą wagę. Licznik obejmuje teksty dodane do projektu, także te, które czekają na test w grze.

| Dział w repozytorium | Wpisy na `main` |
|---|---:|
| [Przedmioty](tlumaczenie/przedmioty/) | 13 516 |
| [Fabuła](tlumaczenie/fabula/) | 4 971 |
| [Zadania](tlumaczenie/zadania/) | 2 864 |
| [Interfejs](tlumaczenie/interfejs/) | 965 |
| [Postacie](tlumaczenie/postacie/) | 781 |
| [Poczta](tlumaczenie/poczta/) | 233 |
| [Dialogi](tlumaczenie/dialogi/) | 39 |

## Co już sprawdziliśmy

- [Menu, umiejętności, mapa, poczta i rozmowy z Lynn](https://github.com/dajkrem/spolszczenie-sun-haven/issues/12)
- [Dziennik zadań, tablica ogłoszeń, podróż pociągiem i kreator postaci](https://github.com/dajkrem/spolszczenie-sun-haven/issues/20)
- [Nel’Vari, Withergate i zakończenie gry](https://github.com/dajkrem/spolszczenie-sun-haven/issues/31) — sprawdzone sceny finału mieszczą się w oknach. Raport zawiera spoilery.

## Nad czym pracujemy

Uzupełniamy opisy przedmiotów i przygotowujemy kolejne dialogi mieszkańców. W [PR #2](https://github.com/dajkrem/spolszczenie-sun-haven/pull/2) czeka 925 wpisów interfejsu. Przed scaleniem trzeba poprawić wyświetlanie samouczków i okna nagrody. Niektóre angielskie kwestie są zapisane bezpośrednio w kodzie gry i wymagają osobnego rozwiązania.
<!-- status:end -->

[Ostatnie zmiany](https://github.com/dajkrem/spolszczenie-sun-haven/commits/main/) · [Otwarte PR-y](https://github.com/dajkrem/spolszczenie-sun-haven/pulls) · [Podział pracy](https://github.com/dajkrem/spolszczenie-sun-haven/issues/25) · [Kolejka testów](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8)

## Jak pomóc

[Zgłoś błąd](https://github.com/dajkrem/spolszczenie-sun-haven/issues/new/choose) i podaj wersję gry, miejsce wystąpienia błędu, widoczny tekst oraz proponowaną poprawkę. Pomiń dane osobowe, zapisy rozgrywki i pliki gry.

Jeśli chcesz dołączyć do zespołu, przeczytaj [instrukcję dla współpracowników](CONTRIBUTING.md) i sprawdź, które fragmenty są już zajęte.

## Dokumentacja

- [Jak zabrać się do tłumaczenia](docs/JAK-TLUMACZYC.md)
- [Jak zbudowana jest gra i jej teksty](docs/USTALENIA.md)
- [Zasady tłumaczenia](docs/STYL.md)
- [Słownik](docs/SLOWNIK.md)
- [Jak pracujemy: zlecenia, testy i kolejka](docs/WSPOLPRACA.md)
- [Narzędzia i test w grze](narzedzia/README.md)

To niezależny projekt fanowski.
