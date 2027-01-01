# Zasady tłumaczenia

## Płeć postaci gracza

Gra nie mówi nam, jakiej płci jest postać. Nie pisz `zrobiłeś`, `zrobiłaś` ani `zrobiłeś/aś`. Zmień zdanie:

| Zamiast | Lepiej |
|---|---|
| Złapałeś rybę | Złowiono rybę |
| Czy chciałbyś się przespać? | Chcesz iść spać? |
| Jestem pewien, że... | Na pewno... |
| Cieszę się, że przyszedłeś | Cieszę się, że cię widzę |

To samo dotyczy kwestii wypowiadanych przez gracza (klucze `.O1`, `.O2a` itd.). Postacie niezależne mają swoją płeć: sprawdź ją w [słowniku](SLOWNIK.md).

Opisy zadań gracz czyta jako własne notatki. Pisz je w czasie teraźniejszym albo bezosobowo: `Muszę wrócić do Lucii`, `Czas ruszać`, a nie `Powinienem wrócić`.

## Język

- Pisz tak, jak mówią Polacy. Nie przekładaj słowo w słowo.
- Żart zastąp żartem, który działa po polsku.
- Zachowaj charakter postaci: Lynn jest nieśmiała, Solon szorstki, mieszkańcy Withergate zgryźliwi.
- Do gracza zwracamy się na „ty”.

## Zapis

- Wielka litera tylko na początku nazwy: `Miedziany kilof`, nie `Miedziany Kilof`.
- Nazwy ras i nazwy własne wielką literą: `Elf`, `Anioł`, `Smok Księżyca`.
- Cudzysłów prosty `"`, zwykły łącznik `-`, trzy kropki `...`. Innych nie ma w czcionce gry.
- Liczby z przecinkiem dziesiętnym: `0,5`. Wyjątek: liczby zawierające znacznik, na przykład `0.2222`.
- Przy wstawianych liczbach unikaj odmiany: `Dni do dojrzenia: 1111`, nie `Dojrzeje za 1111 dni`.

## Format plików

Tłumaczenia są w `tlumaczenie/`, w plikach JSON podzielonych tematycznie:

```json
{
  "Potato.Name": {
    "en": "1a2b3c4d",
    "pl": "Ziemniak"
  }
}
```

- `en` to skrót oryginału, a nie jego treść. Dzięki niemu kontrola wykryje, że po aktualizacji gry zmienił się tekst.
- `pl` to tłumaczenie.
- Jeden klucz może wystąpić tylko raz w całym projekcie.

Angielskich tekstów gry nie dodajemy do repozytorium. Skrót i oryginał znajdziesz w plikach CSV po wykonaniu polecenia `eksport`.
