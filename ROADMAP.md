# Repsmith – plan rozwoju

Autor: Adrian Drożdżyński

## v0.6.0 – zrobione
Na podstawie blueprintów Adriana: progresja, objętość, plany z kreatorem.

- **Kreator doboru planu**: 12 pytań, selektor zgodny z regułami blueprintu (zweryfikowany na 240 kombinacjach testowych i 8 przykładach). Wynik: plan główny, 2 warianty, przycinanie do czasu, blok dodatkowy 15/30 min, tryb oceny wysiłku, zamiany pod sprzęt i ograniczenia (plecy, bark, kolano, inne).
- **Biblioteka 25 planów**: Siła, Masa, Siła + masa, Start, Utrzymanie (2-5 dni, różne długości treningu).
- **Silnik progresji**: top set + backoff, liniowa, serie na RPE, minimalna dawka, podwójna progresja, serie na RIR. Podpowiedź ciężaru i powtórzeń na każdy trening z uzasadnieniem. e1RM z tabeli Tuchscherera.
- **Tryby wysiłku**: RIR/RPE, RPE max 8 (z sygnałem prędkości sztangi), ciężar z aplikacji (łatwo / zgodnie z planem / ciężko).
- **Seria kalibracyjna RPE** na bojach głównych, co najmniej raz na 6 tygodni.
- **Bloki i deload**: siła co 5. tydzień (ustawiane), blok masy 5 tygodni z narastaniem serii dla 2 partii, utrzymanie z przeglądem po 6 tygodniach.
- **Sygnały**: stagnacja, regres, zmęczenie, słabe samopoczucie, podejrzany rekord, puste serie. Dwa w tygodniu → propozycja deloadu (dla XL zejście planu niżej).
- **Objętość**: ciężkie serie z ostatnich 7 dni, strefy 4 / 10 / 20, ostrzeżenia o za dużej liczbie serii na jednym treningu, licznik serii w edytorze planu.

## v0.6.1 – zrobione
- Serie łączone (pary, trisety, giant sety): w planie i w trakcie treningu. Menu "Seria łączona…" albo przytrzymanie ćwiczenia, potem dotknięcie kolejnych. Przerwa dopiero po rundzie, czas treningu liczony bez przerw w środku.
- Poprawki układu: biblioteka planów (zawijanie tekstu), formularz serii kalibracyjnej.

## v0.6.2 – zrobione
- Edytor ćwiczenia w planie: powtórzenia jako Stałe / Zakres / AMRAP (dla ćwiczeń na czas i dystans: wartość albo zakres). Pola przyjmują tylko cyfry, z limitami; złe wartości blokują zapis z komunikatem.
- Intensywność: RPE, zakres RPE, % 1RM. 1RM wpisane ręcznie ma pierwszeństwo, inaczej najlepszy e1RM z 6 tygodni.
- Metoda progresji pilnuje zgodności: podwójna progresja wymaga zakresu, AMRAP i % 1RM przełączają na liniową.
- Silnik: zakres RPE liczony jako cel (nad górną granicą = za ciężko), w trybie "ciężar z aplikacji" dolny koniec zakresu. AMRAP: ciężar zostaje, zmieniasz go sam.
- Stare wpisy w planach naprawiane przy starcie aplikacji.

## v0.6.3 – zrobione
- Backoff: powtórzenia jako Jak top set / Stałe / Zakres.

## v0.6.4 – zrobione
- Nowy plan: najpierw wybór trybu. Prosty (serie, powtórzenia stałe lub zakres, przerwa, automatyczne podpowiedzi) albo zaawansowany (wszystko). Tryb zmienisz w menu planu, ustawienia zaawansowane zostają.

## v0.7.0 – zrobione
- Ekran Dziś bez planu: główny przycisk "Zacznij trening", ostatni trening z powtórzeniem, jedna karta o planach. Kreator i biblioteka żyją w Planach.
- Blokada wygaszania ekranu w trakcie treningu (Ustawienia: włącz/wyłącz).
- Przypomnienie o kopii zapasowej, trwały zapis danych w przeglądarce, data ostatniej kopii.
- Edycja, usuwanie i dodawanie serii w starych treningach.
- Kalkulator talerzy (kg i lb), ustawienia talerzy, gryfów i dostępnych ciężarów (hantle, kettle, maszyny, wyciągi). Sugestie ciężaru trafiają w to, co faktycznie masz.
- Kalendarz w Historii (miesiąc, statystyki, tygodnie z rzędu) i karta podsumowania do udostępnienia jako obraz.
- Wstęp przy pierwszym uruchomieniu, przycisk uwag (wymaga ustawienia FEEDBACK_EMAIL w app.js), testy w repozytorium (`tests/`, `sh tests/run.sh`).

## v0.8.0 – zrobione
- Cykl planu: powtarzany tydzień albo stała długość (2-24 tygodni). W stałej długości tydzień zalicza się po zrobieniu tylu treningów, ile dni ma plan; ręczne przesunięcie tygodnia.
- Deload per plan: brak, co N tygodni albo wybrane tygodnie; domyślnie serie -40%, ciężar -10%. Plany z kreatora zachowują swój deload (serie, bez cięcia ciężaru). Progresja po deloadzie liczy się od zwykłych tygodni.
- Edytor tygodni przy ćwiczeniu: serie, powtórzenia, %1RM albo RPE, backoff; generator fali; 0 serii = ćwiczenie pominięte w tygodniu. Podgląd tygodnia w planie.
- Trzy bloki siłowe w bibliotece (4, 8 i 12 tygodni, procenty 1RM), 12-tygodniowy kończy się testem 1RM i zapisem nowych maksów.
- "Skąd te liczby": objaśnienie liczenia serii, stref objętości i deloadu ze źródłami.

## Teraz: v0.8 – feedback od znajomych
Wysłać aplikację znajomym z siłowni, zebrać uwagi. Feedback może zmienić priorytety.

Do sprawdzenia w praktyce:
- czy progi sygnałów (5% regresu, 30% cięcia przy zmęczeniu) nie są za czułe,
- czy model czasu treningu (4,5 / 3,5 / 2,5 min na serię) zgadza się z realnymi treningami; docelowo zastąpić go zapisanymi czasami,
- czy podpowiedzi ciężaru dla hantli i maszyn pasują do realnych skoków ciężaru.

## v0.8.1 – zrobione
- iPhone: odstęp od notcha/wyspy i paska home (safe-area) na ekranach, w arkuszach i przy timerze przerwy.
- Dźwięk: odblokowanie audio przy pierwszym dotknięciu, tryb mediów na czas przerwy, głośniejsze odliczanie 3-2-1 i trzy tony na koniec, wybór głośności, przycisk Test dźwięku.

## v0.8.2 – zrobione
Poprawki po przeglądzie kodu.
- Zamiana ćwiczenia w trakcie treningu: zapisane serie zostają przy starym ćwiczeniu, reszta idzie do nowego, bez starej podpowiedzi ciężaru.
- Zakończenie lub odrzucenie treningu zatrzymuje timer i cichą pętlę audio. Timer przerwy dzwoni też poza ekranem treningu.
- Blok dodatkowy nie dubluje już ćwiczeń po zamianach.
- Service worker zapisuje tylko poprawne odpowiedzi i po 4 s bez sieci bierze kopię z pamięci.
- "Powtórz trening" zachowuje %1RM, serie łączone i tryb oceny wysiłku.
- Rekordy (PR) w późniejszych treningach przeliczają się po edycji lub usunięciu starego treningu.
- Import kopii sprawdza strukturę danych i schemat. Błąd zapisu w IndexedDB pokazuje ostrzeżenie.
- Mniejsze: dodanie serii po kalibracji, nazwa nowego dnia w planie.

## v0.9.0 – zrobione
- Dziennik biegów: przycisk "Zapisz bieg" na ekranie Dziś. Biegi są osobno od ćwiczeń, nie trafiają do biblioteki.
- Pola: nazwa, rodzaj (spokojny, długi), data (także wsteczna), dystans (km lub m, wynik zawsze w km z 2 miejscami), tempo, czas, tętno, ocena 1-10. Pola przyjmują tylko cyfry.
- Sprawdzanie zgodności: czas wpisany ręcznie musi pasować do dystansu i tempa, w przeciwnym razie błąd z dwoma szybkimi poprawkami (przelicz czas albo tempo).
- Historia: przełącznik Treningi | Biegi. Postęp: zakładka Biegi z dystansem tygodniowo, wykresami tempa i tętna, rekordami.
- Wcześniejsze treningi: data i czas trwania przy zakończeniu i edycji treningu, przycisk "Zapisz wcześniejszy trening" w Historii.
- Kopia zapasowa obejmuje biegi.
- Dalej: interwały i inne rodzaje biegów (model danych ma już pole rodzaju).

## v0.9.1 – zrobione
- Notatka do biegu (do 500 znaków), widoczna w historii biegów.

## v0.10.0 – zrobione
Spokojniejszy wygląd i momenty nagrody.
- Jeden akcent: pomarańcz tylko dla głównego przycisku, zaznaczenia nawigacji, wykonanej serii, rekordów i wykresów. Aktywne chipy i przełączniki są jasną powierzchnią, ocena treningu jest szara.
- Skala czcionek: 11 / 14 / 17 / 22 / 28 / 40 / 56 px. Duże litery tylko w nagłówkach i głównym przycisku.
- Dziś: nazwa dnia, tydzień jako kropki, lista ćwiczeń, jeden duży przycisk. "Pusty trening" i "Zapisz bieg" jako cichy rząd. Przypomnienie o kopii to wąska linia na dole.
- Trening: pusta notatka znika, dodatkowe akcje (metoda, kalibracja, talerze, zamiana, notatka) w menu "...". Karta rekordu (PR) pod nazwą ćwiczenia, różnica ciężaru względem ostatniego razu w podpowiedzi.
- Tryb skupienia (Ustawienia, domyślnie wyłączony): otwarte tylko bieżące ćwiczenie, po skończeniu przechodzi do następnego.
- Tryb spokojny (Ustawienia, domyślnie wyłączony): bez wibracji, animacji nagród i ekranu podsumowania.
- Po treningu ekran podsumowania: rekordy albo objętość z porównaniem do ostatniego razu, kreski tygodnia jak w logo, seria tygodni. Po biegu krótkie podsumowanie z tempem na tle średniej z 30 dni.
- Historia: jeden przełącznik (Treningi | Biegi), kalendarz i dodawanie jako ikony. Postęp: jeden duży wynik na ćwiczenie, rekordy, objętość i ostatnie rekordy zwinięte.
- Plan: akcje wiersza w menu "...", ustawienia planu i objętość zwinięte. Ustawienia w sekcjach.

## v0.10.1 – zrobione
- Ikona notatki przy każdym ćwiczeniu na treningu (z kropką, gdy notatka istnieje).
- Kolumna "Poprzednio" pokazuje też RPE z poprzedniego razu, jeśli było wpisane.

## v0.10.2 – zrobione
- iPhone: rest timer nie zatrzymuje już muzyki z innych aplikacji. Cicha pętla audio (tryb odtwarzania) jest teraz opcją "Mimo trybu cichego" w Ustawieniach, domyślnie sygnał miesza się z muzyką.

## v0.10.3 – zrobione
- Nowy plan w bibliotece (Bloki siłowe): **Bench + góra, 12 tyg.** Poniedziałek ciężki bench, środa OHP/plecy/nogi, piątek wariant benchu i ręce, test 1RM w tygodniu 12. Ćwiczenia dodatkowe w niskich zakresach (6-8) z podwójną progresją, izolacje wyżej, superserie. Back-offy na 93% top setu z większą liczbą powtórzeń, taper bez ciężkiego spoto, rozgrzewka dolnych pleców w notatce pierwszego ćwiczenia.
- Plan z biblioteki zachowuje superserie (pole `group` było gubione przy budowaniu szablonu).
- Edytor tygodni nie kasuje już nadpisań powtórzeń i % backoffu z tygodniowej tabeli planu.

## v0.10.4 – zrobione
Pomysły z przeglądu innej aplikacji do treningów, bez zmiany wyglądu (jeden akcent zostaje).
- Karta ćwiczenia w treningu: sprzęt pod nazwą i neutralny znacznik głównej partii.
- Menu serii (dotknij nazwy serii): zwykła seria albo rozgrzewka, "do upadku" (ustawia RPE 10, jeśli puste), drop set, notatka do serii, usunięcie serii (przy ćwiczeniach jednostronnych obu stron). Znaczniki widać przy serii.
- Drop set nie liczy się do rekordów, e1RM, podpowiedzi ciężaru ani sygnału zmęczenia.
- Ikona historii na karcie ćwiczenia: ostatnie 5 treningów z tym ćwiczeniem (serie, RPE, upadek, drop), ostatnie e1RM i skrót do pełnego postępu.

## v0.24.0 – zrobione
- 0.22.0 i 0.23.0 połączone, „wstecz” na Androidzie, alarm końca przerwy i automatyczna kopia w APK, nowe ekrany Dziś, Plany, Dziennik i Siła.
- Do sprawdzenia na telefonie: alarm przy zablokowanym ekranie (oszczędzanie baterii u Xiaomi, Samsunga itp.) i kopia po ponownej instalacji.

## v0.18.0 – zrobione
- Rework ekranu treningu: pasek narzędzi, zwijane kafle, tabela serii, konsola serii (A + C z prototypu redesignu).
- Do decyzji: ekran główny i nawigacja w nowym stylu (4 zakładki, Postęp razem z Historią), wymiana ćwiczeń z miniaturami.

## v0.17.0 – zrobione
- Widok treningu Prosty/Zaawansowany jako zestawy czterech przełączników (przerwa, podpowiedzi, wskazówki, media).
- Przebudowa kafla ćwiczenia i wiersza serii, zachowanie przy klawiaturze i dużej czcionce.

## v0.16.0 – zrobione
- Media w bibliotece ćwiczeń (podgląd, dodawanie, edycja).
- Eksport jednego planu do pliku i import jako nowy plan (bez danych osobistych, opcjonalnie ze zdjęciami).

## v0.15.0 – zrobione
- Kompaktowa skala tekstu (zatwierdzony mockup), opis serii pod nazwą na ekranie Dziś.
- Zdjęcia i linki do wideo per ćwiczenie: podgląd w treningu, edycja, kopia zapasowa, import paczki zdjęć.

## v0.14.0 – zrobione (etap 1)
Plan "Bench Priority (HARDSET), fala 4 tyg." w bibliotece planów.
- Cykl 4 tygodni, 3 treningi (Pn, Śr, Pt), 35 serii, powtarzany bez końca. Wyciskanie w układzie fali z kilogramami z bazy fali (WB), akcesoria według zwykłych zasad.
- Baza z zaliczonego 1RM (w dół do kroku) albo z e1RM (x 0,975, w dół do kroku, hipoteza). Seria kontrolna AMRAP w piątek tygodnia 3, po tygodniu 4 propozycja nowej bazy (reguły 1-6, baza sama nie spada) i ręczna zmiana.
- Do zrobienia (etap 2): korekty w trakcie cyklu ("za lekko" 2,5 i 5%, "za ciężko"), arkusz porównywalności serii kontrolnej, moduł Zawody i Test 1RM z terminarzem pod datę, obsługa opuszczonych treningów specyficzna dla fali.

## Później
- Szacowanie MEV/MRV z danych użytkownika (blueprint objętości, sekcja 6).
- Kalibracja jako korekta podpowiedzi RPE ("zwykle kończysz 1,5 powt. dalej").
- v0.7: runda feedbacku.
- Decyzja: Google Play (opakowanie PWA), konta, synchronizacja, płatne funkcje.
