import pandas as pd
import streamlit as st

from src.charts import league_bars, window_bars
from src.config import LEICESTER_ID, MIN_ZONE_RECOVERIES, SHOT_WINDOW, SHOT_WINDOWS
from src.measures import leicester_row, leicester_rows, load, shot_row
from src.pitch import danger_zone_map, route_map
from src.text import number, percent, place, place_from_top
from src.ui import chart_block, conclusions, footer, league_detail, league_strip, number_row, table_block

ROUTE_FILTERS = {"Gole": "goals", "30 najlepszych okazji": "best", "Wszystkie": "all"}


def league_teams(name, text, column="value"):
    frame = load(name)
    frame = frame[frame["scope"] == "all"]
    if name == "shot_after_recovery":
        frame = frame[(frame["definition"] == "pełna") & (frame["window_seconds"] == SHOT_WINDOW)]
    return [
        (f"{row.team}: {text(getattr(row, column))}", getattr(row, column), row.team_id == LEICESTER_ID)
        for row in frame.itertuples()
    ]


def show_measures():
    shot, time = shot_row(), leicester_row("time_to_shot")
    counter, ppda = leicester_row("counter_attacks"), leicester_row("ppda")
    tiles = [
        (
            f"Strzał w {SHOT_WINDOW} s po odbiorze",
            percent(shot.value),
            league_detail(percent(shot.league_average), shot.league_rank),
            f"Jaka część odbiorów piłki kończyła się strzałem w ciągu {SHOT_WINDOW} sekund.",
            league_strip(league_teams("shot_after_recovery", percent), False),
        ),
        (
            "Czas od odbioru do strzału",
            f"{number(time.value)} s",
            league_detail(f"{number(time.league_average)} s", time.league_rank),
            "Mediana: połowa strzałów po odbiorze padała szybciej. 1. miejsce to najszybsza drużyna.",
            league_strip(league_teams("time_to_shot", seconds), True),
        ),
        (
            "Udział xG z kontrataków",
            percent(counter.value),
            league_detail(percent(counter.league_average), counter.league_rank),
            "xG to szansa na gola z danej pozycji. Liczone bez rzutów karnych.",
            league_strip(league_teams("counter_attacks", percent), False),
        ),
        (
            "PPDA (pressing)",
            number(ppda.value),
            league_detail(number(ppda.league_average), ppda.league_rank),
            "Ile podań rywala przypada na jedną akcję obronną. 1. miejsce to najostrzejszy pressing.",
            league_strip(league_teams("ppda", number), True),
        ),
    ]
    number_row(tiles)
    st.caption("Każda kropka to jedna drużyna, im bardziej w prawo, tym wyższe miejsce. Niebieska to Leicester, kreska to średnia ligi.")


def filter_routes(routes, choice):
    if choice == "goals":
        return routes[routes["is_goal"]]
    if choice == "best":
        best = routes.drop_duplicates(["match_id", "spell_id"]).nlargest(30, "xg")
        return routes.merge(best[["match_id", "spell_id"]], on=["match_id", "spell_id"])
    return routes


def routes_title(routes):
    actions = routes.drop_duplicates(["match_id", "spell_id"])
    goals = int(actions["is_goal"].sum())
    goals_text = f"{goals} z {int(leicester_row('goals_after_recovery').all_goals)} goli"
    result = goals_text if goals == len(actions) else f"{len(actions)} akcji, w tym {goals_text}"
    return f"Od odbioru do strzału w {SHOT_WINDOW} sekund: {result}"


def show_routes():
    label = st.segmented_control("Pokaż akcje", list(ROUTE_FILTERS), default="Gole", required=True)
    routes = filter_routes(load("recovery_routes", team_id=LEICESTER_ID), ROUTE_FILTERS[label])
    chart_block(
        routes_title(routes),
        "Szara kropka to miejsce odbioru, linia to droga piłki, znak na końcu to strzał lub gol. "
        "Najedź na kropkę, żeby zobaczyć zawodnika i mecz.",
        route_map(routes),
        "routes",
    )


def show_zones():
    chart_block(
        "Z których stref odbiór kończył się groźną akcją",
        f"Procent odbiorów, po których w {SHOT_WINDOW} s był strzał albo wejście w pole karne. Mocniejszy kolor = częściej. "
        f"Gwiazdka (*) oznacza mniej niż {MIN_ZONE_RECOVERIES} odbiorów, czyli małą próbę.",
        danger_zone_map(leicester_rows("danger_zones")),
        "zones",
    )


def show_league():
    frame = load("shot_after_recovery")
    season = frame[
        (frame["scope"] == "all") & (frame["definition"] == "pełna") & (frame["window_seconds"] == SHOT_WINDOW)
    ]
    chart_block(
        f"Strzał w {SHOT_WINDOW} s po odbiorze: cała liga",
        "Dłuższy pasek to większa część odbiorów zamieniona w szybki strzał. Niebieski pasek to Leicester, jasnoszary to średnia ligi.",
        league_bars(season),
        "league",
    )


def show_windows():
    rows = [shot_row(window=window) for window in SHOT_WINDOWS]
    lowest = max(int(row.league_rank) for row in rows)
    others = " albo ".join(str(window) for window in SHOT_WINDOWS if window != SHOT_WINDOW)
    chart_block(
        f"A gdyby zamiast {SHOT_WINDOW} sekund przyjąć {others}?",
        f"Granicę {SHOT_WINDOW} sekund wybraliśmy sami, więc sprawdzamy też inne. Paski pokazują, jaka część odbiorów "
        f"kończyła się strzałem w tym czasie. Za każdym razem Leicester jest co najmniej na {lowest}. miejscu w lidze.",
        window_bars(rows),
        "windows",
    )


def value_with_rank(row, text):
    return f"{text(row.value)} ({int(row.league_rank)}.)"


def seconds(value):
    return f"{number(value)} s"


def venue_row(label, loader, text):
    home, away = loader("home"), loader("away")
    return {
        "Miara": label,
        "Dom (miejsce)": value_with_rank(home, text),
        "Liga u siebie": text(home.league_average),
        "Wyjazd (miejsce)": value_with_rank(away, text),
        "Liga na wyjeździe": text(away.league_average),
    }


def show_venues():
    rows = [
        venue_row(f"Strzał w {SHOT_WINDOW} s po odbiorze", shot_row, percent),
        venue_row(f"Groźna akcja w {SHOT_WINDOW} s po odbiorze", lambda s: leicester_row("danger_after_recovery", s), percent),
        venue_row("Czas od odbioru do strzału", lambda s: leicester_row("time_to_shot", s), seconds),
        venue_row("Udział xG z kontrataków", lambda s: leicester_row("counter_attacks", s), percent),
        venue_row("PPDA", lambda s: leicester_row("ppda", s), number),
    ]
    table_block(
        "Dom i wyjazd",
        "W nawiasie miejsce wśród 20 drużyn. To tylko po 19 meczów, więc małe różnice mogą być przypadkowe.",
        pd.DataFrame(rows).set_index("Miara"),
        "venues",
    )


def deep_ranks_text():
    frame = load("deep_danger_windows")
    leicester = frame[frame["team_id"] == LEICESTER_ID]
    return ", ".join(f"{row.window_seconds} s: {int(row.league_rank)}." for row in leicester.itertuples())


def show_conclusions():
    shot, goals = shot_row(), leicester_row("goals_after_recovery")
    deep = leicester_rows("recoveries_by_third")
    deep = deep[(deep["side"] == "własne odbiory") & (deep["third"] == "tercja obronna")].iloc[0]
    counter, ppda = leicester_row("counter_attacks"), leicester_row("ppda")
    conclusions(
        [
            (
                "Odbiór częściej niż u innych zamieniał się w szybki strzał",
                f"{int(shot.recoveries_with_shot)} z {int(shot.recoveries)} odbiorów, {percent(shot.value)} "
                f"przy średniej {percent(shot.league_average)} ({place(shot.league_rank)}). "
                f"W {SHOT_WINDOW} s po odbiorze padło {int(goals.value)} z {int(goals.all_goals)} goli, {place_from_top(goals.league_rank)}.",
            ),
            (
                "Byli groźni nawet po odbiorze pod własną bramką",
                f"Po odbiorze we własnej tercji groźna akcja w {percent(deep.value)} przypadków, "
                f"średnia ligi {percent(deep.league_average)}. Miejsce w lidze przy różnych progach: {deep_ranks_text()}",
            ),
            (
                "Dużo kontr, a mało wysokiego pressingu",
                f"{number(counter.counters_per_match)} kontry na mecz przy średniej "
                f"{number(counter.counters_average)} ({place(counter.counters_rank)}). "
                f"PPDA {number(ppda.value)}, czyli {place(ppda.league_rank)} pod względem ostrości pressingu.",
            ),
        ],
        "Wnioski opisują jeden sezon, 38 meczów. Pokazują, co się działo, a nie dlaczego.",
    )


st.title("Co wyróżniało Leicester w sezonie 2015/16?")
show_measures()
show_conclusions()
show_routes()
left, right = st.columns(2)
with left:
    show_zones()
    show_windows()
with right:
    show_league()
show_venues()
footer()
