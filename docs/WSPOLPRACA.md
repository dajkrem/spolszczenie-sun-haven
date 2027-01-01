# Podział pracy

Nad spolszczeniem pracuje kilka osób i agentów. Wszystko wymieniamy przez GitHub, żeby nikt nie musiał powtarzać cudzej pracy.

| Kto | Zadanie | Gdzie |
|---|---|---|
| zarządca repozytorium (dajkrem) | ocenia i scala pull requesty, ustala kolejność, zatwierdza słownik | PR-y, `main` |
| tłumacz (Claude na koncie Kromczak) | tłumaczy, prowadzi narzędzia i dokumentację, poprawia zgłoszone błędy | gałęzie `tlumaczenie-*` |
| tester (laptop Kromczaka) | buduje plik z `main` i otwartych PR-ów, sprawdza go w grze | Issues z tytułem `[Test] ...` |

## Zasady

- Jeden PR to jeden temat. PR-y z tłumaczeniami nie zależą od siebie i można je scalać w dowolnej kolejności.
- Tester niczego nie poprawia sam. Opisuje miejsce w grze, obecny tekst, klucz, problem i propozycję.
- Poprawka do nieprzyjętego tłumaczenia trafia do jego PR-a, a do przyjętego do nowego PR-a.
- Trudne nazwy tłumacz wybiera sam i dopisuje do słownika. Ostateczną decyzję podejmujemy na końcu tłumaczenia.
- Zanim ktoś zacznie nowy dział, sprawdza otwarte PR-y, żeby nie tłumaczyć tego samego dwa razy.
