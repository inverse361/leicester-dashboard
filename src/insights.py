from src.config import SHOT_WINDOW
from src.language import t
from src.text import compared_to, number, percent

UNUSUAL = {
    "ppda": (
        "Pressing was looser than usual",
        "Pressing was tighter than usual",
        "PPDA **{value}**, average over 38 matches {average}. A lower number means more intense pressing.",
    ),
    "counter_shots": (
        "More shots from counter-attacks than usual",
        "Fewer shots from counter-attacks than usual",
        "From counter-attacks: **{value}**, match average {average}.",
    ),
    "dangerous_recoveries": (
        "More dangerous attacks after recoveries than usual",
        "Fewer dangerous attacks after recoveries than usual",
        "A shot or an entry into the box within {window} s of a recovery: **{value}**, match average {average}.",
    ),
    "rival_shots": (
        "The opponent shot more often than usual",
        "The opponent shot less often than usual",
        "Opponent shots: **{value}**, match average {average}.",
    ),
}


def result_text(goals_for, goals_against):
    if goals_for > goals_against:
        return t("won")
    if goals_for < goals_against:
        return t("lost")
    return t("drew")


def xg_conclusion(leicester, rival):
    difference = leicester.xg - rival.xg
    if abs(difference) < 0.3:
        headline = t("The chances were even")
    elif difference > 0:
        headline = t("Leicester had the better chances")
    else:
        headline = t("The opponent had the better chances ({team})", team=rival.team)
    evidence = t(
        "xG **{own_xg}** to **{rival_xg}**, shots **{own_shots}:{rival_shots}**. Leicester {result} **{goals_for}:{goals_against}**.",
        own_xg=number(leicester.xg, 2),
        rival_xg=number(rival.xg, 2),
        own_shots=leicester.shots,
        rival_shots=rival.shots,
        result=result_text(leicester.goals_for, leicester.goals_against),
        goals_for=leicester.goals_for,
        goals_against=leicester.goals_against,
    )
    return headline, evidence


def recovery_conclusion(leicester, season_share):
    share = 100 * leicester.recoveries_to_shot / leicester.recoveries
    headline = t(
        "Recoveries ending in a shot within {window} seconds: {count}",
        window=SHOT_WINDOW,
        count=leicester.recoveries_to_shot,
    )
    evidence = t(
        "That is **{share}** of {recoveries} recoveries, **{comparison}** Leicester's season average ({average}). "
        "Worth **{xg}** xG in total.",
        share=percent(share),
        recoveries=leicester.recoveries,
        comparison=compared_to(share, season_share),
        average=percent(season_share),
        xg=number(leicester.recovery_xg, 2),
    )
    return headline, evidence


def most_unusual_conclusion(leicester, season):
    distance = {
        column: (getattr(leicester, column) - season[column].mean()) / season[column].std() for column in UNUSUAL
    }
    column = max(distance, key=lambda name: abs(distance[name]))
    higher, lower, evidence = UNUSUAL[column]
    details = t(
        evidence,
        value=number(getattr(leicester, column), 1 if column == "ppda" else 0),
        average=number(season[column].mean()),
        window=SHOT_WINDOW,
    )
    summary = t("Of the four measures checked, this one was furthest from the average.")
    return t(higher if distance[column] > 0 else lower), f"{details} {summary}"


def match_conclusions(leicester, rival, season):
    season_share = 100 * season["recoveries_to_shot"].sum() / season["recoveries"].sum()
    return [
        xg_conclusion(leicester, rival),
        recovery_conclusion(leicester, season_share),
        most_unusual_conclusion(leicester, season),
    ]
