# Repsmith v0.24.1

Autor: Adrian Drożdżyński

Dziennik treningowy jako PWA. Działa offline, dane trzyma lokalnie na telefonie (IndexedDB), bez kont i serwera.

## Wdrożenie na GitHub Pages (ok. 10 minut, za darmo)

1. Załóż konto na github.com, jeśli go nie masz.
2. Kliknij **New repository**, nazwij je np. `repsmith`, ustaw **Public**, utwórz.
3. Na stronie repozytorium kliknij **uploading an existing file** i przeciągnij **całą zawartość** tego folderu (`index.html`, `app.js`, `plans.js`, `blocks.js`, `gear.js`, `coach.js`, `runs.js`, `bodymap.js`, `app.css`, `sw.js`, `manifest.webmanifest`, foldery `data` i `icons`). Zatwierdź **Commit changes**.
4. Wejdź w **Settings → Pages**. W **Source** wybierz **Deploy from a branch**, branch `main`, folder `/ (root)`, **Save**.
5. Po 1–2 minutach aplikacja będzie pod adresem `https://<twoj-login>.github.io/repsmith/`.

## Instalacja na Androidzie

1. Otwórz ten adres w Chrome.
2. Menu (trzy kropki) → **Zainstaluj aplikację** albo **Dodaj do ekranu głównego**.
3. Repsmith pojawi się jak zwykła aplikacja, z ikoną, bez paska przeglądarki, działa bez internetu.

Ten sam link wysyłasz znajomym.

## Instalacja na iPhonie

1. Otwórz link w **Safari** (na iOS 16.4+ działa też Chrome).
2. Przycisk **Udostępnij** → **Dodaj do ekranu początkowego**.
3. Uruchamiaj zawsze z ikony na ekranie, nie z przeglądarki. Dane aplikacji z ikony nie są czyszczone automatycznie, dane strony otwieranej w Safari mogą zniknąć po kilku tygodniach nieużywania.

Ograniczenia iOS: brak wibracji na koniec przerwy, brak dźwięku przy zablokowanym ekranie i po zminimalizowaniu appki. Od v0.10.2 sygnał przerwy domyślnie nakłada się na muzykę z innych aplikacji (Spotify itp.) i jej nie zatrzymuje, ale przełącznik trybu cichego go wycisza. W Ustawieniach → Dźwięk możesz wybrać "Mimo trybu cichego": sygnał słychać zawsze, ale iPhone może zatrzymać muzykę na czas przerwy. Sprawdź przyciskiem **Test dźwięku**.

## Aktualizacja

Podmień zmienione pliki w repozytorium. Przy kolejnym otwarciu z internetem aplikacja pobierze nową wersję. Po każdej zmianie podbij `CACHE` w `sw.js` (np. `repsmith-v0.10.3`).

## Sprawdzenie wersji

Ustawienia → na dole numer wersji. Jeśli po aktualizacji widać starą: zamknij aplikację całkowicie (z listy ostatnich aplikacji) i otwórz ponownie z internetem.

## Aplikacja na Androida (APK), od v0.11.0

Ten sam kod jest też zwykłą aplikacją na Androida (Capacitor 8), identyfikator `dev.kachaj96.repsmith`. APK buduje CI (GitHub Actions) przy każdym pushu.

- **Dane nie przechodzą same z wersji w przeglądarce do APK** (to dwa osobne magazyny na telefonie). Przed przesiadką: w PWA Ustawienia → **Pobierz kopię (JSON)**, potem w APK Ustawienia → **Wczytaj kopię z pliku**.
- W APK kopia i obraz karty treningu zapisują się przez systemowe **Udostępnij** (Dysk, Pliki, mail). Service worker działa tylko w PWA.
- Podpis: klucz `repsmith-release.jks` (alias `repsmith`) trzymasz w menedżerze haseł. W repo są tylko sekrety Actions: `REPSMITH_KEYSTORE_BASE64`, `REPSMITH_KEYSTORE_PASSWORD`, `REPSMITH_KEY_ALIAS`, `REPSMITH_KEY_PASSWORD`. Bez nich CI buduje niepodpisany APK release. Zgubienie klucza oznacza, że kolejnej wersji nie da się zainstalować jako aktualizacji.
- Ikony: `NODE_PATH=<node_modules z playwright> node scripts/gen-icons.mjs` (PWA i Android, ta sama konstrukcja co Runsmith).
- Budowa lokalna: `npm ci && npm run cap:sync`, potem `android/gradlew assembleRelease` (wymaga Android SDK).

## Wygląd

Od v0.11.1 obie aplikacje wdrażają Smith Design System v1 (`smith-design-system-v1/`, ten sam katalog w repo Runsmith): wspólne tokeny z aliasami `--smith-*`, ta sama nawigacja z pigułką aktywnej zakładki, promienie, przyciski i ruch. Test `tests/unit/smith_test.js` pilnuje zgodności wartości, `tests/visual/shots.mjs` robi zrzuty ekranów przy 320-768 px.


Od v0.11.0 Repsmith jest w jednej rodzinie z Runsmith: ten sam kafel ikony i grubość linii, karty, sprężyste animacje i jasny lub ciemny motyw zgodnie z telefonem. Od v0.19.0 ma własny system: Barlow (pliki w `fonts/`, bez sieci), akcent oliwkowy.

## Zmiany w v0.24.1

Poprawki po niezależnym przeglądzie 0.24.0.

- Po zapisaniu serii bez RPE aplikacja pyta nad głównym przyciskiem, ile powtórzeń zostało w zapasie (3+ / 2 / 1 / 0). Jedno dotknięcie. Top set bez oceny wysiłku nie podnosi już ciężaru na następny raz (wcześniej brak RPE liczył się jak trafiony cel). Podwójna i liniowa progresja działają jak dotąd: decydują powtórzenia.
- Podwójne dotknięcie „Zapisz serię” nie zapisuje dwóch serii.
- Automatyczna kopia (APK) nie nadpisze pliku, którego nie zna, ani pliku z większą liczbą treningów. Po ponownej instalacji zapamiętuje nowy plik zamiast tworzyć kolejny co trening. Nie zawiera zdjęć ćwiczeń. Wyłącznik w Ustawieniach → Dane i kopia.
- Alarm przerwy (APK): aplikacja najpierw wyjaśnia, po co jest zgoda. Alarm milczy przy wyłączonych dźwiękach, nie dzwoni razem z sygnałem aplikacji i znika po powrocie. Stan zgody widać w Ustawieniach → Dźwięk.
- Notatka w arkuszu „Zakończ” zostaje po cofnięciu. W innych arkuszach wpisane zmiany można przywrócić przyciskiem „Cofnij”.
- Dziś po treningu pokazuje „Na dziś zrobione” i następny dzień, bez głównego przycisku.
- Pierwszy trening: wskazówka, jaki ciężar wybrać, rozgrzewka od pustej sztangi, „Pomiń rozgrzewkę”.
- Siła: nagłówek i lista liczą zmianę tak samo (najlepszy wynik z pierwszych i ostatnich 3 tygodni zakresu).
- Wąskie ekrany: poprzedni wynik nie wchodzi na kolumnę KG. „Wstecz” obsługuje też łączenie ćwiczeń i ekran błędu.

## Zmiany w v0.24.0

Łączy 0.22.0 i 0.23.0 w jedną wersję i dokłada to, czego brakowało w codziennym użyciu.

- Przycisk i gest „wstecz” na Androidzie zamyka to, co jest na wierzchu (menu, arkusz, klawiaturę, podekran), zamiast wychodzić z aplikacji. Z ekranu Dziś aplikacja schodzi w tło. Działa w PWA i w APK.
- APK: koniec przerwy dzwoni także przy zablokowanym telefonie albo w innej aplikacji (alarm systemowy, aplikacja raz pyta o zgodę na powiadomienia). W PWA system na to nie pozwala.
- APK: po każdym treningu pełna kopia zapisuje się sama w Dokumenty/Repsmith, jeden plik na miesiąc. Zostaje po odinstalowaniu aplikacji. Nie zastępuje kopii poza telefonem, więc przypomnienie o niej zostaje.
- Trwająca przerwa przeżywa zamknięcie aplikacji przez system.
- Dziś: mięśnie dnia na sylwetce, tydzień dzień po dniu, przy każdym ćwiczeniu dzisiejszy ciężar i powtórzenia (ta sama liczba, którą pokaże trening).
- Plany: aktywny plan pokazuje dni, datę ostatniego treningu i który dzień jest następny. „Dobierz plan” nie jest już głównym przyciskiem, gdy masz plan.
- Dziennik: rytm z 12 tygodni, treningi pogrupowane po miesiącach z sumą, czas w minutach, tonaż, poprawna odmiana („15 serii”).
- Siła: lista wszystkich ćwiczeń z linią i zmianą z 12 tygodni zamiast przewijanego rzędu nazw, zakres wykresu 3 miesiące / rok / całość.
- Szybkość: ekran Siła liczył rekordy tak, że czas rósł z kwadratem historii.
- Szukanie ćwiczeń bez polskich znaków i w dowolnej kolejności słów. Przy dodawaniu ćwiczenia najpierw te, które robisz najczęściej.
- Poprawka: przełączniki segmentowe (np. Motyw, Język) nie zanikają już z prawej strony.

## Zmiany w v0.23.0

Przebudowa po audycie UI (zasady ruchu Emila Kowalskiego + skill Impeccable).

- Ruch: jedna warstwa animacji z tokenami (ease-out, krzywa szuflady, 160-300 ms), tylko transform i opacity. Wciśnięcie przycisku to skala 0,97. Arkusze mają animację zamknięcia. Pasek postępu, przerwy i kreatora rośnie przez scaleX zamiast width. Klawiatura reaguje na pointerdown, a klawisz nie przerysowuje całego ekranu. Przy „ogranicz ruch” zostają same przejścia przezroczystości.
- Trening: rozgrzewka R1, R2, serie robocze od 1, licznik liczy tylko serie robocze. Na górze „Przerwa 3:30” jako przycisk, ikona talerzy, „Zakończ”, pod spodem pasek postępu z czasem i „X z Y serii”. Bieżąca seria to jasne tło, zrobiona seria ma kolor „gotowe”, zaznaczenie pola jest jedno w całej aplikacji. Brak wartości to „–”, nie 0. Bez poprzedniego wyniku kolumna nazywa się „#”. Linia celu pisze „RPE 8” zamiast „@8”.
- Bezpieczeństwo danych: pusta seria po kliknięciu kółka otwiera klawiaturę zamiast zapisać pustą serię. Podwójne kliknięcie nie cofa serii. Literówka typu 1002,5 kg albo 100 powtórzeń pyta raz przed zapisem. Cofnięcie serii zatrzymuje przerwę, którą uruchomiła. Na końcu treningu ostrzeżenie o wpisanych, ale niezaliczonych seriach, a trening bez żadnej serii nie zapisze się przez pomyłkę. Trudność jest wstępnie wypełniona ze średniego RPE.
- Podsumowanie: przy każdym ćwiczeniu najlepsza seria porównana z poprzednim razem.
- Przerwa: większy licznik nad przyciskiem dolnym, toast zawsze nad dolnymi przyciskami.
- Wygląd: minimalny rozmiar tekstu 12 px, nagłówki sekcji jako h2, plany pogrupowane według celu, licencje zwinięte w Ustawieniach, mapa ciała w bibliotece domyślnie wyłączona, pusty stan w Sile, czytelniejsze błędy importu i udostępniania.

## Zmiany w v0.22.0

Wzorce UX z biblioteki designmotionhq (undo-ux, app-guard, bottom-sheets, empty-states), napisane od nowa w stylu Repsmith.

- Usuwanie bez pytania "Na pewno?": seria (menu serii i przycisk −), ćwiczenie z treningu, seria w starym treningu, cały trening, pomiar i bieg znikają od razu, a toast "Cofnij" przez 5 sekund pozwala to odwrócić (pasek pokazuje, ile czasu zostało). Usunięcie planu i wczytanie kopii nadal pytają.
- Ekran błędu dla całej aplikacji: błąd w trakcie działania pokazuje panel z "Wróć do treningu" (albo "Na ekran główny") i "Uruchom ponownie", ze szczegółami do przesłania. Trening w toku zostaje.
- Arkusze zamykasz przeciągnięciem w dół za uchwyt albo tytuł, tak samo jak krzyżykiem (niezapisane zmiany przepadają jak przy "Anuluj").
- Puste ekrany mówią, co dalej: Historia i Postęp bez treningów mają "Zacznij trening", dzień planu bez ćwiczeń ma "Edytuj plan".
- Poprawka: po cofnięciu usuniętej serii toast mówił "Import cofnięty".

## Zmiany w v0.21.2

- Poprawka: po zmianie ustawień ćwiczenia w planie (np. top set + back-off na zwykłe serie albo „Różne w każdej serii”) znikały poprzednie wyniki przy seriach. Seria była łączona z poprzednim treningiem tylko po typie (top, back-off, zwykła), a po zmianie układu typy się nie zgadzały. Teraz, gdy w poprzednim treningu nie ma serii tego typu, wynik jest brany po kolejności serii roboczych. Rozgrzewka dalej pasuje tylko do rozgrzewki. Historia w dzienniku nie była tracona.

## Zmiany w v0.21.1

Poprawki z komentarzy do mockupu, których nie było w 0.21.0.

- Seria: bez słowa „Teraz”, bieżąca seria ma tylko ramkę. Pierwsza kolumna to „# · Poprz.”, a pod numerem każdej serii stoi jej wynik z poprzedniego treningu (np. 60×8 @10).
- RPE jest puste, dopóki go nie wpiszesz. Zakres RPE jest w linii celu.
- Klawiatura liczbowa jak w telefonie: 1-2-3 u góry, kasowanie, −2,5 i +2,5 kg (dla powtórzeń ±1), przecinek. „Dalej” przechodzi kg → powt. → RPE, a na kroku RPE jest „Zapisz serię”. Wpisywana liczba pojawia się w wierszu serii, z ramką i kursorem. Nagłówek mówi, którą serię i pole edytujesz.
- Ćwiczenie, które robisz, jest na karcie. Następne ćwiczenia są w karcie „Dalej” z postępem „0 z 2”.
- Na górze treningu przycisk przerwy pokazuje czas (odliczanie albo przerwę bieżącego ćwiczenia) i to on uruchamia przerwę. Osobny przycisk „▶ 2:00” pod seriami zniknął. „Zakończ” bez tła, licznik „1 z 11 serii”.
- (i) pokazuje wskazówkę i powód ciężaru. Mięśnie, sprzęt i metoda są w menu ⋯ ćwiczenia.
- Menu ⋯ w planie ma jedno „Przesuń”, które otwiera „W górę” i „W dół”.
- Tryb skupienia (następne ćwiczenia zwinięte) jest włączony także u osób, które miały go wyłączonego w starszej wersji. To jednorazowe: jeśli wyłączysz go ponownie w Ustawieniach, zostanie wyłączony.
- Dziś: „ok. 42 min” zamiast „~42 min”.

## Zmiany w v0.21.0

Minimalizm według researchu i zatwierdzonego mockupu: jeden akcent na ekran (tylko główna akcja), główna akcja w zasięgu kciuka, każda informacja raz, szczegóły po dotknięciu.

- Dziś: „Zacznij trening” jest przyklejone na dole, nad paskiem zakładek. Lista ćwiczeń pokazuje nazwę i liczbę serii; dotknięcie otwiera podgląd planu. Postęp tygodnia słowem i kropkami. Wybór dnia, pominięcie, podgląd planu i pusty trening są pod „Inny dzień”.
- Karta „Zanim zaczniesz” zniknęła z ekranu Dziś. Ta sama informacja otwiera się raz przy pierwszym uruchomieniu.
- Trening: jedna linia nad seriami („Dziś 60 kg × 9 · cel 5-9 @10, potem 10-12”) zamiast podpowiedzi, celu i kolumny „Poprz.” osobno. Mięśnie, sprzęt, metoda, powód ciężaru i wskazówka są pod ikoną (i), menu ćwiczenia pod ⋯ w nagłówku. Bieżąca seria ma ramkę i słowo „Teraz”, bez koloru akcentu. + i − seria to ikony. „Zapisz serię N · kg × powt.” jest przyklejone na dole; puste pola biorą podpowiedź, jak w konsoli.
- Tryb skupienia jest domyślnie włączony: pozostałe ćwiczenia są zwinięte do jednej linii. Wyłączysz go w Ustawieniach.
- Zakończ, minutnik przerwy i linki są neutralne. Akcent zostaje na Zacznij trening, Zapisz serię i głównych przyciskach w arkuszach.
- Plan: nazwa planu i dni jako tekst, zmiana nazwy pod ołówkiem (plan) i w menu dnia. Dni zwijane, otwarty pierwszy. Pod ćwiczeniem „2 serie · 2 min” albo zakresy serii. Menu ⋯ ćwiczenia rozwija się przy wierszu, z ikoną i słowem przy każdej akcji, „Usuń” oddzielone na dole. „Gotowe” zniknęło, wraca strzałka. Tryb prosty/zaawansowany jest w menu planu.
- Poprawka: przy top secie podpowiedź powtórzeń w polu i na przycisku „Zapisz serię” jest teraz ta sama co w linii celu (wcześniej pole pokazywało powtórzenia z poprzedniego treningu). Menu ⋯ nie zamyka się już od drobnego przewinięcia tuż po dotknięciu.

## Zmiany w v0.20.0

- Menu „⋯” przy ćwiczeniu w planie ma dwie nowe pozycje. „Ustawienia ćwiczenia” otwiera serie, zakres, RPE, przerwę i metodę, tak jak dotknięcie wiersza. „Zamień ćwiczenie…” pokazuje zamienniki z tym samym wzorcem ruchu albo pełną listę.
- Zamiana w planie zostawia serie, zakresy, RPE, przerwę i serię łączoną. Usuwa notatkę z planu, bo dotyczyła starego ruchu. Historia starego ćwiczenia zostaje w dzienniku. Komunikat ma „Cofnij”. Gdy nowe ćwiczenie mierzy czas albo dystans zamiast powtórzeń, cel wraca do domyślnego.
- Podwójna progresja z innym zakresem i RPE w każdej serii. W ustawieniach ćwiczenia z metodą podwójnej progresji jest przełącznik „Serie: Takie same / Różne w każdej serii”. Każda seria ma własny zakres (np. 6-9, 10-12, 15-20) i RPE. Ciężar w każdej serii rośnie osobno, gdy dojdziesz do górnej granicy jej zakresu przy RPE nie wyższym niż cel serii. Pozostałe serie trzymają ciężar i celują w +1 powtórzenie.
- Ćwiczenie z top setem i backoffem po przełączeniu na „Różne w każdej serii” zamienia się na serie proste z tymi samymi zakresami. Historia ze starego układu daje ciężary seria po serii.
- Plany z poprzednich wersji działają bez zmian. Nowe pole `perSet` jest opcjonalne i przechodzi przez eksport i import planu.

## Zmiany w v0.19.1

- Konsola serii nie „skacze” przy wpisywaniu. Każdy klawisz przerysowywał konsolę i odtwarzał animację wjazdu. Teraz wjeżdża tylko przy otwarciu.

## Zmiany w v0.19.0

- Własny system wyglądu. Akcent oliwkowy (#56692A w jasnym, #B7C98A w ciemnym) tylko na akcji: na treningu to Zapisz serię, znacznik bieżącej serii i czas przerwy, na Dziś Zacznij trening. Zakończ, pasek postępu, zaznaczone RPE, aktywna zakładka i ✓ zrobionej serii są neutralne. Rekordy są złote.
- Jedna czcionka, Barlow, w dwóch grubościach (400 i 700). Zastępuje Inter i Manrope. Pliki są w aplikacji, działa bez sieci.
- Tokeny: odstępy co 4 px, tekst 11/13/16/23/33, promienie 8 i 24, dwa cienie (mały na kartach, duży na konsoli, arkuszach i komunikatach).
- Każdy przycisk ma co najmniej 48 px, z odstępem 8 px między małymi celami. Pola serii, ✓ i klawisze konsoli też.
- Pod seriami są dwa przyciski: + Seria i − Seria. Minus usuwa ostatnią niezrobioną serię, a gdy wszystkie są zrobione, ostatnią. Przez 5 s można to cofnąć.
- Menu ćwiczenia: cztery narzędzia na górze (Notatka, Zamień, Przerwa, Historia), reszta pod Więcej.
- Nawigacja ma 4 zakładki. Historia i Postęp są razem w Dzienniku (Treningi, Siła, Ciało). Dziennik otwiera ostatnią używaną zakładkę.
- Ćwiczenie na treningu leży na tle, bez karty. Numer serii i poprzedni wynik są w jednej komórce (dotknięcie otwiera menu serii).
- W konsoli przyciski ± są tylko na wybranym polu, które jest szersze, więc każdy ma pełne 48 px.
- Nowe logo: ta sama kreska, oliwkowy kafel.

## Zmiany w v0.18.1

- Serie mają tylko numery (1, 2, 3…, przy ćwiczeniach jednostronnych 1L/1P). Bez nazw typu top set, back-off czy rozgrzewka: co robisz w danej serii, wynika z celu w wierszu (powtórzenia, RPE) i z linii celu na kaflu, np. „Cel 1×1 @7 · 2×5 @7”. Rozgrzewki są wyszarzone.
- Konsola serii ma trzy zakładki: kg, powtórzenia i RPE. Dotknięcie RPE otwiera tę samą konsolę na zakładce RPE (siatka 6–10 z opisem, ile powtórzeń w zapasie), dotknięcie kg albo powtórzeń wraca do klawiatury. Wcześniej z klawiatury nie dało się przejść na RPE, a RPE otwierało inny widok.

## Zmiany w v0.18.0

Nowy ekran treningu (kierunek A z konsolą serii z kierunku C, prototyp w `design/redesign-2026/`).
- Stały pasek u góry: przerwa (start ręczny albo odliczanie, gdy trwa), kalkulator talerzy dla ćwiczeń ze sztangą, czas treningu, Zakończ. Pod nim nazwa treningu, liczba zapisanych serii i pasek postępu.
- Kafel ćwiczenia: nazwa, partia i sprzęt, cel (np. 6–8 powt. · RPE 9–10) raz na kafel. Ukończone ćwiczenie zwija się do jednej linii (liczba serii i najlepsza seria), strzałką rozwijasz je z powrotem. Historia, notatka, przerwa, zamiana, widok treningu i usuwanie ostatniej serii są w menu ⋯.
- Tabela serii: numer serii (R1 rozgrzewka, Top, B1 back-off, 1L/1P przy ćwiczeniach jednostronnych), poprzedni wynik, kg, powtórzenia, RPE i ✓. Bez systemowej klawiatury: ✓ zapisuje to, co widać w wierszu.
- Konsola serii na dole ekranu po dotknięciu wiersza: kg i powtórzenia z −/+ (krok z ustawień, 1 powt.), dotknięcie liczby otwiera klawiaturę numeryczną, RPE jednym dotknięciem, „Jak ostatnio”, „Zapisz serię”. Po zapisie konsola przechodzi do następnej serii (w superserii do partnera z tej samej rundy). Działa też dla ćwiczeń na czas, z dystansem, z masą ciała (także z odciążeniem) i z oceną Łatwo/Zgodnie z planem/Ciężko.

## Zmiany w v0.17.0

- Widok treningu: tryb Prosty albo Zaawansowany i cztery przełączniki: przerwa startuje sama, podpowiedzi ciężaru, wskazówki i opisy, zdjęcia i wideo w treningu. Tryb to gotowy zestaw przełączników, każdy można potem zmienić osobno (wtedy widać „Własne ustawienia”). Ustawienie jest w Ustawieniach (Widok treningu) i pod ikoną suwaków w nagłówku treningu. Dotychczasowi użytkownicy zostają w trybie Zaawansowanym, czyli bez zmian.
- Wyłączona automatyczna przerwa: pod seriami jest przycisk z czasem przerwy, który ją uruchamia. Czas przerwy zmienisz w menu ćwiczenia.
- Wyłączone podpowiedzi: w polach jest poprzedni wynik, bez wyliczonego ciężaru.
- Kafel ćwiczenia: jedna linia nagłówka (numer, partia, sprzęt, metoda), nazwa bez łamania słów, wskazówki i notatka zwinięte do jednej linii.
- Wiersz serii: poprzedni wynik pod nazwą serii (np. 92,5×5 @8, bez RPE: @–), szersze pola kg, powtórzeń i RPE, aktualna seria wyróżniona ramką. Poprzedni wynik bierze tylko zatwierdzone serie.
- Przy otwartej klawiaturze edytowana seria przesuwa się na środek widocznego ekranu.
- Lista planów pokazuje treningi w tygodniu i długość cyklu. Sylwetka w bibliotece ćwiczeń jest mniejsza, lista zaczyna się wyżej.

## Zmiany w v0.16.0

- Biblioteka ćwiczeń: zdjęcia, notatka i linki widać w karcie ćwiczenia, tam też je dodajesz i edytujesz. Ćwiczenia z mediami mają ikonkę na liście.
- Udostępnianie planu: menu planu, Udostępnij plan. Powstaje plik JSON z dniami, ćwiczeniami, seriami i ustawieniami cyklu, opcjonalnie ze zdjęciami ćwiczeń. Bez treningów, wyników, maksów i notatek. Druga osoba wczytuje go przez Wczytaj kopię z pliku: plan dochodzi jako nowy i aktywny, jej dane zostają. Własne ćwiczenia z planu przechodzą razem z nim. W planie fali baza (WB) nie jest przekazywana, druga osoba podaje swoje 1RM albo e1RM.

## Zmiany w v0.15.0

- Bardziej kompaktowy tekst: tytuł dnia 28 px, nazwy ćwiczeń 15 px, opisy 13 px, niższe wiersze. Na ekranie Dziś opis serii jest pod nazwą, więc długi opis (np. w planie fali) nie łamie już nazwy ćwiczenia w środku słowa.
- Zdjęcia i wideo przy ćwiczeniu: w treningu miniatura i nazwa ćwiczenia otwierają podgląd (zdjęcia do powiększenia, notatka, linki do wideo). Do 4 zdjęć z galerii albo aparatu i do 4 linków (YouTube z czasem startu albo inny adres https) na ćwiczenie. Media są przypięte do ćwiczenia, widać je w każdym planie.
- Zdjęcia zapisują się w telefonie i w kopii zapasowej JSON. Wideo otwiera się poza aplikacją i wymaga internetu.
- Import paczki zdjęć (plik JSON z `"kind": "media-pack"`) przez zwykły przycisk importu kopii. Dodaje zdjęcia, nic nie kasuje.
- Nowe ćwiczenie: ściąganie z góry na maszynie (Machine Lat Pulldown).

## Zmiany w v0.14.0

- Nowy plan w bibliotece: **Bench Priority (HARDSET), fala 4 tyg.** (Pn, Śr, Pt, cykl stałej długości powtarzany bez końca). Oparty na metodzie HARDSET, program specjalistyczny dla osoby z priorytetem wyciskania leżąc. Wyciskanie ma układ fali (singiel i back-offy w poniedziałek, wyciskanie z pauzą w środę, objętość i seria kontrolna AMRAP w piątek tygodnia 3), reszta to zwykłe akcesoria Repsmith (35 serii).
- Przy starcie planu podajesz zaliczone 1RM albo e1RM. Z tego powstaje baza fali (WB), nie rekord życiowy. Kilogramy w sesji to zakresy z bazy, w polu wpisujesz od dolnej wartości, a RPE wygrywa z procentem. Baza trzymana jest w planie, nie w maksach.
- Po tygodniu 4 aplikacja pyta, czy zaczynasz kolejny cykl z nową bazą, i proponuje ją według reguł 1-6 (baza nigdy sama nie spada). Możesz wpisać własną bazę, krok bazy (domyślnie 2,5 kg) i procent serii kontrolnej.
- Nowe ćwiczenie: wiosłowanie z podparciem klatki na maszynie.
- Parametry fali, serii kontrolnej i kroku bazy to hipotezy programu do sprawdzenia w praktyce. Etap 1 nie ma jeszcze korekt w trakcie cyklu, arkusza porównywalności serii kontrolnej ani modułu zawodów i testu 1RM.

## Zmiany w v0.13.2

- Karta do udostępnienia (Shareable card) w Smith Design System v1: nowe logo (miedziany kafel z kreskami, ta sama geometria co ikona), Manrope w tytułach i liczbach, miękkie kafle 22 px, etykiety bez wersalików, znacznik PR jako pigułka, lista ćwiczeń na jednej karcie z liniami podziału, kolory aktualnego motywu (jasny lub ciemny). Poprzednia wersja miała stare logo (cztery kreski z ukośną linią) i wersaliki.

## Zmiany w v0.13.1

- Wiersz serii: poprzednia seria jest pokazana w całości (ciężar×powtórzenia i RPE, bez ucinania do „97.5...”), a znacznik PR jest w osobnej linii pod nazwą serii i nie nakrywa kolumny „Previous”.

## Zmiany w v0.13.0

- Nowe logo z projektu graficznego: miedziany kafel, trzy pochylone kreski przecięte ukośną linią. Jedna geometria (`scripts/brand.mjs`) daje wszystkie pliki: `design/` (logo, monochromatyczne, sam znak, warstwy adaptacyjne), `icons/` (PWA, maskable, monochrome), ikony launchera Androida i znak w nagłówku aplikacji. `node scripts/gen-icons.mjs` odtwarza je wszystkie.
- Nowa animacja startu (`splash.js`, szczegóły w `docs/MOTION.md`): kafel, kreski pojawiające się po kolei, ukośna linia na końcu, nazwa, krótkie przytrzymanie logo i wygaszenie. Całość trwa ok. 1,9 s i **zawsze gra do końca** przed pokazaniem ekranu głównego, także gdy aplikacja wczyta się szybciej. Wolny start nie restartuje animacji (po 5 s pojawia się komunikat, po 12 s przycisk ponowienia), błąd startu nie zawiesza ekranu. Bez animacji przy `prefers-reduced-motion`. Gra tylko przy prawdziwym uruchomieniu, nie przy zmianie zakładki ani powrocie z tła.
- Android 12+: systemowy ekran startowy to tylko kolor tła (bez ikony), więc logo jest rysowane raz, bez błysku między systemowym a własnym ekranem.

## Zmiany w v0.12.0

- Biegi przeniesione do Runsmith: zniknęły z Historii, Postępu i ekranu Dziś. Zapisane wcześniej biegi zostają w danych i w kopii JSON (nic nie jest kasowane), tylko nie są pokazywane.
- Plan: **Pomiń trening** (plan przechodzi do następnego dnia, pominięcie liczy się do tygodnia bloku, nie trafia do historii, można je cofnąć) i **Podgląd planu** (wszystkie dni z ćwiczeniami na bieżący tydzień, następny dzień zaznaczony).
- Kalendarz w Historii zawsze dostępny (ikona w nagłówku), wygląd jak w Runsmith.
- Rodzina z Runsmith: wspólny zestaw ikon (`smith-design-system-v1/smith-icons.json`), nagłówek podekranu „wstecz + tytuł”, data pod tytułem, pola formularzy, przełączniki segmentowe w ustawieniach, wybór motywu (systemowy, jasny, ciemny), dialog potwierdzenia bez X z czerwoną akcją usuwania.

## Dane

- Wszystko zapisuje się na telefonie. Odinstalowanie aplikacji albo wyczyszczenie danych Chrome kasuje historię.
- Ustawienia → **Pobierz kopię (JSON)** zapisuje pełną kopię. **Wczytaj kopię z pliku** przywraca ją, także na innym telefonie.

## Struktura

- `data/exercises.json` – baza 159 ćwiczeń (nazwy PL/EN, wzorzec ruchu, mięśnie główne i pomocnicze, sprzęt, typ, jednostronne, sposób rejestracji).
- `app.js` – interfejs i logika dziennika, bez frameworków i bez kroku budowania.
- `plans.js` – biblioteka 25 planów, pytania kreatora, pakiety dodatkowe i zamiany (generowane z blueprintu planów).
- `blocks.js` – cztery bloki siłowe o stałej długości (4, 8 i 12 tygodni oraz "Bench + góra, 12 tyg.") z tabelami tygodniowymi.
- `coach.js` – selektor planu, budowanie planu, silnik progresji, objętość, sygnały, bloki i deload.
- `runs.js` – dziennik biegów: walidacja dystansu, tempa, czasu i tętna, statystyki tygodniowe i rekordy.
- `bodymap.js` – sylwetka mięśni z [react-native-body-highlighter](https://github.com/HichamELBSI/react-native-body-highlighter), licencja MIT, © 2022 ELABBASSI Hicham (pełna treść w `LICENSES.md`).
- Format kopii: `{ app: "repsmith", schema: 1, settings, templates, sessions, notes, customExercises, active, measurements, flags, calib, maxes, runs }`.
