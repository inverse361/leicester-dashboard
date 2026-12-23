import streamlit as st

from src.charts import chain_bars, percentile_bars
from src.config import HIGH_PERCENTILE, KEY_PLAYERS, LEICESTER_ID, MIN_MINUTES, SHOT_WINDOW
from src.measures import load
from src.pitch import recovery_map
from src.text import number, surname, surname_chain
from src.ui import card_grid, chart_block, footer, player_card, table_block

MEASURE_LABELS = {
    "recoveries": "Odbiory piłki",
    "recoveries_to_shot": f"Odbiory zakończone strzałem w {SHOT_WINDOW} s",
    "fast_attacks": "Udział w akcjach po odbiorze",
    "fast_attack_xg": f"xG ze strzałów w {SHOT_WINDOW} s po odbiorze",
    "created_xg": "xG sytuacji stworzonych podaniem",
    "box_entries": "Podania i wejścia w pole karne",
    "pressures": "Naciskanie rywala z piłką",
    "clearances_and_blocks": "Wybicia i bloki",
}
SHORT_LABELS = {
    "recoveries": "Odbiory piłki",
    "recoveries_to_shot": "Odbiory ze strzałem",
    "fast_attacks": "Akcje po odbiorze",
    "fast_attack_xg": "xG po odbiorze",
    "created_xg": "xG z podań",
    "box_entries": "Piłki w pole karne",
    "pressures": "Naciskanie rywala",
    "clearances_and_blocks": "Wybicia i bloki",
}
PEER_NAMES = {
    "Bramkarz": "bramkarzy",
    "Środkowy obrońca": "środkowych obrońców",
    "Boczny obrońca": "bocznych obrońców",
    "Środkowy pomocnik": "środkowych pomocników",
    "Ofensywny pomocnik": "ofensywnych pomocników",
    "Skrzydłowy": "skrzydłowych",
    "Napastnik": "napastników",
}


def leicester_players():
    frame = load("player_measures")
    frame = frame[frame["team_id"] == LEICESTER_ID]
    order = {name: position for position, name in enumerate(MEASURE_LABELS)}
    frame = frame.assign(label=frame["measure"].map(MEASURE_LABELS), order=frame["measure"].map(order))
    return frame.sort_values("order")


def card_sentence(first, top):
    if top.percentile < HIGH_PERCENTILE:
        return "W tych miarach nie wyróżnia się na tle innych. Nie pokazują one ustawiania się i krycia."
    peers = f"{int(top.peers)} {PEER_NAMES[first.position_group]}"
    return f"{SHORT_LABELS[top.measure]}: {int(top.league_rank)}.\u00a0miejsce na\u00a0{peers} w\u00a0lidze."


def key_player_card(player):
    first = player.iloc[0]
    best = player[player["total"] >= 1].nlargest(3, "percentile")
    return player_card(
        first.player_name,
        f"{first.position_group} · {number(first.minutes, 0)} min",
        card_sentence(first, best.iloc[0]),
        [
            (SHORT_LABELS[row.measure], number(row.percentile, 0), row.percentile >= HIGH_PERCENTILE)
            for row in best.itertuples()
        ],
    )


def show_key_players(players):
    st.markdown("### Kluczowi zawodnicy")
    st.caption(
        "Trzy miary na 90 minut, w których zawodnik wypada najlepiej na tle ligi na swojej pozycji. Liczba obok miary to "
        "percentyl: 90 oznacza wynik lepszy niż u 90% porównywanych graczy. "
        f"Niebieska liczba to co najmniej {HIGH_PERCENTILE}, szara mniej. "
        f"„Po odbiorze” i „ze strzałem” oznacza do {SHOT_WINDOW} s od odbioru piłki. "
        "Miary nie obejmują ustawiania się i krycia, więc obrońców opisują tylko częściowo."
    )
    card_grid([key_player_card(players[players["player_name"] == name]) for name in KEY_PLAYERS])


def totals_table(player):
    table = player[["label", "total", "value"]].copy()
    table["total"] = [number(value, 0 if value == int(value) else 2) for value in table["total"]]
    table["value"] = [number(value, 2) for value in table["value"]]
    table.columns = ["Miara", "W sezonie", "Na 90 minut"]
    return table.set_index("Miara")


def show_profile(player):
    first = player.iloc[0]
    title = f"{first.player_name}: miary na 90 minut"
    if not first.has_enough_minutes:
        note = f"Tylko {number(first.minutes, 0)} minut (próg {MIN_MINUTES}), dlatego bez porównania z ligą."
        table_block(title, note, totals_table(player), "profile")
    elif first.position_group == "Bramkarz":
        note = "Te miary opisują grę w polu, więc dla bramkarza nie pokazujemy porównania z ligą."
        table_block(title, note, totals_table(player), "profile")
    else:
        note = (
            f"Percentyl na tle {int(first.peers)} {PEER_NAMES[first.position_group]} z ligi, którzy grali "
            f"co najmniej {MIN_MINUTES} minut. Dłuższy pasek = częściej niż inni. Najedź, żeby zobaczyć wartość."
        )
        chart_block(title, note, percentile_bars(player), "profile")


def show_recoveries(player):
    first = player.iloc[0]
    recoveries = load("recovery_points", match_id=None, team_id=LEICESTER_ID)
    own = recoveries[recoveries["player_id"] == first.player_id]
    chart_block(
        f"{first.player_name}: gdzie odbierał piłkę ({len(own)})",
        f"Każdy punkt to odbiór w sezonie. Romb: potem padł strzał w ciągu {SHOT_WINDOW} sekund.",
        recovery_map(own),
        "player_recoveries",
    )


def show_chains():
    chains = load("player_chains", team_id=LEICESTER_ID)
    chains["chain"] = chains["chain"].map(surname_chain)
    shared = chains[chains["players_in_chain"] >= 2]
    pairs = shared.groupby(["recovered_by", "shot_by"], as_index=False)[["times", "goals", "xg"]].sum()
    pairs = pairs[pairs["recovered_by"] != pairs["shot_by"]]
    pairs["chain"] = pairs["recovered_by"].map(surname) + " … " + pairs["shot_by"].map(surname)
    left, right = st.columns(2, gap="large")
    with left:
        chart_block(
            "Najczęstsze łańcuchy od odbioru do strzału",
            f"Kolejni zawodnicy przy piłce w akcjach zakończonych strzałem w {SHOT_WINDOW} s. Dokładne powtórki są rzadkie, "
            "więc to mała próba.",
            chain_bars(shared.head(10)),
            "chains",
        )
    with right:
        chart_block(
            "Kto odbierał, a kto strzelał",
            "Pierwszy i ostatni zawodnik tej samej akcji, bez względu na to, kto dotknął piłki po drodze.",
            chain_bars(pairs.nlargest(10, ["times", "xg"])),
            "pairs",
        )


players = leicester_players()
st.title("Zawodnicy")
show_key_players(players)
st.markdown("### Wybierz zawodnika")
names = players.drop_duplicates("player_name").sort_values("minutes", ascending=False)["player_name"].tolist()
chosen = st.selectbox("Zawodnik Leicester", names, index=names.index("N'Golo Kanté"), filter_mode=None)
selected = players[players["player_name"] == chosen]
left, right = st.columns(2, gap="large")
with left:
    show_profile(selected)
with right:
    show_recoveries(selected)
st.markdown("### Łańcuchy akcji")
show_chains()
footer()
