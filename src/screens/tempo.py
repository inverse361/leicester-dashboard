import pandas as pd

from src.blocks import guided_chart, heading, html, table, title
from src.charts import player_tempo_points
from src.components import conclusion_rows, reading_guide, swatch
from src.config import BLUE, LEICESTER_ID, MIN_MINUTES, MIN_PRESSED_RECEIPTS, ORANGE
from src.language import t
from src.measures import leicester_row, leicester_rows, load, season_correlation, season_values
from src.pitch import SPEED_STRONGEST, faded, speed_zone_map
from src.screens.style import measure_tile, three_findings, tiles_with_note, value_with_rank, venue_row, venues_panel
from src.text import number, percent, place, rank_text

THIRDS = {
    "defensive third": "Defensive third",
    "middle third": "Middle third",
    "attacking third": "Attacking third",
}


def speed(value):
    return f"{number(value, 2)}\u00a0m/s"


def seconds(value):
    return f"{number(value, 2)}\u00a0s"


def measure_tiles():
    return tiles_with_note([
        measure_tile(
            t("Forward speed"),
            leicester_row("forward_speed"),
            speed,
            t("Metres gained towards the goal per second of accurate passes and carries. 1st is the fastest team."),
            season_values("forward_speed"),
            False,
        ),
        measure_tile(
            t("Time on the ball"),
            leicester_row("time_on_ball"),
            seconds,
            t(
                "Median from receiving the ball to playing or losing it. This is time **used**, "
                "not time allowed by the opponent. 1st is the shortest."
            ),
            season_values("time_on_ball"),
            True,
        ),
        measure_tile(
            t("Ball kept under pressure"),
            leicester_row("ball_retention"),
            percent,
            t("Share of receptions under pressure that ended in an accurate pass, a shot or a foul won."),
            season_values("ball_retention"),
            False,
        ),
    ])


def speed_finding():
    row = leicester_row("forward_speed")
    return (
        t("The fastest team in the league at moving forward"),
        t(
            "**{value}** on accurate passes and carries against an average of {average} (**{place}**). "
            "With inaccurate ones included: {all_value} (**{all_place}**).",
            value=speed(row.value),
            average=speed(row.league_average),
            place=place(row.league_rank),
            all_value=speed(row.all_moves_speed),
            all_place=place(row.all_moves_rank),
        ),
    )


def third_rows():
    return leicester_rows("time_on_ball_by_third").set_index("third").loc[list(THIRDS)]


def quick_release_finding():
    row, ranks = leicester_row("time_on_ball"), third_rows()["league_rank"]
    return (
        t("The ball left their feet quickly"),
        t(
            "Half of the receptions lasted less than **{value}**, league average {average} (**{place}**). "
            "League rank by third: defensive **{defence}**, middle **{middle}**, attacking **{attack}**.",
            value=seconds(row.value),
            average=seconds(row.league_average),
            place=place(row.league_rank),
            defence=rank_text(ranks["defensive third"]),
            middle=rank_text(ranks["middle third"]),
            attack=rank_text(ranks["attacking third"]),
        ),
    )


def losses_finding():
    row = leicester_row("ball_retention")
    return (
        t("The price was losing the ball"),
        t(
            "Under pressure they kept **{value}** of receptions, league average {average} (**{place}**). "
            "Without pressure **{free_value}**, league average {free_average} (**{free_place}**).",
            value=percent(row.value),
            average=percent(row.league_average),
            place=place(row.league_rank),
            free_value=percent(row.unpressed_value),
            free_average=percent(row.unpressed_average),
            free_place=place(row.unpressed_rank),
        ),
    )


def zones_guide():
    weak, strong = faded(BLUE, 0.1), faded(BLUE, SPEED_STRONGEST)
    return reading_guide([
        (swatch(strong, strong), t("Blue"), t("faster than the league")),
        (swatch(*[faded(ORANGE, SPEED_STRONGEST)] * 2), t("Orange"), t("slower than the league")),
        (swatch(weak, strong), t("Stronger colour"), t("bigger difference from the league")),
        ("", t("Numbers in a zone"), t("Forward speed in m/s from that place, with the league average below.")),
        (
            "",
            t("Number with a minus"),
            t("The ball lost more metres than it gained. This is common near the opponent's goal line."),
        ),
        ("", t("League rank"), t("Hover over a zone to see it.")),
    ])


def zones_chart():
    return guided_chart(
        t("Where the ball moved forward faster than in the league"),
        zones_guide(),
        speed_zone_map(leicester_rows("forward_speed_zones")),
        "speed_zones",
    )


def players_guide(players):
    return reading_guide(
        [
            (
                "",
                t("How to read it"),
                t("Further **right**: longer on the ball. **Higher**: keeps it more often under pressure."),
            ),
            (
                "",
                t("Who is on the chart"),
                t(
                    "Players with at least {minutes} minutes and {minimum} receptions under pressure.",
                    minutes=MIN_MINUTES,
                    minimum=MIN_PRESSED_RECEIPTS,
                ),
            ),
            (
                "",
                t("Compare within a position"),
                t("Forwards often play first time. Hover over a point to see the position."),
            ),
            (
                "",
                t("Small sample"),
                t(
                    "Only {lowest} to {highest} receptions under pressure each, so gaps of a few percentage points "
                    "**may be down to chance**.",
                    lowest=int(players["pressed_receipts"].min()),
                    highest=int(players["pressed_receipts"].max()),
                ),
            ),
        ],
        wide=True,
    )


def players_chart():
    players = load("player_tempo")
    players = players[players["team_id"] == LEICESTER_ID]
    return guided_chart(
        t("Who played quickly and who kept the ball under pressure"),
        players_guide(players),
        player_tempo_points(players),
        "player_tempo",
    )


def thirds_table():
    rows = [
        {
            t("Part of the pitch"): t(THIRDS[third]),
            t("Leicester (rank)"): value_with_rank(row, seconds),
            t("League average"): seconds(row.league_average),
        }
        for third, row in third_rows().iterrows()
    ]
    return table(
        t("Time on the ball in each third"),
        t(
            "**Median** by the place where the ball was received, 1st is the shortest. "
            "A short time may be a choice or a necessity: the data **does not show how close the opponent was**."
        ),
        pd.DataFrame(rows).set_index(t("Part of the pitch")),
        "thirds",
    )


def venues_table():
    return venues_panel([
        venue_row(t("Forward speed"), lambda scope: leicester_row("forward_speed", scope), speed),
        venue_row(t("Time on the ball"), lambda scope: leicester_row("time_on_ball", scope), seconds),
        venue_row(t("Ball kept under pressure"), lambda scope: leicester_row("ball_retention", scope), percent),
    ])


def possession_caution():
    possession = leicester_row("possession")
    return (
        t("Faster does not mean better"),
        t(
            "Teams with less of the ball usually move it forward faster: the correlation between possession and "
            "forward speed is **{correlation}**. Leicester had **{possession}** possession (**{place}**).",
            correlation=number(season_correlation("forward_speed", "possession"), 2),
            possession=percent(possession.value),
            place=place(possession.league_rank),
        ),
    )


def venue_caution():
    home, away = leicester_row("forward_speed", "home"), leicester_row("forward_speed", "away")
    kept_home, kept_away = leicester_row("ball_retention", "home"), leicester_row("ball_retention", "away")
    return (
        t("This is mainly their away game"),
        t(
            "League rank for forward speed: **{home}** at home and **{away}** away. "
            "For the ball kept under pressure: **{kept_home}** at home and **{kept_away}** away.",
            home=rank_text(home.league_rank),
            away=rank_text(away.league_rank),
            kept_home=rank_text(kept_home.league_rank),
            kept_away=rank_text(kept_away.league_rank),
        ),
    )


def cautions():
    return [
        heading(t("What to keep in mind")),
        html(conclusion_rows([possession_caution(), venue_caution()])),
    ]


def screen():
    return [
        title(t("How fast did Leicester move the ball forward, and what did it cost them?")),
        *measure_tiles(),
        *three_findings([speed_finding(), quick_release_finding(), losses_finding()]),
        zones_chart(),
        players_chart(),
        thirds_table(),
        venues_table(),
        *cautions(),
    ]
