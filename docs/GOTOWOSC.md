# Kiedy gra jest gotowa po polsku

Na prośbę Kromczaka z 1 stycznia 2027 r. tester daje mu znać, gdy uzna, że gra jest przetestowana i grywalna po polsku. Ten plik mówi, co to znaczy, i pokazuje, ile zostało.

Nie oglądamy 100% gry. Wszystkie teksty sprawdza automat (`narzedzia/autotest.py`), a w grze wystarczy zobaczyć każdy rodzaj ekranu i najważniejsze sceny.

## Warunki

Tester ogłasza gotowość dopiero wtedy, gdy wszystkie punkty są zaznaczone.

**Teksty**
- [x] Przetłumaczone są wszystkie wpisy używane w grze. Stan na 2 stycznia: 48 156 z 48 156.
- [x] `sprawdz --gra` nie pokazuje błędów, a wyniki `autotest.py` są przejrzane i nie ma w nich prawdziwych błędów ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308569951)).
- [x] Poprawione są błędy, które widzi każdy gracz: nazwy postaci nad dialogiem i angielskie kwestie w walce z Dynusem (#57), zły rodzaj u mieszkańców (#63) ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308748107)).

**Gra na postaci testowej**
- [x] Menu główne i zakładki: plecak, umiejętności, relacje, zadania, mapa, statystyki, ustawienia.
- [x] Nowa gra: kreator, wprowadzenie i pierwsze samouczki z klawiszami (#63).
- [x] Pierwsze dni po zadaniu Anne i pozostałe samouczki ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308569951)). Sceny i dni były wywoływane konsolą, a nie rozegrane po kolei.
- [x] Po jednym przykładzie: sklep (#63), tablica ogłoszeń (#20), list (#12), święto i ślub (#65), wyjście z postacią (pierwsza randka z Lynn, #8).
- [x] Nocna scena: Karish i Zaria ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8307719926)).
- [x] Okno nagrody („Bonus!”) ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308569951)).
- [x] Książki bez wielkich odstępów między słowami (#65, [wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8307719926)).
- [x] Główna fabuła: po kilka scen z każdego etapu (Sun Haven, Nel'Vari, Withergate, zakończenie, Wielkie Miasto, mroczne wody) (#31, [wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308569951)).
- [x] Gra działa z podmienionym `SunHaven.Core.dll`, a teksty z kodu są po polsku ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8307719926)).
- [x] Gra działa z podmienionym `data.unity3d` i paczkami, a teksty ze scen są po polsku ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8307719926)).
- [x] Nic ważnego nie jest ucięte i żaden tekst nie przeszkadza w dalszej grze (na wszystkich obejrzanych ekranach).

**Na koniec**
- [x] Poprawki z testów są sprawdzone w grze na wersji, którą wydajemy: `main` 4b4e557 ([wynik](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8#issuecomment-8308748107)).

## Co robi tester

1. Po każdym teście aktualizuje listę. Punkt zaznacza dopiero po sprawdzeniu w grze i podaje w PR albo gałęzi link do wyniku `[Test]`.
2. Gdy wszystkie punkty są zaznaczone, pisze do Kromczaka i tworzy zgłoszenie „[Gotowe] Gra jest grywalna po polsku” z wersją `main` i listą znanych drobnych błędów.
3. Jeśli po ogłoszeniu dojdą duże zmiany albo aktualizacja gry, odznacza punkty, których to dotyczy.

Podział bieżących testów jest w zgłoszeniu [#8](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8).
