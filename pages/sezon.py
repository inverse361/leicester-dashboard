import pandas as pd
import streamlit as st

from src.charts import season_bars
from src.config import LEICESTER_ID, SCOPE_NAMES
from src.measures import leicester_row, load
from src.text import number, place
from src.ui import chart_block, footer, number_tile, table_block


def season_matches(scope):
    frame = load("match_summary")
    leicester = frame[frame["team_id"] == LEICESTER_ID].sort_values("match_date")
    leicester = leicester.assign(match_number=range(1, len(leicester) + 1))
    rivals = frame[["match_id", "team_id", "xg"]].rename(columns={"team_id": "opponent_id", "xg": "rival_xg"})
    matches = leicester.merge(rivals, on=["match_id", "opponent_id"])
    return matches if scope == "all" else matches[matches["venue"] == scope]


def show_tiles(row):
    tiles = [
        (
            "Punkty",
            int(row.points),
            f"średnia ligi {number(row.points_average)} · {place(row.points_rank)}",
            f"{int(row.matches)} meczów",
        ),
        (
            "Bilans",
            f"{int(row.wins)}-{int(row.draws)}-{int(row.losses)}",
            "wygrane, remisy, porażki",
            f"{number(row.points / row.matches, 2)} punktu na mecz",
        ),
        (
            "Bramki",
            f"{int(row.goals_for)}:{int(row.goals_against)}",
            f"strzelone: {place(row.goals_for_rank)}",
            f"stracone: {place(row.goals_against_rank)} (1. = najmniej)",
        ),
        (
            "xG",
            f"{number(row.xg_for)}:{number(row.xg_against)}",
            f"własne: {place(row.xg_for_rank)}",
            f"rywali: {place(row.xg_against_rank)} (1. = najmniej)",
        ),
    ]
    for column, tile in zip(st.columns(4), tiles):
        with column:
            number_tile(*tile)


def table_column(row):
    return {
        "Mecze": f"{int(row.matches)}",
        "Punkty (miejsce w lidze)": f"{int(row.points)} ({int(row.points_rank)}.)",
        "Bilans": f"{int(row.wins)}-{int(row.draws)}-{int(row.losses)}",
        "Bramki strzelone": f"{int(row.goals_for)} ({int(row.goals_for_rank)}.)",
        "Bramki stracone": f"{int(row.goals_against)} ({int(row.goals_against_rank)}.)",
        "xG własne": f"{number(row.xg_for)} ({int(row.xg_for_rank)}.)",
        "xG rywali": f"{number(row.xg_against)} ({int(row.xg_against_rank)}.)",
        "Strzały własne": f"{int(row.shots_for)}",
        "Strzały rywali": f"{int(row.shots_against)}",
    }


def show_venue_table():
    columns = {
        "Dom": table_column(leicester_row("season_summary", "home")),
        "Wyjazd": table_column(leicester_row("season_summary", "away")),
        "Cały sezon": table_column(leicester_row("season_summary", "all")),
    }
    table_block(
        "Dom kontra wyjazd",
        "W nawiasie miejsce wśród 20 drużyn w tej samej grupie meczów. Dom i wyjazd to tylko po 19 meczów.",
        pd.DataFrame(columns).rename_axis("Miara"),
        "venue_table",
    )


def show_matches(matches):
    chart_block(
        "Mecz po meczu: xG i wynik",
        "Niebieski słupek w górę to xG Leicester, pomarańczowy w dół to xG rywala. Na dole wynik "
        "(bramki Leicester pierwsze), jaśniejszy oznacza wygraną.",
        season_bars(matches),
        "matches",
    )


st.title("Sezon 2015/16")
scope = st.segmented_control(
    "Mecze", list(SCOPE_NAMES), default="all", required=True, format_func=SCOPE_NAMES.get
)
show_tiles(leicester_row("season_summary", scope))
show_matches(season_matches(scope))
show_venue_table()
footer()
