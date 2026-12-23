# Metoda

## Pytanie

Co wyróżniało Leicester w sezonie 2015/16 i jak się przygotować na grę przeciwko niemu?

## Dane

StatsBomb Open Data, Premier League 2015/16: 380 meczów, 1 313 773 zdarzenia, w tym 38 meczów Leicester.
Bramki policzone ze zdarzeń (z samobójczymi) zgadzają się z wynikiem wszystkich 380 meczów.

Współrzędne: boisko 120 × 80, zawsze z perspektywy drużyny, która wykonuje zdarzenie. Każda drużyna atakuje
w stronę x = 120, a y = 0 to lewa strona atakującego.

## Porównanie z ligą

Średnia ligi to zwykła średnia z wyników 20 drużyn. Miejsce 1 oznacza najwyższą wartość, z wyjątkiem miar,
w których mniej znaczy lepiej lub ostrzej: czasu do strzału, PPDA, bramek i xG straconych.
Wszystkie progi są w `src/config.py`.

## Definicje miar

**Ciąg akcji.** Kolejne zagrania jednej drużyny, dopóki piłki nie zagra rywal (podanie, prowadzenie, udany
drybling, strzał, wybicie lub własny odbiór), nie skończy się połowa albo gra nie zostanie wznowiona stałym
fragmentem. Blok, parada bramkarza ani nieudana próba odbioru rywala ciągu nie przerywają.

**Odbiór piłki.** Pierwsze zagranie w ciągu, jeśli jest to:
- udane zebranie piłki (Ball Recovery bez `recovery_failure`),
- wygrany przechwyt (Interception: Won, Success In Play, Success Out),
- wygrany odbiór w pojedynku (Duel typu Tackle: Won, Success In Play, Success Out),
- celne podanie z pierwszej piłki oznaczone jako Recovery lub Interception.

W tym samym ciągu musi być co najmniej jedno zagranie pokazujące kontrolę: podanie, prowadzenie, drybling
lub strzał. Jeden ciąg to najwyżej jeden odbiór.

**Strzał w 15 s po odbiorze.** Odsetek odbiorów, po których w tym samym ciągu padł strzał w ciągu 15 s.

**Gole w 15 s po odbiorze.** Liczba goli z takich akcji na tle wszystkich goli drużyny w sezonie, razem z karnymi,
stałymi fragmentami i samobójczymi rywali. Dla Leicester to 30 z 68.

**Czas od odbioru do strzału.** Mediana sekund do pierwszego strzału w ciągu, bez limitu czasu.

**Groźna akcja po odbiorze.** Strzał albo celne podanie lub prowadzenie z zewnątrz w pole karne, w 15 s.
Strefy: siatka 6 × 3, poniżej 40 odbiorów oznaczona jako mała próba.

**Kontrataki.** Posiadania oznaczone przez StatsBomb jako From Counter. Udział xG liczony bez karnych.

**PPDA.** Podania rywala w jego 60% boiska (x ≤ 72) podzielone przez akcje obronne drużyny w tym samym obszarze
(jej x ≥ 48): odbiory w pojedynku wygrane i przegrane, przechwyty, minięcia dryblingiem (Dribbled Past) i faule
bez fauli w ataku. Mniej oznacza ostrzejszy pressing.

**Skąd padały bramki.** Kolejno: samobójcze, karne, rożne i wolne (From Corner, From Free Kick), kontry,
pozostała gra.

**Łańcuchy zawodników.** Kolejni zawodnicy przy piłce od odbioru do ostatniego strzału w oknie 15 s.

**Zawodnicy.** Wartości na 90 minut. Minuty liczone na skali 90-minutowej, bez doliczonego czasu. Percentyl na
tle zawodników tej samej grupy pozycji z co najmniej 900 minutami. Pozycja to ta, na której zawodnik grał
najdłużej. Gracz, który zmienił klub w trakcie sezonu, jest liczony osobno w każdym klubie.

## Co zmieniło się po obejrzeniu danych

1. **Numer posiadania StatsBomb zastąpiono własnym ciągiem akcji.** Numer potrafi się nie zmienić mimo straty.
   W meczu 3754290 Kanté przechwycił piłkę, prowadził ją i minął rywala, a posiadanie nadal było przypisane City.
2. **Do odbiorów dodano celne podania z pierwszej piłki.** StatsBomb nie zapisuje ich jako Ball Recovery.
   To 22 434 z 61 200 odbiorów w lidze (37%), więc pominięcie ich zaniżałoby liczbę odbiorów.
3. **Minuty poprawiono o czerwone kartki i zmiany.** W składach usunięci zawodnicy mają czas gry do końca meczu,
   a kilku zmienionych wraca na boisko.

## Czy główny wniosek zależy od definicji

Miejsce Leicester w lidze i wynik (w nawiasie średnia ligi):

| Okno | Pełna definicja | Bez podań z pierwszej piłki |
|---|---|---|
| 10 s | 2. miejsce, 5,9% (4,7%) | 2. miejsce, 7,0% (5,8%) |
| 15 s | 2. miejsce, 7,7% (6,2%) | 2. miejsce, 8,9% (7,3%) |
| 20 s | 3. miejsce, 8,6% (7,2%) | 3. miejsce, 9,9% (8,3%) |

Wniosek jest ten sam w każdym wariancie.

Słabszy, ale nadal powyżej średniej, jest wniosek o groźnych akcjach po odbiorze we własnej tercji:

| Okno | Leicester | Średnia ligi | Miejsce |
|---|---|---|---|
| 10 s | 2,7% | 1,7% | 2. |
| 15 s | 5,6% | 3,8% | 2. |
| 20 s | 6,4% | 5,0% | 4. |

## Ręczne sprawdzenie

Mecz 3754290, Manchester City 1:3 Leicester. Sekwencje odczytane z surowych zdarzeń:

| Odbiór | Przebieg | Czas do strzału |
|---|---|---|
| Fuchs, odbiór w pojedynku, 1. połowa 35:00 | Fuchs → Drinkwater → Mahrez → Drinkwater → Albrighton, strzał | 11,9 s |
| Simpson, pierwszy kontakt, 2. połowa 21:46 | Simpson → Drinkwater → Vardy, strzał | 8,9 s |
| Simpson, przechwyt, 2. połowa 34:55 | Simpson → Kanté → Albrighton → Vardy, strzał | 14,2 s |

W pierwszej sekwencji są dwa zdarzenia odbioru (pojedynek Fuchsa i zebranie piłki przez Drinkwatera).
Miara liczy je jako jeden odbiór.

## Ograniczenia

- Jeden sezon i jedna liga z europejskiej czołówki. Wyników nie należy przenosić na inne rozgrywki.
- Brak danych o ruchu bez piłki: nie wiadomo, jak ustawieni byli zawodnicy ani ile biegali.
- Dom i wyjazd to po 19 meczów, pojedynczy mecz to bardzo mała próba. Różnic nie testowano statystycznie.
- Dane opisują, co się działo, a nie dlaczego. Liczba dopuszczonych dośrodkowań nie mówi, czy był to
  świadomy wybór.
- Rożne i wolne obejmują całe posiadanie po stałym fragmencie, także wtedy, gdy strzał padł później.
- Kontrataki opierają się na oznaczeniu StatsBomb, którego nie da się odtworzyć z samych współrzędnych.
