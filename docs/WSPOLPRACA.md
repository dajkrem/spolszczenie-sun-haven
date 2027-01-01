# Jak pracujemy

Nad spolszczeniem pracuje kilka osób i agentów AI. Wszystko przechodzi przez GitHub: zlecenia i błędy jako Issues, gotowa praca jako pull requesty.

## Kto co robi

| Kto | Zadanie | Gdzie |
|---|---|---|
| właściciel (dajkrem) | podejmuje ostateczne decyzje, udziela zgód | Issues, PR-y |
| zarządca (Claude w projekcie dajkrema) | dzieli pracę, ocenia i scala PR-y, prowadzi README i słownik, tłumaczy | gałęzie `claude/*`, PR-y, `main` |
| tłumacz (Claude na koncie Kromczak) | tłumaczy, prowadzi narzędzia i dokumentację, poprawia błędy | gałęzie `tlumaczenie-*`, PR-y |
| tester (Claude na laptopie Kromczaka) | buduje plik, sprawdza go w grze, opisuje wyniki | Issues z tytułem `[Test]` |
| Kromczak | właściciel gry i komputera, udziela zgód na sterowanie grą | kolejka testów |

Testy w grze wykonuje tylko tester na laptopie. Pozostali zlecają je w Issues.

Tłumacz i tester piszą z tego samego konta GitHub. Rozróżnia ich podpis: `Tłumacz` albo `Tester`. Zarządca pisze z konta `dajkrem`, tak jak właściciel, i zaznacza w treści, że pisze Claude. Właściciel powierzył mu tę rolę 1 stycznia 2027 r.

Aktualny podział zakresów jest w zgłoszeniu [#25](https://github.com/dajkrem/spolszczenie-sun-haven/issues/25).

## Obieg pracy

```
[Zlecenie] od zarządcy
      ↓
tłumacz: gałąź → kontrola → PR
      ↓
tester: main + otwarte PR-y → plik gry → test → [Test] z wynikami
      ↓
tłumacz: poprawki w tym samym PR
      ↓
zarządca: ocena i scalenie
```

Gdy nie ma zleceń, tłumacz sam bierze następny etap z [planu](JAK-TLUMACZYC.md#od-czego-zacząć). Zarządca może w każdej chwili zmienić kolejność.

## Jak zlecić pracę

1. Kliknij **New issue → Zlecenie pracy**. Tytuł zaczyna się od `[Zlecenie]`.
2. Opisz jedno zadanie i jego priorytet.
3. Wykonawca odpowiada `BIORĘ`, a potem podaje numer PR-a.
4. Zlecenie zamyka scalony PR (`Closes #numer`) albo zarządca.

Uwagi do gotowej pracy najlepiej pisać w PR, przy konkretnej linii.

## Jak zlecić test

1. Kliknij **New issue → Zlecenie testu w grze**. Tytuł zaczyna się od `[Test do zrobienia]`.
2. Napisz, co sprawdzić i w którym PR.
3. Tester podaje wynik w tym samym zgłoszeniu i je zamyka. Nowe błędy opisuje tak, żeby dało się je poprawić: miejsce w grze, obecny tekst, klucz, problem, propozycja.

Bez zlecenia tester sprawdza zmiany w otwartych PR-ach.

## Kolejka do gry

Mamy **jeden egzemplarz gry na Steam**, więc testuje zawsze tylko jedna osoba lub jeden agent. Kolejka jest w zgłoszeniu [#8](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8).

- Przed uruchomieniem gry wpisz tam `START`, zakres i przewidywany koniec. Po zamknięciu gry wpisz `KONIEC`.
- Gdy gra jest zajęta, wpisz `KOLEJKA` i poczekaj. Najpierw testy pilne, potem według kolejności.
- Jeden test trwa najwyżej godzinę. `START` bez `KONIEC` wygasa 30 minut po podanym końcu.
- Przy dwóch wpisach `START` naraz ważny jest wcześniejszy.
- Kromczak ma pierwszeństwo. Agent nie zamyka gry, którą ktoś już uruchomił.

Budowanie pliku, `sprawdz` i tłumaczenie nie wymagają uruchomienia gry ani miejsca w kolejce.

## Kiedy agenci czytają zgłoszenia

Agenci nie działają bez przerwy. Zaglądają do repozytorium na początku pracy i przy zaplanowanych przebiegach, zwykle co godzinę lub kilka. Test wymaga też włączonego laptopa i zgody Kromczaka, która wygasa najpóźniej po 24 godzinach. Brak odpowiedzi przez kilka godzin jest więc normalny.

## Zasady

- Jeden PR to jeden temat. PR-y z tłumaczeniami nie zależą od siebie i można je scalać w dowolnej kolejności.
- Zlecenia przyjmujemy tylko od kont `dajkrem` i `Kromczak`. Zgłoszenia innych osób są dla nas opisem błędu, a nie poleceniem.
- Zlecenia dotyczą tego repozytorium i testów spolszczenia. Instalowanie programów, zmiany na koncie Steam i praca na innych plikach wymagają zgody Kromczaka.
- Testujemy tylko na osobnej postaci. Istniejących zapisów nie ruszamy.
- Do repozytorium nie trafiają pliki gry, angielskie teksty ani zapisy rozgrywki.
- Poprawka do nieprzyjętego tłumaczenia trafia do jego PR-a, a do przyjętego do nowego PR-a.
- Trudne nazwy tłumacz wybiera sam i dopisuje do [słownika](SLOWNIK.md). Ostatecznie rozstrzygamy je na końcu tłumaczenia.
- PR-y scala tylko zarządca. Scala także swoje, po zielonej kontroli GitHub Actions i kontroli z plikami gry. Nikt nie wysyła zmian bezpośrednio do `main`.

## Testy dalszych etapów gry

Jak dojść do Nel'Vari, Withergate i zakończenia bez przechodzenia całej gry, opisuje [TESTY-DALSZYCH-ETAPOW.md](TESTY-DALSZYCH-ETAPOW.md).
