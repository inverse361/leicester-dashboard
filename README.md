# Leicester 2015/16 · Hub drużyny

Aplikacja analityczna o mistrzowskim sezonie Leicester City. Odpowiada na jedno pytanie:
**co wyróżniało Leicester w sezonie 2015/16 i jak się przygotować na grę przeciwko niemu?**

Zamiast podstawowych statystyk pokazuje własne miary łączące zdarzenia, przede wszystkim to, co działo się
w pierwszych sekundach po odbiorze piłki. Każda miara drużynowa ma obok średnią ligi i miejsce wśród 20 drużyn.

![Styl gry](docs/img/styl_gry.png)

## Co wyszło z danych

- 7,7% odbiorów Leicester kończyło się strzałem w 15 sekund (średnia ligi 6,2%, 2. miejsce).
- W 15 sekund po odbiorze padło 30 z 68 goli Leicester w sezonie, najwięcej w lidze.
- Kontrataków było 2,5 na mecz (średnia 1,8, najwięcej w lidze), a pressing należał do łagodniejszych
  (PPDA 13,4, 15. miejsce).
- Rywale mieli przeciwko Leicester 165 celnych dośrodkowań, najwięcej w lidze.

## Ekrany

| Ekran | Na jakie pytanie odpowiada |
|---|---|
| Styl gry | Co Leicester robiło inaczej niż reszta ligi? |
| Jak grać przeciwko | Na co uważać, gdzie szukać szans i jaki z tego plan? |
| Zawodnicy | Kto odbierał, kto kończył akcje i jak wypadał na tle ligi? |
| Sezon | Jak wyglądały wyniki i xG, u siebie i na wyjeździe? |
| Mecz | Co wydarzyło się w wybranym meczu i czym różnił się od innego? |

![Jak grać przeciwko](docs/img/jak_grac_przeciwko.png)
![Zawodnicy](docs/img/zawodnicy.png)
![Sezon](docs/img/sezon.png)
![Mecz](docs/img/mecz.png)

## Jak uruchomić

Potrzebny jest Python 3.12 lub nowszy (projekt sprawdzony na 3.15) i około 2 GB wolnego miejsca.
Polecenia dla PowerShell, w folderze projektu:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe download_data.py
.venv\Scripts\python.exe prepare_data.py
.venv\Scripts\python.exe -m streamlit run app.py
```

Gotowa strona to jeden plik `index.html`, wystarczy go otworzyć w przeglądarce. Ma te same ekrany, listy
i filtry co aplikacja, ale nie potrzebuje Pythona
(tylko internetu, bo bibliotekę Plotly pobiera z sieci). Po zmianie w kodzie lub danych buduje się ją od nowa:

```powershell
.venv\Scripts\python.exe build.py
```

Dane pobiera się tylko raz. Przerwane pobieranie można uruchomić ponownie, gotowe pliki zostaną pominięte.

Testy:

```powershell
.venv\Scripts\python.exe -m pytest
```

## Jak to jest zbudowane

```
download_data.py     pobiera pliki JSON całej ligi
prepare_data.py      zamienia JSON na cztery pliki Parquet
sql/                 tabele pośrednie i miary, jeden plik na miarę
src/                 konfiguracja progów, baza, rysowanie, wnioski
src/screens/         treść pięciu ekranów, wspólna dla aplikacji i strony
app.py, pages/       aplikacja Streamlit
build.py             zapisuje te same ekrany do index.html (szablon w template.html)
assets/, static/     style, skrypt strony, ikony i czcionka Afacad (licencja OFL)
tests/               testy danych, miar, wniosków, ekranów i strony
docs/METODA.md       definicje miar i ograniczenia
```

Python i pandas przygotowują dane, DuckDB liczy miary w SQL, Plotly rysuje boiska i wykresy.

## Źródło danych

Dane: [StatsBomb Open Data](https://github.com/statsbomb/open-data), Premier League 2015/16.

<img src="assets/statsbomb_logo.png" alt="StatsBomb" width="220">

Dane są własnością StatsBomb i podlegają umowie z pliku LICENSE.pdf w ich repozytorium. To repozytorium ich
nie zawiera, każdy pobiera je sam ze źródła. Projekt jest niekomercyjny, a wnioski są własne i nie są
stanowiskiem StatsBomb.

## English summary

An interactive scouting hub about Leicester City's 2015/16 title season, built on StatsBomb open event data
for all 380 Premier League matches. Custom metrics, written in SQL (DuckDB), measure what happens in the
seconds after a ball recovery and compare Leicester with the other 19 teams. Leicester turned 7.7% of
recoveries into a shot within 15 seconds (league average 6.2%, 2nd) and scored 30 of their 68 goals that way,
the most in the league. The same screens run as a Streamlit app and as a static page (`index.html`)
built by `build.py`. Stack: Python, pandas, DuckDB, Streamlit, Plotly, pytest. The interface is in Polish.
