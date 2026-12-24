import pandas as pd

from src.blocks import chart, columns, compare, heading, html, note, table, title
from src.charts import xg_race
from src.components import conclusion_rows
from src.config import LEICESTER_ID, SHOT_WINDOW
from src.insights import match_conclusions
from src.language import t
from src.measures import load
from src.pitch import recovery_map, shot_map
from src.text import number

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


def match_rows(season, match_id):
    frame = load("match_summary")
    leicester = next(season[season["match_id"] == match_id].itertuples())
    rival = next(frame[(frame["match_id"] == match_id) & (frame["team_id"] != LEICESTER_ID)].itertuples())
    return leicester, rival


def score_blocks(leicester, rival):
    home, away = (leicester, rival) if leicester.venue == "home" else (rival, leicester)
    return [
        heading(f"{home.team} {home.goals_for}:{away.goals_for} {away.team}"),
        note(t("{date}, matchweek {week}", date=leicester.match_date, week=leicester.match_week)),
    ]


def share_text(row):
    return t("{count} of {total}", count=row.recoveries_to_shot, total=row.recoveries)


def numbers_table(leicester, rival):
    rows = [
        ("xG", number(leicester.xg, 2), number(rival.xg, 2)),
        (t("Shots"), leicester.shots, rival.shots),
        (
            t("Recoveries ending in a shot within {window} s", window=SHOT_WINDOW),
            share_text(leicester), share_text(rival),
        ),
        (t("xG from these attacks"), number(leicester.recovery_xg, 2), number(rival.recovery_xg, 2)),
        (t("Shots from counter-attacks"), leicester.counter_shots, rival.counter_shots),
        (t("PPDA (lower = more intense pressing)"), number(leicester.ppda), number(rival.ppda)),
    ]
    frame = pd.DataFrame(rows, columns=[t("Measure"), "Leicester", rival.team]).astype(str)
    return frame.set_index(t("Measure"))


def shot_block(match_id, own_shots, rival_shots, rival, view):
    return chart(
        t("Shot map"),
        t(
            "A **bigger mark** is a better chance (higher xG), a **ball** is a goal. "
            "Leicester attack **to the right**, the opponent **to the left**."
        ),
        shot_map(own_shots, rival_shots, rival.team),
        f"shots_{match_id}_{view}",
    )


def recovery_block(match_id, view):
    return chart(
        t("Where Leicester won the ball"),
        t("Each **point** is a recovery. **Diamond**: a shot followed within {window} seconds.", window=SHOT_WINDOW),
        recovery_map(load("recovery_points", match_id=match_id, team_id=LEICESTER_ID)),
        f"recoveries_{match_id}_{view}",
    )


def race_block(match_id, own_shots, rival_shots, rival, view):
    return chart(
        t("How xG built up"),
        t("Each **step** is a shot: the higher the step, the better the chance. A **ball** marks a goal."),
        xg_race(own_shots, rival_shots, rival.team),
        f"race_{match_id}_{view}",
    )


def numbers_block(match_id, leicester, rival):
    return table(
        t("The match in numbers"),
        t("The same measures for both teams, from this match only."),
        numbers_table(leicester, rival),
        f"numbers_{match_id}",
    )


def match_blocks(season, match_id, view):
    leicester, rival = match_rows(season, match_id)
    shots = load("match_shots", match_id=match_id)
    own_shots = shots[shots["team_id"] == LEICESTER_ID]
    rival_shots = shots[shots["team_id"] != LEICESTER_ID]
    left = [
        shot_block(match_id, own_shots, rival_shots, rival, view),
        race_block(match_id, own_shots, rival_shots, rival, view),
    ]
    right = [recovery_block(match_id, view), numbers_block(match_id, leicester, rival)]
    return [
        *score_blocks(leicester, rival),
        *([columns(left, right)] if view == "single" else left + right),
        heading(t("Three findings"), 3),
        html(conclusion_rows(match_conclusions(leicester, rival, season))),
        note(t("One match is a **small sample**: the findings describe this game, not the style of the team.")),
    ]


def screen():
    season = leicester_season()
    options = {row.match_id: match_label(row) for row in season.itertuples()}
    return [
        title(t("Match")),
        compare(
            (t("Match"), t("Compare with (optional)")), options, DEFAULT_MATCH,
            lambda match_id, view: match_blocks(season, match_id, view),
        ),
    ]
