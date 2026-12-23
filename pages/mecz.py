import pandas as pd
import streamlit as st

from src.charts import xg_race
from src.config import LEICESTER_ID, SHOT_WINDOW
from src.insights import match_conclusions
from src.measures import load
from src.pitch import recovery_map, shot_map
from src.text import number
from src.ui import chart_block, conclusions, footer, table_block

DEFAULT_MATCH = 3754290


def leicester_season():
    frame = load("match_summary")
    leicester = frame[frame["team_id"] == LEICESTER_ID]
    rivals = frame[["match_id", "team_id", "shots"]].rename(
        columns={"team_id": "opponent_id", "shots": "rival_shots"}
    )
    return leicester.merge(rivals, on=["match_id", "opponent_id"])


def match_label(row):
    if row.venue == "home":
        return f"{row.match_date} · Leicester {row.goals_for}:{row.goals_against} {row.opponent}"
    return f"{row.match_date} · {row.opponent} {row.goals_against}:{row.goals_for} Leicester"


def pick_matches(season):
    labels = {row.match_id: match_label(row) for row in season.itertuples()}
    match_ids = list(labels)
    first, second = st.columns(2)
    match_id = first.selectbox(
        "Mecz", match_ids, index=match_ids.index(DEFAULT_MATCH), format_func=labels.get, filter_mode=None
    )
    compared_id = second.selectbox(
        "Porównaj z (opcjonalnie)", [None] + match_ids,
        format_func=lambda other: labels.get(other, "bez porównania"), filter_mode=None,
    )
    return [match_id] if compared_id in (None, match_id) else [match_id, compared_id]


def match_rows(season, match_id):
    frame = load("match_summary")
    leicester = next(season[season["match_id"] == match_id].itertuples())
    rival = next(frame[(frame["match_id"] == match_id) & (frame["team_id"] != LEICESTER_ID)].itertuples())
    return leicester, rival


def show_score(leicester, rival):
    home, away = (leicester, rival) if leicester.venue == "home" else (rival, leicester)
    st.markdown(f"## {home.team} {home.goals_for}:{away.goals_for} {away.team}")
    st.caption(f"{leicester.match_date}, kolejka {leicester.match_week}")


def share_text(row):
    return f"{row.recoveries_to_shot} z {row.recoveries}"


def numbers_table(leicester, rival):
    rows = [
        ("xG", number(leicester.xg, 2), number(rival.xg, 2)),
        ("Strzały", leicester.shots, rival.shots),
        (f"Odbiory zakończone strzałem w {SHOT_WINDOW} s", share_text(leicester), share_text(rival)),
        ("xG z tych akcji", number(leicester.recovery_xg, 2), number(rival.recovery_xg, 2)),
        ("Strzały po kontrach", leicester.counter_shots, rival.counter_shots),
        ("PPDA (mniej = ostrzejszy pressing)", number(leicester.ppda), number(rival.ppda)),
    ]
    frame = pd.DataFrame(rows, columns=["Miara", "Leicester", rival.team]).astype(str)
    return frame.set_index("Miara")


def shot_block(match_id, own_shots, rival_shots, rival, view):
    chart_block(
        "Mapa strzałów",
        "Większy znak to lepsza sytuacja (wyższe xG), piłka to gol. Leicester atakuje w prawo, rywal w lewo.",
        shot_map(own_shots, rival_shots, rival.team),
        f"shots_{match_id}_{view}",
    )


def recovery_block(match_id, view):
    chart_block(
        "Gdzie Leicester odbierało piłkę",
        f"Każdy punkt to odbiór. Romb: po tym odbiorze padł strzał w ciągu {SHOT_WINDOW} sekund.",
        recovery_map(load("recovery_points", match_id=match_id, team_id=LEICESTER_ID)),
        f"recoveries_{match_id}_{view}",
    )


def race_block(match_id, own_shots, rival_shots, rival, view):
    chart_block(
        "Jak narastało xG",
        "Każdy schodek to strzał: im wyższy, tym lepsza okazja. Piłka oznacza gola.",
        xg_race(own_shots, rival_shots, rival.team),
        f"race_{match_id}_{view}",
    )


def numbers_block(match_id, leicester, rival):
    table_block(
        "Mecz w liczbach",
        "Te same miary dla obu drużyn, policzone tylko z tego meczu.",
        numbers_table(leicester, rival),
        f"numbers_{match_id}",
    )


def show_match(season, match_id, in_two_columns):
    leicester, rival = match_rows(season, match_id)
    shots = load("match_shots", match_id=match_id)
    own_shots = shots[shots["team_id"] == LEICESTER_ID]
    rival_shots = shots[shots["team_id"] != LEICESTER_ID]
    view = "single" if in_two_columns else "pair"
    show_score(leicester, rival)
    left, right = st.columns(2) if in_two_columns else (st.container(), st.container())
    with left:
        shot_block(match_id, own_shots, rival_shots, rival, view)
        race_block(match_id, own_shots, rival_shots, rival, view)
    with right:
        recovery_block(match_id, view)
        numbers_block(match_id, leicester, rival)
    conclusions(
        match_conclusions(leicester, rival, season),
        "Jeden mecz to mała próba: wnioski opisują to spotkanie, a nie styl drużyny.",
        heading="###",
    )


season = leicester_season()
st.title("Mecz")
selected = pick_matches(season)
for column, match_id in zip(st.columns(len(selected), gap="medium"), selected):
    with column:
        show_match(season, match_id, in_two_columns=len(selected) == 1)
footer()
