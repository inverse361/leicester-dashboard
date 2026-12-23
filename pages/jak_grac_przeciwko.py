import streamlit as st

from src.charts import compare_bars
from src.config import LEICESTER_ID, MIN_ZONE_RECOVERIES, MUTED, ORANGE, SHOT_WINDOW
from src.measures import leicester_row, leicester_rows, load, shot_row
from src.pitch import danger_zone_map, entry_zone_map, flipped_zones
from src.text import number, percent, place, place_from_top
from src.ui import chart_block, fact, footer

RIVAL_DIRECTION = "Twój kierunek ataku →"


def third_row(side, third):
    rows = leicester_rows("recoveries_by_third")
    return rows[(rows["side"] == side) & (rows["third"] == third)].iloc[0]


def conceded_row(measure, scope="all"):
    rows = leicester_rows("conceded_profile", scope)
    return rows[rows["measure"] == measure].iloc[0]


def penalty_row():
    rows = leicester_rows("goal_sources")
    return rows[(rows["side"] == "strzelone") & (rows["source"] == "Karne")].iloc[0]


def against_league(value, average, position, note=""):
    return f"Leicester {value}, średnia ligi {average}, {position}{note}."


def threats():
    shot, counter = shot_row(), leicester_row("counter_attacks")
    deep, penalties = third_row("własne odbiory", "tercja obronna"), penalty_row()
    return [
        (
            "Szybki strzał zaraz po odbiorze",
            f"Strzał w {SHOT_WINDOW} s po odbiorze. "
            + against_league(percent(shot.value), percent(shot.league_average), place(shot.league_rank)),
        ),
        (
            "Kontrataki",
            "Kontry na mecz. "
            + against_league(
                number(counter.counters_per_match), number(counter.counters_average), place(counter.counters_rank)
            ),
        ),
        (
            "Akcje zaczynane spod własnej bramki",
            "Groźna akcja po odbiorze we własnej tercji. "
            + against_league(percent(deep.value), percent(deep.league_average), place(deep.league_rank)),
        ),
        (
            "Rzuty karne",
            "Gole z karnych. "
            + against_league(int(penalties.goals), number(penalties.league_average), place_from_top(penalties.league_rank)),
        ),
    ]


def weaknesses():
    crosses = conceded_row("Celne dośrodkowania rywali")
    headers = conceded_row("xG rywali po strzałach głową")
    corners = conceded_row("xG rywali po rożnych", "home")
    ppda = leicester_row("ppda", "home")
    return [
        (
            "Dopuszczali dużo celnych dośrodkowań",
            "Celne dośrodkowania rywali w sezonie. "
            + against_league(int(crosses.value), number(crosses.league_average, 0), place_from_top(crosses.league_rank)),
        ),
        (
            "Rywale dochodzili do strzałów głową",
            "xG rywali po strzałach głową. "
            + against_league(number(headers.value), number(headers.league_average), place_from_top(headers.league_rank)),
        ),
        (
            "Rzuty rożne na stadionie Leicester",
            "xG rywali po rożnych. "
            + against_league(
                number(corners.value), number(corners.league_average), place_from_top(corners.league_rank), " (tylko 19 meczów)"
            ),
        ),
        (
            "U siebie słabo naciskali na rozegranie",
            "PPDA w domu, 1. miejsce to najostrzejszy pressing. "
            + against_league(
                number(ppda.value), number(ppda.league_average), place(ppda.league_rank), " (tylko 19 meczów)"
            ),
        ),
    ]


def match_plan():
    crosses = conceded_row("Celne dośrodkowania rywali")
    headers = conceded_row("xG rywali po strzałach głową")
    deep = third_row("własne odbiory", "tercja obronna")
    high_press = third_row("odbiory rywali", "tercja ataku")
    shooter = load("counter_shooters", team_id=LEICESTER_ID).iloc[0]
    return [
        (
            "Szukaj dośrodkowań i strzałów głową",
            f"{int(crosses.value)} celnych dośrodkowań rywali przeciwko Leicester ({place_from_top(crosses.league_rank)}) "
            f"i {number(headers.value)} xG rywali po strzałach głową ({place_from_top(headers.league_rank)}).",
        ),
        (
            "Zabezpiecz tyły także wtedy, gdy atakujesz ich pole karne",
            f"{int(deep.dangerous)} groźnych akcji Leicester zaczęło się od odbioru we własnej tercji "
            f"({percent(deep.value)} takich odbiorów, liga {percent(deep.league_average)}).",
        ),
        (
            f"Przy kontrze najpierw pilnuj: {shooter.player_name}",
            f"{shooter.shots} strzałów po kontrach, {shooter.goals} goli i {percent(shooter.share, 0)} "
            "całego xG Leicester z kontrataków.",
        ),
        (
            "Nie opieraj planu na odbiorze pod ich bramką",
            f"Odbiór rywala w tercji obronnej Leicester dawał groźną akcję w {percent(high_press.value)} "
            f"przypadków, średnia ligi {percent(high_press.league_average)} "
            f"({place(high_press.league_rank)}).",
        ),
    ]


def show_columns():
    groups = [("Uważaj na", threats(), 17), ("Gdzie ich ugryźć", weaknesses(), 17), ("Plan na mecz", match_plan(), 20)]
    for column, (title, facts, size) in zip(st.columns([1, 1, 1.35], gap="large"), groups):
        with column:
            st.markdown(f"### {title}")
            for headline, evidence in facts:
                fact(headline, evidence, size)


def show_maps():
    left, right = st.columns(2, gap="large")
    with left:
        chart_block(
            "Gdzie strata piłki bolała najbardziej",
            f"Boisko z Twojej strony. Procent odbiorów Leicester w danej strefie, po których w {SHOT_WINDOW} s był strzał "
            f"albo wejście w pole karne. Gwiazdka (*): mniej niż {MIN_ZONE_RECOVERIES} odbiorów.",
            danger_zone_map(flipped_zones(leicester_rows("danger_zones")), direction=RIVAL_DIRECTION),
            "loss_zones",
        )
    with right:
        chart_block(
            "Skąd rywale wchodzili w pole karne Leicester",
            "Boisko z Twojej strony. Liczba podań i prowadzeń piłki zakończonych w polu karnym (także z rożnych), "
            "według miejsca startu. Niżej średnia ligi.",
            entry_zone_map(leicester_rows("conceded_entries"), RIVAL_DIRECTION),
            "entry_zones",
        )


def show_conceded_goals():
    rows = leicester_rows("goal_sources")
    conceded = rows[rows["side"] == "stracone"].sort_values("goals", ascending=False)
    chart_block(
        f"Jak Leicester traciło bramki ({int(conceded['goals'].sum())} w sezonie)",
        "Pomarańczowe słupki to gole stracone przez Leicester, szare to średnia drużyny w lidze. "
        "Niższy słupek jest lepszy dla Leicester.",
        compare_bars(
            conceded["source"].tolist(),
            conceded["goals"].tolist(),
            conceded["league_average"].tolist(),
            ("Leicester", "średnia ligi"),
            colors=(ORANGE, MUTED),
            digits=(0, 1),
        ),
        "conceded",
    )


st.title("Jak grać przeciwko Leicester 2015/16?")
show_columns()
st.caption(
    "Wskazówki wynikają z jednego sezonu i ze zdarzeń z piłką. Dane nie pokazują ustawienia zawodników bez piłki."
)
show_maps()
show_conceded_goals()
footer()
