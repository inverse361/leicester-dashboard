import pandas as pd

from src.blocks import buttons, chart, columns, heading, html, note, table, title
from src.charts import league_bars, window_bars
from src.components import conclusion_rows, league_detail, league_strip, number_row, profile_rows
from src.config import LEICESTER_ID, LONG_PASS_LENGTH, MIN_ZONE_RECOVERIES, PITCH_LENGTH, SHOT_WINDOW, SHOT_WINDOWS
from src.language import t, translated
from src.measures import leicester_row, leicester_rows, load, shot_row
from src.pitch import danger_zone_map, route_map
from src.text import number, percent, place, place_from_top, rank_text

ROUTE_FILTERS = {"goals": "Goals", "best": "30 best chances", "all": "All"}


def seconds(value):
    return f"{number(value)} s"


def season_shots():
    frame = load("shot_after_recovery")
    return frame[
        (frame["scope"] == "all") & (frame["definition"] == "full") & (frame["window_seconds"] == SHOT_WINDOW)
    ]


def season_values(name):
    frame = load(name)
    return frame[frame["scope"] == "all"]


def strip(frame, text, lower_is_better):
    teams = [
        (f"{row.team}: {text(row.value)}", row.value, row.team_id == LEICESTER_ID) for row in frame.itertuples()
    ]
    return league_strip(teams, lower_is_better)


def measure_tile(label, row, text, explanation, frame, lower_is_better):
    return (
        label,
        text(row.value),
        league_detail(text(row.league_average), row.league_rank),
        explanation,
        strip(frame, text, lower_is_better),
    )


def measure_tiles():
    tiles = [
        measure_tile(
            t("Shot within {window} s of a recovery", window=SHOT_WINDOW),
            shot_row(),
            percent,
            t("Share of ball recoveries that ended in a shot within {window} seconds.", window=SHOT_WINDOW),
            season_shots(),
            False,
        ),
        measure_tile(
            t("Time from recovery to shot"),
            leicester_row("time_to_shot"),
            seconds,
            t("Median: half of the shots after a recovery came faster. 1st is the fastest team."),
            season_values("time_to_shot"),
            True,
        ),
        measure_tile(
            t("Share of xG from counter-attacks"),
            leicester_row("counter_attacks"),
            percent,
            t("xG is the chance of scoring from a given position. Penalties are not included."),
            season_values("counter_attacks"),
            False,
        ),
        measure_tile(
            t("PPDA (pressing)"),
            leicester_row("ppda"),
            number,
            t("Opponent passes per defensive action. 1st is the most intense pressing."),
            season_values("ppda"),
            True,
        ),
    ]
    how_to_read = t(
        "Each dot is one team, further right means a higher rank. "
        "The blue dot is Leicester, the line is the league average."
    )
    return [html(number_row(tiles)), note(how_to_read)]


def filter_routes(routes, choice):
    if choice == "goals":
        return routes[routes["is_goal"]]
    if choice == "best":
        best = routes.drop_duplicates(["match_id", "spell_id"]).nlargest(30, "xg")
        return routes.merge(best[["match_id", "spell_id"]], on=["match_id", "spell_id"])
    return routes


def routes_title(routes):
    attacks = routes.drop_duplicates(["match_id", "spell_id"])
    goals = int(attacks["is_goal"].sum())
    all_goals = int(leicester_row("goals_after_recovery").all_goals)
    result = t("{goals} of {all_goals} goals", goals=goals, all_goals=all_goals)
    if goals != len(attacks):
        result = t("{attacks} attacks, including {goals}", attacks=len(attacks), goals=result)
    return t("From recovery to shot in {window} seconds: {result}", window=SHOT_WINDOW, result=result)


def routes_chart(choice):
    routes = filter_routes(load("recovery_routes", team_id=LEICESTER_ID), choice)
    return chart(
        routes_title(routes),
        t(
            "The grey dot is where the ball was won, the line is the path of the ball, the mark at the end is a shot "
            "or a goal. Hover over a dot to see the player and the match."
        ),
        route_map(routes),
        "routes",
    )


def zones_chart():
    return chart(
        t("Where recoveries led to a dangerous attack"),
        t(
            "Share of recoveries followed within {window} s by a shot or an entry into the box. A stronger colour means "
            "more often. An asterisk (*) marks fewer than {minimum} recoveries, which is a small sample.",
            window=SHOT_WINDOW,
            minimum=MIN_ZONE_RECOVERIES,
        ),
        danger_zone_map(leicester_rows("danger_zones")),
        "zones",
    )


def league_chart():
    return chart(
        t("Shot within {window} s of a recovery: the whole league", window=SHOT_WINDOW),
        t(
            "A longer bar means more recoveries turned into a quick shot. "
            "The blue bar is Leicester, the light grey one is the league average."
        ),
        league_bars(season_shots()),
        "league",
    )


def windows_chart():
    rows = [shot_row(window=window) for window in SHOT_WINDOWS]
    lowest = max(int(row.league_rank) for row in rows)
    others = f" {t('or')} ".join(str(window) for window in SHOT_WINDOWS if window != SHOT_WINDOW)
    return chart(
        t("What if the limit were {others} seconds instead of {window}?", others=others, window=SHOT_WINDOW),
        t(
            "The {window}-second limit is an arbitrary choice, so others are checked too. The bars show the share of recoveries "
            "that ended in a shot within that time. Leicester rank {lowest} or higher in the league every time.",
            window=SHOT_WINDOW,
            lowest=rank_text(lowest),
        ),
        window_bars(rows),
        "windows",
    )


def value_with_rank(row, text):
    return f"{text(row.value)} ({rank_text(row.league_rank)})"


def venue_row(label, loader, text):
    home, away = loader("home"), loader("away")
    return {
        t("Measure"): label,
        t("Home (rank)"): value_with_rank(home, text),
        t("League at home"): text(home.league_average),
        t("Away (rank)"): value_with_rank(away, text),
        t("League away"): text(away.league_average),
    }


def venues_table():
    danger = t("Dangerous attack within {window} s of a recovery", window=SHOT_WINDOW)
    rows = [
        venue_row(t("Shot within {window} s of a recovery", window=SHOT_WINDOW), shot_row, percent),
        venue_row(danger, lambda scope: leicester_row("danger_after_recovery", scope), percent),
        venue_row(t("Time from recovery to shot"), lambda scope: leicester_row("time_to_shot", scope), seconds),
        venue_row(t("Share of xG from counter-attacks"), lambda scope: leicester_row("counter_attacks", scope), percent),
        venue_row("PPDA", lambda scope: leicester_row("ppda", scope), number),
    ]
    return table(
        t("Home and away"),
        t("The rank among the 20 teams is in brackets. Only 19 matches each, so small differences may be down to chance."),
        pd.DataFrame(rows).set_index(t("Measure")),
        "venues",
    )


def deep_ranks_text():
    frame = load("deep_danger_windows")
    leicester = frame[frame["team_id"] == LEICESTER_ID]
    return ", ".join(f"{row.window_seconds} s: {rank_text(row.league_rank)}" for row in leicester.itertuples())


def quick_shot_finding():
    shot, goals = shot_row(), leicester_row("goals_after_recovery")
    return (
        t("Recoveries turned into a quick shot more often than elsewhere"),
        t(
            "{shots} of {recoveries} recoveries, {value} against an average of {average} ({place}). "
            "{goals} of {all_goals} goals came within {window} s of a recovery, {goals_place}.",
            shots=int(shot.recoveries_with_shot),
            recoveries=int(shot.recoveries),
            value=percent(shot.value),
            average=percent(shot.league_average),
            place=place(shot.league_rank),
            goals=int(goals.value),
            all_goals=int(goals.all_goals),
            window=SHOT_WINDOW,
            goals_place=place_from_top(goals.league_rank),
        ),
    )


def deep_recovery_finding():
    deep = leicester_rows("recoveries_by_third")
    deep = deep[(deep["side"] == "own recoveries") & (deep["third"] == "defensive third")].iloc[0]
    return (
        t("Dangerous even after winning the ball near their own goal"),
        t(
            "{value} of recoveries in their own third led to a dangerous attack, league average {average}. "
            "League rank for different limits: {ranks}.",
            value=percent(deep.value),
            average=percent(deep.league_average),
            ranks=deep_ranks_text(),
        ),
    )


def counter_finding():
    counter, ppda = leicester_row("counter_attacks"), leicester_row("ppda")
    return (
        t("Many counter-attacks, little high pressing"),
        t(
            "{counters} counter-attacks per match against an average of {average} ({place}). "
            "PPDA {ppda}, which is {ppda_place} for pressing intensity.",
            counters=number(counter.counters_per_match),
            average=number(counter.counters_average),
            place=place(counter.counters_rank),
            ppda=number(ppda.value),
            ppda_place=place(ppda.league_rank),
        ),
    )


def season_conclusions():
    items = [quick_shot_finding(), deep_recovery_finding(), counter_finding()]
    return [
        heading(t("Three findings")),
        html(conclusion_rows(items)),
        note(t("The findings describe one season of 38 matches. They show what happened, not why.")),
    ]


def ratio(value):
    return number(value, 2)


def small_ratio(value):
    return number(value, 3)


def profile_measures():
    return [
        ("pass_share", percent, t("Share of passes"), t("Team passes out of all passes in the match, average of all matches.")),
        ("pass_accuracy", percent, t("Pass accuracy"), t("Share of passes that reached a teammate.")),
        (
            "long_passes", percent, t("Long passes"),
            t("Share of passes of at least {length} units, on a pitch {pitch} units long.",
              length=LONG_PASS_LENGTH, pitch=PITCH_LENGTH),
        ),
        (
            "forward_play", ratio, t("Forward play"),
            t("Part of the distance covered by accurate passes and carries that went towards the opponent's goal."),
        ),
        ("shot_quality", small_ratio, t("Shot quality"), t("Mean xG of an open-play shot.")),
        ("recoveries_per_match", number, t("Recoveries per match"), t("How many times the team won the ball.")),
    ]


def profile_summary():
    values = {name: text(leicester_row(name).value) for name, text, _, _ in profile_measures()}
    return t(
        "Leicester made only {pass_share} of the passes in their matches and completed {pass_accuracy} of them, but "
        "{long_passes} were long, no team played forward more ({forward_play}) and none won the ball more often "
        "({recoveries_per_match} times per match).",
        **{name: value for name, value in values.items() if name != "shot_quality"},
    )


def closest_in_shot_quality():
    teams = season_values("shot_quality")
    return teams[teams["team_id"] != LEICESTER_ID].nlargest(1, "value").iloc[0]


def style_profile():
    rows = [
        measure_tile(label, leicester_row(name), text, explanation, season_values(name), False)
        for name, text, label, explanation in profile_measures()
    ]
    closest = closest_in_shot_quality()
    how_to_read = t(
        "These are features of style, not grades: further right means more, not better. "
        "In shot quality {team} are practically level with Leicester ({value}), so first place there is not a clear lead.",
        team=closest.team,
        value=small_ratio(closest.value),
    )
    return [heading(t("Style profile")), note(profile_summary()), html(profile_rows(rows)), note(how_to_read)]


def screen():
    return [
        title(t("What set Leicester apart in 2015/16?")),
        *measure_tiles(),
        *season_conclusions(),
        *style_profile(),
        buttons(t("Show attacks"), translated(ROUTE_FILTERS), "goals", lambda choice: [routes_chart(choice)]),
        columns([zones_chart(), windows_chart()], [league_chart()]),
        venues_table(),
    ]
