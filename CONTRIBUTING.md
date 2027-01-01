# Jak dołączyć do pracy

## Najpierw GitHub

Zanim zaczniesz, sprawdź [ostatnie zmiany na main](https://github.com/dajkrem/spolszczenie-sun-haven/commits/main/), [otwarte PR-y](https://github.com/dajkrem/spolszczenie-sun-haven/pulls), [gałęzie](https://github.com/dajkrem/spolszczenie-sun-haven/branches) i [Issues](https://github.com/dajkrem/spolszczenie-sun-haven/issues). Przejrzyj pliki i ostatnie komentarze dotyczące zadania. To samo zrób przed publikacją. Na main może jeszcze nie być gotowych zmian z PR-ów.

W pełnym klonie repozytorium możesz użyć Git i Node.js 22 lub nowszego, bez instalowania pakietów.

```sh
node narzedzia/zakresy.mjs
node narzedzia/zakresy.mjs RNPC.Lynn.Cycle01
node narzedzia/zakresy.mjs --pr 4
```

Pierwsze polecenie pokazuje bieżący stan repozytorium. Drugie wyszukuje fragment klucza. Ostatnie sprawdza kolizje wybranego otwartego PR-a. Numer 4 to przykład. Błąd API 403 oznacza zwykle wyczerpany limit zapytań bez logowania (60 na godzinę z jednego adresu IP): spróbuj później. W środowisku z serwerem proxy ustaw `NODE_USE_ENV_PROXY=1`. Narzędzie odczytuje publiczne API i pobiera obiekty Git do lokalnego repozytorium. Nie przełącza gałęzi i nie zmienia plików roboczych.

| Kod wyjścia | Znaczenie |
|---|---|
| 0 | Brak wykrytej kolizji w sprawdzanym zakresie. |
| 1 | Kontrola niepełna. Sprawdź dostęp, stan gałęzi i pliki ręcznie. |
| 2 | Kilka gałęzi zmienia to samo ID albo równocześnie zmieniło się ono na main. |

Narzędzie porównuje klucze z ich stanem we wspólnym przodku. Uwzględnia zmiany, usunięcia i przeniesienia między plikami. Pokazuje również gałęzie bez PR, które mogą być nieaktualne. Brak trafienia nie oznacza rezerwacji. Sprawdź też uzgodnienia z Issues, komentarze i nieopublikowane zadania zespołu. Zmiany lokalne przed pierwszym pushem porównaj z wynikami wyszukiwania po prefiksie.

## Gałąź i pull request

1. Wybierz wolny zakres. Po uzgodnieniu zadania z opiekunem odnotuj w jego Issue `BIORĘ`, zakres ID i gałąź. Jeśli zakres jest zajęty, uzgodnij podział z autorem. Uwagi do otwartej propozycji zgłaszaj w jej PR.
2. Bez prawa zapisu utwórz [własny fork](https://github.com/dajkrem/spolszczenie-sun-haven/fork). W przykładzie zastąp LOGIN nazwą konta, a nazwę gałęzi dopasuj do zadania.

```sh
git clone https://github.com/LOGIN/spolszczenie-sun-haven.git
cd spolszczenie-sun-haven
git remote add upstream https://github.com/dajkrem/spolszczenie-sun-haven.git
git fetch upstream main
git switch -c tlumaczenie-moj-temat --no-track upstream/main
```

3. Jeśli pracujesz w głównym repozytorium, użyj własnej gałęzi utworzonej z aktualnego `origin/main`. Nie zmieniaj gałęzi współpracownika. Wysyłaj jeden temat na PR.
4. Użyj formatu z [PR #1](https://github.com/dajkrem/spolszczenie-sun-haven/pull/1). W `tlumaczenie/<dział>/<temat>.json` każdy klucz ma obiekt z polami `en` (8 znaków skrótu z eksportu) i `pl` (polska propozycja). Nie dodawaj tekstów angielskich, eksportów, zapisów ani paczek gry.
5. Zapoznaj się z instrukcją, stylem i słownikiem. Do czasu scalenia PR #1 znajdziesz je w [dokumentacji zespołu](https://github.com/dajkrem/spolszczenie-sun-haven/tree/narzedzia-i-dokumentacja/docs). Po scaleniu korzystaj z bieżących plików w `docs/`. Jeśli masz narzędzia z PR #1, uruchom `python narzedzia/sunhaven.py sprawdz`. Mając lokalną grę, dopisz `--gra "ścieżka do Sun Haven"`. Kontrola zakresów tylko uzupełnia ten test.
6. Odśwież stan GitHuba. Dodaj do indeksu wyłącznie własne pliki, sprawdź `git diff --cached --check` i `git diff --cached`, zrób commit i wyślij gałąź poleceniem `git push -u origin HEAD`.
7. Otwórz **Compare & pull request** do `dajkrem/spolszczenie-sun-haven:main`. Podaj numer zadania, zakres, testy i zależności. Poprawki do tego PR wysyłaj na tę samą gałąź. O scaleniu decyduje opiekun.

Testy w grze uzgodnij w [kolejce #8](https://github.com/dajkrem/spolszczenie-sun-haven/issues/8). Samo sprawdzenie zakresu nie wymaga uruchamiania gry. Testy narzędzia uruchomisz przez `node narzedzia/zakresy.test.mjs`.
