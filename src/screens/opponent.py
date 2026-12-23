from src.blocks import chart, columns, heading, html, note, title
from src.charts import compare_bars
from src.components import fact
from src.config import AVERAGE, BLUE, LEICESTER_ID, MIN_ZONE_RECOVERIES, SHOT_WINDOW
from src.language import t
from src.measures import leicester_row, leicester_rows, load, shot_row
from src.pitch import danger_zone_map, entry_zone_map, flipped_zones
from src.text import number, percent, place, place_from_top


def third_row(side, third):
    rows = leicester_rows("recoveries_by_third")
    return rows[(rows["side"] == side) & (rows["third"] == third)].iloc[0]


def conceded_row(measure, scope="all"):
    rows = leicester_rows("conceded_profile", scope)
    return rows[rows["measure"] == measure].iloc[0]


def penalty_row():
    rows = leicester_rows("goal_sources")
    return rows[(rows["side"] == "scored") & (rows["source"] == "Penalties")].iloc[0]


def against_league(measure, value, average, position, few_matches=False):
    comparison = t(
        "Leicester {value}, league average {average}, {position}", value=value, average=average, position=position
    )
    warning = f" {t('(only 19 matches)')}" if few_matches else ""
    return f"{measure} {comparison}{warning}."


def threats():
    shot, counter = shot_row(), leicester_row("counter_attacks")
    deep, penalties = third_row("own recoveries", "defensive third"), penalty_row()
    return [
        (
            t("Quick shot right after a recovery"),
            against_league(
                t("Shot within {window} s of a recovery.", window=SHOT_WINDOW),
                percent(shot.value), percent(shot.league_average), place(shot.league_rank),
            ),
        ),
        (
            t("Counter-attacks"),
            against_league(
                t("Counter-attacks per match."),
                number(counter.counters_per_match), number(counter.counters_average), place(counter.counters_rank),
            ),
        ),
        (
            t("Attacks starting near their own goal"),
            against_league(
                t("Dangerous attack after a recovery in their own third."),
                percent(deep.value), percent(deep.league_average), place(deep.league_rank),
            ),
        ),
        (
            t("Penalty kicks"),
            against_league(
                t("Goals from penalties."),
                int(penalties.goals), number(penalties.league_average), place_from_top(penalties.league_rank),
            ),
        ),
    ]


def weaknesses():
    crosses = conceded_row("Accurate crosses by opponents")
    headers = conceded_row("Opponent xG from headers")
    corners = conceded_row("Opponent xG from corners", "home")
    ppda = leicester_row("ppda", "home")
    return [
        (
            t("They allowed many accurate crosses"),
            against_league(
                t("Accurate crosses by opponents over the season."),
                int(crosses.value), number(crosses.league_average, 0), place_from_top(crosses.league_rank),
            ),
        ),
        (
            t("Opponents got headed shots away"),
            against_league(
                t("Opponent xG from headers."),
                number(headers.value), number(headers.league_average), place_from_top(headers.league_rank),
            ),
        ),
        (
            t("Corners at Leicester's stadium"),
            against_league(
                t("Opponent xG from corners."),
                number(corners.value), number(corners.league_average), place_from_top(corners.league_rank), True,
            ),
        ),
        (
            t("At home they put little pressure on the build-up"),
            against_league(
                t("PPDA at home, 1st is the most intense pressing."),
                number(ppda.value), number(ppda.league_average), place(ppda.league_rank), True,
            ),
        ),
    ]


def crosses_tip():
    crosses = conceded_row("Accurate crosses by opponents")
    headers = conceded_row("Opponent xG from headers")
    return (
        t("Look for crosses and headers"),
        t(
            "{crosses} accurate crosses by opponents against Leicester ({crosses_place}) "
            "and {xg} opponent xG from headers ({xg_place}).",
            crosses=int(crosses.value),
            crosses_place=place_from_top(crosses.league_rank),
            xg=number(headers.value),
            xg_place=place_from_top(headers.league_rank),
        ),
    )


def cover_tip():
    deep = third_row("own recoveries", "defensive third")
    return (
        t("Protect your back line even when you attack their box"),
        t(
            "{attacks} dangerous Leicester attacks started with a recovery in their own third "
            "({share} of such recoveries, league {average}).",
            attacks=int(deep.dangerous),
            share=percent(deep.value),
            average=percent(deep.league_average),
        ),
    )


def counter_tip():
    shooter = load("counter_shooters", team_id=LEICESTER_ID).iloc[0]
    return (
        t("On the counter, mark {player} first", player=shooter.player_name),
        t(
            "{shots} shots from counter-attacks, {goals} goals and {share} of all Leicester xG from counter-attacks.",
            shots=shooter.shots,
            goals=shooter.goals,
            share=percent(shooter.share, 0),
        ),
    )


def pressing_tip():
    high_press = third_row("opponent recoveries", "attacking third")
    return (
        t("Do not build the plan on winning the ball near their goal"),
        t(
            "{value} of opponent recoveries in Leicester's defensive third led to a dangerous attack, "
            "league average {average} ({place}).",
            value=percent(high_press.value),
            average=percent(high_press.league_average),
            place=place(high_press.league_rank),
        ),
    )


def fact_columns():
    plan = [crosses_tip(), cover_tip(), counter_tip(), pressing_tip()]
    groups = [(t("Watch out for"), threats()), (t("Where to hurt them"), weaknesses()), (t("Match plan"), plan)]
    parts = [[heading(name, 3), *(html(fact(*item)) for item in facts)] for name, facts in groups]
    return columns(*parts, gap="medium")


def loss_chart():
    return chart(
        t("Where losing the ball hurt the most"),
        t(
            "The pitch from your side. Share of Leicester recoveries in each zone followed within {window} s by a shot "
            "or an entry into the box. Asterisk (*): fewer than {minimum} recoveries.",
            window=SHOT_WINDOW,
            minimum=MIN_ZONE_RECOVERIES,
        ),
        danger_zone_map(flipped_zones(leicester_rows("danger_zones")), direction=t("Your attacking direction →")),
        "loss_zones",
    )


def entries_chart():
    return chart(
        t("Where opponents entered Leicester's box from"),
        t(
            "The pitch from your side. Number of passes and carries that ended in the box (corners included), "
            "by starting point. The league average is below."
        ),
        entry_zone_map(leicester_rows("conceded_entries"), t("Your attacking direction →")),
        "entry_zones",
    )


def conceded_chart():
    rows = leicester_rows("goal_sources")
    conceded = rows[rows["side"] == "conceded"].sort_values("goals", ascending=False)
    return chart(
        t("How Leicester conceded ({goals} goals in the season)", goals=int(conceded["goals"].sum())),
        t(
            "Blue bars are goals conceded by Leicester, grey bars are the average team in the league. "
            "A lower bar is better for Leicester."
        ),
        compare_bars(
            [t(source) for source in conceded["source"]],
            conceded["goals"].tolist(),
            conceded["league_average"].tolist(),
            ("Leicester", t("league average")),
            colors=(BLUE, AVERAGE),
            digits=(0, 1),
        ),
        "conceded",
    )


def screen():
    return [
        title(t("How to play against Leicester 2015/16?")),
        fact_columns(),
        note(
            t(
                "The tips come from one season and from on-ball events. "
                "The data does not show where players stood off the ball."
            )
        ),
        columns([loss_chart()], [entries_chart()]),
        conceded_chart(),
    ]
