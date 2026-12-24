import pandas as pd

from src.blocks import buttons, chart, html, table, title
from src.charts import season_bars
from src.components import league_detail, number_row
from src.config import LEICESTER_ID, SCOPE_NAMES
from src.language import t, translated
from src.measures import leicester_row, load
from src.text import number, place, rank_text


def season_matches(scope):
    frame = load("match_summary")
    leicester = frame[frame["team_id"] == LEICESTER_ID].sort_values("match_date")
    rivals = frame[["match_id", "team_id", "xg"]].rename(columns={"team_id": "opponent_id", "xg": "rival_xg"})
    matches = leicester.merge(rivals, on=["match_id", "opponent_id"])
    if scope != "all":
        matches = matches[matches["venue"] == scope]
    return matches.assign(match_number=range(1, len(matches) + 1))


def season_tiles(row):
    tiles = [
        (
            t("Points"),
            int(row.points),
            league_detail(number(row.points_average), row.points_rank),
            t("{matches} matches", matches=int(row.matches)),
        ),
        (
            t("Record"),
            f"{int(row.wins)}-{int(row.draws)}-{int(row.losses)}",
            t("wins, draws, losses"),
            t("{points} points per match", points=number(row.points / row.matches, 2)),
        ),
        (
            t("Goals for and against"),
            f"{int(row.goals_for)}:{int(row.goals_against)}",
            t("scored: **{place}**", place=place(row.goals_for_rank)),
            t("conceded: **{place}** (1st = fewest)", place=place(row.goals_against_rank)),
        ),
        (
            "xG",
            f"{number(row.xg_for)}:{number(row.xg_against)}",
            t("own: **{place}**", place=place(row.xg_for_rank)),
            t(
                "own without penalties: {xg} (**{place}**)",
                xg=number(row.xg_without_penalties),
                place=place(row.xg_without_penalties_rank),
            )
            + "<br>"
            + t("opponents: **{place}** (1st = lowest)", place=place(row.xg_against_rank)),
        ),
    ]
    return html(number_row(tiles))


def with_rank(value, rank):
    return f"{value} ({rank_text(rank)})"


def table_column(row):
    return {
        t("Matches"): f"{int(row.matches)}",
        t("Points (league rank)"): with_rank(int(row.points), row.points_rank),
        t("Record"): f"{int(row.wins)}-{int(row.draws)}-{int(row.losses)}",
        t("Goals scored"): with_rank(int(row.goals_for), row.goals_for_rank),
        t("Goals conceded"): with_rank(int(row.goals_against), row.goals_against_rank),
        t("Own xG"): with_rank(number(row.xg_for), row.xg_for_rank),
        t("Own xG without penalties"): with_rank(number(row.xg_without_penalties), row.xg_without_penalties_rank),
        t("Opponent xG"): with_rank(number(row.xg_against), row.xg_against_rank),
        t("Own shots"): f"{int(row.shots_for)}",
        t("Opponent shots"): f"{int(row.shots_against)}",
    }


def venue_table():
    columns = {
        t("Home"): table_column(leicester_row("season_summary", "home")),
        t("Away"): table_column(leicester_row("season_summary", "away")),
        t("Whole season"): table_column(leicester_row("season_summary", "all")),
    }
    return table(
        t("Home versus away"),
        t(
            "The rank among the 20 teams over the same group of matches is **in brackets**. "
            "Home and away are **only 19 matches each**."
        ),
        pd.DataFrame(columns).rename_axis(t("Measure")),
        "venue_table",
    )


def matches_chart(matches):
    return chart(
        t("Match by match: xG and score"),
        t(
            "**Blue bars** going up are Leicester xG, **green bars** going down are the opponent's xG. "
            "The **score** is at the bottom (Leicester goals first), a brighter one means a win."
        ),
        season_bars(matches),
        "matches",
    )


def scope_blocks(scope):
    return [season_tiles(leicester_row("season_summary", scope)), matches_chart(season_matches(scope))]


def screen():
    return [
        title(t("Season 2015/16")),
        buttons(t("Matches"), translated(SCOPE_NAMES), "all", scope_blocks),
        venue_table(),
    ]
