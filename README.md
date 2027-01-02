# Sun Haven — spolszczenie

Poprawiamy polską wersję [Sun Haven](https://store.steampowered.com/app/1432860/Sun_Haven/) na Steam dla Windows. Tłumaczymy z angielskiego i sprawdzamy w grze, czy dialogi brzmią naturalnie, a napisy mieszczą się w oknach.

**Trwają prace i testy.** Nie ma jeszcze gotowej paczki do instalacji. Wersje dla graczy pojawią się w [wydaniach](https://github.com/dajkrem/spolszczenie-sun-haven/releases). Do gry będzie potrzebna własna kopia Sun Haven.

<!-- status:start -->
## Postęp prac

**48 156 z 48 156 unikalnych wpisów (100%)** jest już na gałęzi `main`. Wszystkie teksty są przetłumaczone. Teraz sprawdzamy je w grze i poprawiamy.

Stan na 2 stycznia 2027 r. dla wersji 3.1.3b. Liczymy każdy identyfikator tylko raz. Krótka nazwa i długi dialog mają tę samą wagę. Licznik obejmuje teksty dodane do projektu, także te, które czekają na test w grze.

| Dział w repozytorium | Wpisy na `main` |
|---|---:|
| [Przedmioty](tlumaczenie/przedmioty/) | 15 405 |
| [Dialogi](tlumaczenie/dialogi/) | 15 017 |
| [Fabuła](tlumaczenie/fabula/) | 7 562 |
| [Świat](tlumaczenie/swiat/) | 3 829 |
| [Zadania](tlumaczenie/zadania/) | 2 864 |
| [Interfejs](tlumaczenie/interfejs/) | 2 183 |
| [Postacie](tlumaczenie/postacie/) | 1 063 |
| [Poczta](tlumaczenie/poczta/) | 233 |

## Co już sprawdziliśmy

- [Menu, umiejętności, mapa, poczta i rozmowy z Lynn](https://github.com/dajkrem/spolszczenie-sun-haven/issues/12)
- [Dziennik zadań, tablica ogłoszeń, podróż pociągiem i kreator postaci](https://github.com/dajkrem/spolszczenie-sun-haven/issues/20)
- [Nel’Vari, Withergate i zakończenie gry](https://github.com/dajkrem/spolszczenie-sun-haven/issues/31) — sprawdzone sceny finału mieszczą się w oknach. Raport zawiera spoilery.
- [Wybrane rozmowy z Minosem i Dynusem oraz zakładki menu](https://github.com/dajkrem/spolszczenie-sun-haven/issues/57) — teksty sprawdzonych scen mieszczą się w oknach. Błędne nazwy niektórych postaci są już poprawione i czekają na ponowny test.
- [Mroczne wody i mapa Wielkiego Miasta](https://github.com/dajkrem/spolszczenie-sun-haven/issues/57#issuecomment-8292392436) — w jednej ze scen sprawdziliśmy pełną ścieżkę odpowiedzi. W oknie zadań gra ucinała końcówkę licznika dni. Krótszy licznik mieści się już przy sprawdzonej krótkiej nazwie.
- [Początek gry na nowej postaci](https://github.com/dajkrem/spolszczenie-sun-haven/issues/63) — sprawdziliśmy wprowadzenie, pierwsze samouczki, dwa sklepy i książkę w bibliotece. W części rozmów mieszkańcy używają niewłaściwych form gramatycznych.
- [Ślub z Lynn, Festiwal Ogrodów, omdlenie i książki](https://github.com/dajkrem/spolszczenie-sun-haven/issues/65) — teksty ślubu i sprawdzonych scen mieszczą się w oknach. Książki wymagają zmiany układu.

[Automatyczny test](https://github.com/dajkrem/spolszczenie-sun-haven/issues/57#issuecomment-8291775873) porównał z oryginałem 50 045 tekstów gry, w tym także starsze tłumaczenia spoza projektu. W naszych wpisach nie wykrył nowych błędów. Układ napisów i działanie okien sprawdzamy osobno w grze.

## Nad czym pracujemy

Gotowe są główna fabuła, zadania, poczta, menu i mapa, sklep z dodatkami, wszystkie przedmioty z opisami oraz teksty świata: festiwale, książki, muzeum i rozmowy z mieszkańcami tła. Gotowe są też dialogi wszystkich 25 postaci, z którymi można się związać, razem ze wspólnymi wyjściami i nocnymi scenami. Gotowe są też rozmowy wszystkich pozostałych mieszkańców i nazwy wyświetlane nad dialogami. Poprawiamy też układ książek, w których gra rozciąga odstępy między słowami.

W grze trzeba jeszcze sprawdzić m.in. rozmowy z mieszkańcami od Arnolda do Lyry, dialogi podczas świąt, sklep z dodatkami, wspólne wyjścia, ślub, nocne sceny i okno dodatkowej nagrody. Około 300 angielskich kwestii i powiadomień było zapisanych w kodzie gry, a nie w pliku językowym. Mają już polskie wersje, ale podmianę kodu trzeba jeszcze sprawdzić w grze.
<!-- status:end -->

[Ostatnie zmiany](https://github.com/dajkrem/spolszczenie-sun-haven/commits/main/) · [Otwarte PR-y](https://github.com/dajkrem/spolszczenie-sun-haven/pulls) · [Podział pracy](https://github.com/dajkrem/spolszczenie-sun-haven/issues/25) · [Plan testów](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8)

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
