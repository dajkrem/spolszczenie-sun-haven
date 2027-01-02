# Sun Haven — spolszczenie

Poprawiamy polską wersję [Sun Haven](https://store.steampowered.com/app/1432860/Sun_Haven/) na Steam dla Windows. Tłumaczymy z angielskiego i sprawdzamy w grze, czy dialogi brzmią naturalnie, a napisy mieszczą się w oknach.

**Gra jest grywalna po polsku.** Potrzebna jest własna kopia Sun Haven w wersji 3.1.3b.

## Instalacja

**[Pobierz spolszczenie 1.0](https://github.com/dajkrem/spolszczenie-sun-haven/releases/download/v1.0/spolszczenie-sun-haven-1.0.zip)** (ZIP, 35 MB) · [Opis wydania](https://github.com/dajkrem/spolszczenie-sun-haven/releases/latest)

1. Zamknij grę i rozpakuj całe archiwum poza folderem gry, np. na pulpit.
2. Uruchom `Zainstaluj spolszczenie.cmd`. Instalator sam znajdzie grę w Steam. Jeśli Windows ostrzeże przed nieznanym wydawcą, wybierz „Więcej informacji”, a potem „Uruchom mimo to”.
3. Poczekaj kilka minut, aż pojawi się napis „Gotowe!”. Potrzeba około 2 GB wolnego miejsca na dysku.
4. Uruchom grę i w ustawieniach wybierz język polski.

Niczego nie trzeba doinstalowywać. Instalator tworzy polskie pliki z Twojej kopii gry i zachowuje oryginały, a zapisów gry nie rusza. Oryginalną wersję przywraca `Odinstaluj spolszczenie.cmd`. Jeśli po aktualizacji gry wrócą angielskie napisy, uruchom instalator jeszcze raz.

<!-- status:start -->
## Postęp prac

**48 156 z 48 156 unikalnych wpisów (100%)** jest już na gałęzi `main`. Wszystkie teksty są przetłumaczone, a [lista gotowości](docs/GOTOWOSC.md) jest zamknięta.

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
- [Wybrane rozmowy z Minosem i Dynusem oraz zakładki menu](https://github.com/dajkrem/spolszczenie-sun-haven/issues/57) — teksty sprawdzonych scen mieszczą się w oknach. Nazwy postaci nad dialogiem są poprawione.
- [Mroczne wody i mapa Wielkiego Miasta](https://github.com/dajkrem/spolszczenie-sun-haven/issues/57#issuecomment-8292392436) — w jednej ze scen sprawdziliśmy pełną ścieżkę odpowiedzi. W oknie zadań gra ucinała końcówkę licznika dni. Krótszy licznik mieści się już przy sprawdzonej krótkiej nazwie.
- [Początek gry na nowej postaci](https://github.com/dajkrem/spolszczenie-sun-haven/issues/63) — sprawdziliśmy wprowadzenie, pierwsze samouczki, dwa sklepy i książkę w bibliotece. Niewłaściwe formy gramatyczne w rozmowach są poprawione.
- [Ślub z Lynn, Festiwal Ogrodów, omdlenie i książki](https://github.com/dajkrem/spolszczenie-sun-haven/issues/65) — teksty ślubu i sprawdzonych scen mieszczą się w oknach. Układ książek jest już poprawiony.
- [Trzy rundy testów na pełnym zestawie plików](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308748107) — okna, książki, samouczki, nagrody, nocne sceny, po kilka scen z każdego etapu fabuły i Dynus.

[Automatyczny test](https://github.com/dajkrem/spolszczenie-sun-haven/issues/57#issuecomment-8291775873) porównał z oryginałem 50 045 tekstów gry, w tym także starsze tłumaczenia spoza projektu. W naszych wpisach nie wykrył nowych błędów. Układ napisów i działanie okien sprawdzamy osobno w grze.

## Nad czym pracujemy

Gotowe są główna fabuła, zadania, poczta, menu i mapa, sklep z dodatkami, wszystkie przedmioty z opisami oraz teksty świata: festiwale, książki, muzeum i rozmowy z mieszkańcami tła. Gotowe są też dialogi wszystkich 25 postaci, z którymi można się związać, razem ze wspólnymi wyjściami i nocnymi scenami. Gotowe są też rozmowy wszystkich pozostałych mieszkańców i nazwy wyświetlane nad dialogami.

Teksty zapisane w kodzie gry i w scenach też są po polsku, a gra działa z podmienionymi plikami. Nie wszystko dało się obejrzeć: w grze nie widzieliśmy jeszcze części zwykłych rozmów z mieszkańcami, końcówki walki z Dynusem i nazw dwóch potworów w walce. Te teksty sprawdził tylko automat. Jeśli coś brzmi źle, zgłoś to.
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
