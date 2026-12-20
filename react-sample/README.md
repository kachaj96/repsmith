# Repsmith - próbka React

Próbka przeróbki 0.23.0 na React + Vite. Trzy ekrany (Dziś, Trening, Timer przerwy) na przykładowych danych,
bez logiki aplikacji i bez zapisu. Oryginał w katalogu głównym jest nietknięty.

    npm install
    npm run dev            # http://localhost:5173/?screen=today|workout|timer&theme=light|dark
    npm run build && npm run shots -- /tmp/shots 2

## Założenia

- Jeden zestaw tokenów (`src/tokens.css`): każdy kolor to para `light-dark()`, komponenty nie wiedzą o motywie.
  Motyw idzie za systemem, `?theme=` albo `<html data-theme>` go wymusza.
- Grafit + jeden ciepły akcent (miedź). Akcent pełny tylko na głównym przycisku, rekordzie i serii-rekordzie.
  Zwykłe ukończone serie są neutralne.
- Liczby (kg, powtórzenia, czasy) w JetBrains Mono, tekst w Barlow (ta sama co w 0.23).
- Bez obramowań: karty oddziela tło i cień, listy oddziela odstęp.
- Akcje pod kciukiem w dolnym docku. Aktywna seria to duże steppery zamiast siatki pól + klawiatury.
- Ruch: 140-320 ms, `ease-out` i lekko sprężyste wejście rekordu. `prefers-reduced-motion` wyłącza animacje.
