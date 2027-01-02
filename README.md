# Leicester 2015/16 · Team hub

An analysis app about Leicester City's title-winning season. It answers one question:
**what set Leicester apart in 2015/16, and how do you prepare to play against them?**

Instead of basic statistics it uses custom measures that link events together, above all what happened in the
first seconds after the ball was won. Every team measure is shown next to the league average and the rank among
the 20 teams. The interface is available in English and Polish.

![Style of play](docs/img/style.png)

## What the data shows

- 7.7% of Leicester's ball recoveries ended in a shot within 15 seconds (league average 6.2%, 2nd).
- 30 of Leicester's 68 goals came within 15 seconds of a recovery, the most in the league.
- They had 2.5 counter-attacks per match (average 1.8, the most in the league), while their pressing was among
  the less intense (PPDA 13.4, 15th).
- Opponents completed 165 accurate crosses against Leicester, the most in the league.
- Vardy added more danger with passes and carries (xT) than any of the 36 forwards compared. Kanté was only 27th of
  69 central midfielders: he stood out by winning the ball, not by moving it forward.
- Leicester moved the ball towards the goal faster than any other team (1.72 m/s on accurate passes and carries,
  average 1.51), and their players got rid of it quickly (median 0.89 s on the ball, average 1.07 s, 2nd).
- The price was losing the ball: 57.7% of receptions under pressure were kept (average 59.7%, 15th) and 69.7% of the
  others (average 76.1%, 19th). This is mainly their away game: 1st for speed away, 6th at home.

## Screens

| Screen | The question it answers |
|---|---|
| Style of play | What did Leicester do differently from the rest of the league? |
| Tempo | How fast did Leicester move the ball forward, and what did it cost them? |
| How to play them | What to watch out for, where to look for chances and what plan follows from that? |
| Players | Who won the ball, who finished the attacks and how do they compare with the league? |
| Season | What did results and xG look like, at home and away? |
| Match | What happened in a chosen match and how did it differ from another one? |

![Tempo](docs/img/tempo.png)
![How to play them](docs/img/opponent.png)
![Players](docs/img/players.png)
![Season](docs/img/season.png)
![Match](docs/img/match.png)

## How to run it

You need Python 3.12 or newer (tested on 3.15) and about 2 GB of free disk space.
Commands for PowerShell, in the project folder:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe download_data.py
.venv\Scripts\python.exe prepare_data.py
.venv\Scripts\python.exe -m streamlit run app.py
```

The ready-made page is a single file, `index.html`: just open it in a browser. It has the same screens, lists,
filters and languages as the app, with its own look (`src/site_look.py`, `assets/page.css`). It does not need Python,
only an internet connection, because the Plotly library is loaded from the web. After a change in the code or data,
build it again:

```powershell
.venv\Scripts\python.exe build.py
```

The data is downloaded only once. An interrupted download can be started again, finished files are skipped.

Tests:

```powershell
.venv\Scripts\python.exe -m pytest
```

## How it is built

```
download_data.py     downloads the JSON files for the whole league
prepare_data.py      turns the JSON into four Parquet files
sql/                 intermediate tables and measures, one file per measure
src/                 thresholds, database, drawing, findings
src/screens/         content of the six screens, shared by the app and the page
translations/        Polish version of every text
app.py, pages/       Streamlit app
build.py             writes the same screens to index.html (layout in template.html)
assets/, static/     styles, page script, icons and the Afacad and Archivo fonts (OFL licence)
tests/               tests of the data, measures, findings, screens, translations and page
docs/METHOD.md       definitions of the measures and limitations
```

Python and pandas prepare the data, DuckDB calculates the measures in SQL, Plotly draws the pitches and charts.

## Data source

Data: [StatsBomb Open Data](https://github.com/statsbomb/open-data), Premier League 2015/16.

<img src="assets/statsbomb_logo.png" alt="StatsBomb" width="220">

The data belongs to StatsBomb and is covered by the agreement in LICENSE.pdf in their repository. This repository
does not contain it, everyone downloads it from the source. The project is non-commercial, and the findings are
my own, not the views of StatsBomb.
