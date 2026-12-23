from src.config import SHOT_WINDOW
from src.text import compared_to, number, percent, plural

SHOTS = ("strzał", "strzały", "strzałów")


def result_text(goals_for, goals_against):
    if goals_for > goals_against:
        return "wygrało"
    if goals_for < goals_against:
        return "przegrało"
    return "zremisowało"


def xg_conclusion(leicester, rival):
    difference = leicester.xg - rival.xg
    if abs(difference) < 0.3:
        headline = "Sytuacje bramkowe były wyrównane"
    elif difference > 0:
        headline = "Leicester miało lepsze sytuacje"
    else:
        headline = f"Lepsze sytuacje miał rywal ({rival.team})"
    evidence = (
        f"xG {number(leicester.xg, 2)} do {number(rival.xg, 2)}, strzały {leicester.shots}:{rival.shots}. "
        f"Leicester {result_text(leicester.goals_for, leicester.goals_against)} "
        f"{leicester.goals_for}:{leicester.goals_against}."
    )
    return headline, evidence


def recovery_conclusion(leicester, season_share):
    share = 100 * leicester.recoveries_to_shot / leicester.recoveries
    headline = f"Po odbiorach: {plural(leicester.recoveries_to_shot, *SHOTS)} w {SHOT_WINDOW} sekund"
    evidence = (
        f"To {percent(share)} z {leicester.recoveries} odbiorów, "
        f"{compared_to(share, season_share)} średnio w sezonie Leicester ({percent(season_share)}). "
        f"Łącznie warte {number(leicester.recovery_xg, 2)} xG."
    )
    return headline, evidence


def unusual_candidates():
    return {
        "ppda": (
            "Pressing był {direction} niż zwykle",
            ("luźniejszy", "ostrzejszy"),
            "PPDA {value}, średnia z 38 meczów {average}. Niższa liczba to ostrzejszy pressing.",
        ),
        "counter_shots": (
            "Strzałów po kontrach było {direction} niż zwykle",
            ("więcej", "mniej"),
            "Po kontrach: {value}, średnio na mecz {average}.",
        ),
        "dangerous_recoveries": (
            "Groźnych akcji po odbiorze było {direction} niż zwykle",
            ("więcej", "mniej"),
            f"Strzał albo wejście w pole karne w {SHOT_WINDOW} s po odbiorze: {{value}}, średnio na mecz {{average}}.",
        ),
        "rival_shots": (
            "Rywal strzelał {direction} niż zwykle",
            ("częściej", "rzadziej"),
            "Strzały rywala: {value}, średnio na mecz {average}.",
        ),
    }


def most_unusual_conclusion(leicester, season):
    candidates = unusual_candidates()
    distance = {
        column: (getattr(leicester, column) - season[column].mean()) / season[column].std()
        for column in candidates
    }
    column = max(distance, key=lambda name: abs(distance[name]))
    headline, directions, evidence = candidates[column]
    value, average = getattr(leicester, column), season[column].mean()
    return (
        headline.format(direction=directions[0] if distance[column] > 0 else directions[1]),
        evidence.format(
            value=number(value, 1 if column == "ppda" else 0),
            average=number(average),
        )
        + " Z czterech sprawdzonych miar ta najbardziej odbiegała od średniej.",
    )


def match_conclusions(leicester, rival, season):
    season_share = 100 * season["recoveries_to_shot"].sum() / season["recoveries"].sum()
    return [
        xg_conclusion(leicester, rival),
        recovery_conclusion(leicester, season_share),
        most_unusual_conclusion(leicester, season),
    ]
