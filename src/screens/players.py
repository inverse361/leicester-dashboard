from src.blocks import chart, columns, heading, html, note, select, table, title
from src.charts import chain_bars, percentile_bars, player_bars
from src.components import card_grid, player_card
from src.config import HIGH_PERCENTILE, KEY_PLAYERS, LEICESTER_ID, MIN_MINUTES, SHOT_WINDOW
from src.language import t
from src.measures import load
from src.pitch import recovery_map, xt_zone_map
from src.text import number, rank_text, surname, surname_chain

DEFAULT_PLAYER = "N'Golo Kanté"
MEASURE_LABELS = {
    "recoveries": "Ball recoveries",
    "recoveries_to_shot": "Recoveries ending in a shot within {window} s",
    "fast_attacks": "Involvement in attacks after a recovery",
    "fast_attack_xg": "xG of shots within {window} s of a recovery",
    "created_xg": "xG of chances created by passes",
    "box_entries": "Passes and carries into the box",
    "pressures": "Pressing the ball carrier",
    "clearances_and_blocks": "Clearances and blocks",
    "xt": "Danger added by passes and carries (xT)",
}
SHORT_LABELS = {
    "recoveries": "Ball recoveries",
    "recoveries_to_shot": "Recoveries to shot",
    "fast_attacks": "Quick attacks",
    "fast_attack_xg": "Quick attack xG",
    "created_xg": "xG from passes",
    "box_entries": "Balls into the box",
    "pressures": "Pressures",
    "clearances_and_blocks": "Clearances and blocks",
    "xt": "Danger added (xT)",
}
PEER_NAMES = {
    "Goalkeeper": "goalkeepers",
    "Centre-back": "centre-backs",
    "Full-back": "full-backs",
    "Central midfielder": "central midfielders",
    "Attacking midfielder": "attacking midfielders",
    "Winger": "wingers",
    "Forward": "forwards",
}


def leicester_players():
    frame = load("player_measures")
    frame = frame[frame["team_id"] == LEICESTER_ID]
    labels = {name: t(label, window=SHOT_WINDOW) for name, label in MEASURE_LABELS.items()}
    order = {name: position for position, name in enumerate(MEASURE_LABELS)}
    frame = frame.assign(label=frame["measure"].map(labels), order=frame["measure"].map(order))
    return frame.sort_values("order")


def card_sentence(first, top):
    if top.percentile < HIGH_PERCENTILE:
        return t("Does not stand out in these measures. They do not show positioning and marking.")
    return t(
        "{measure}: **{rank}** of {peers} {group} in the league.",
        measure=t(SHORT_LABELS[top.measure]),
        rank=rank_text(top.league_rank),
        peers=int(top.peers),
        group=t(PEER_NAMES[first.position_group]),
    )


def key_player_card(player):
    first = player.iloc[0]
    best = player[player["total"] >= 1].nlargest(3, "percentile")
    return player_card(
        first.player_name,
        f"{t(first.position_group)} · {number(first.minutes, 0)}\u00a0min",
        card_sentence(first, best.iloc[0]),
        [
            (t(SHORT_LABELS[row.measure]), number(row.percentile, 0), row.percentile >= HIGH_PERCENTILE)
            for row in best.itertuples()
        ],
    )


def key_players(players):
    cards = [key_player_card(players[players["player_name"] == name]) for name in KEY_PLAYERS]
    how_to_read = t(
        "Three measures **per 90 minutes** in which the player ranks best against others in his position in the league. "
        "The number next to a measure is a **percentile**: 90 means better than 90% of the players compared. "
        "A **blue number** is at least {high}, a **grey one** is lower. Recoveries to shot and quick attacks cover up to "
        "{window} s after the ball is won. The measures **do not cover positioning and marking**, "
        "so they describe defenders only in part.",
        high=HIGH_PERCENTILE,
        window=SHOT_WINDOW,
    )
    return [heading(t("Key players")), note(how_to_read), html(card_grid(cards))]


def totals_table(player):
    table = player[["label", "total", "value"]].copy()
    table["total"] = [number(value, 0 if value == int(value) else 2) for value in table["total"]]
    table["value"] = [number(value, 2) for value in table["value"]]
    table.columns = [t("Measure"), t("Season total"), t("Per 90 minutes")]
    return table.set_index(t("Measure"))


def profile_block(player):
    first = player.iloc[0]
    name = t("{player}: measures per 90 minutes", player=first.player_name)
    if not first.has_enough_minutes:
        how_to_read = t(
            "**Only {minutes} minutes** (minimum {minimum}), so there is no comparison with the league.",
            minutes=number(first.minutes, 0),
            minimum=MIN_MINUTES,
        )
        return table(name, how_to_read, totals_table(player), "profile")
    if first.position_group == "Goalkeeper":
        how_to_read = t("These measures describe outfield play, so the goalkeeper is not compared with the league.")
        return table(name, how_to_read, totals_table(player), "profile")
    how_to_read = t(
        "**Percentile** among {peers} {group} in the league with at least {minimum} minutes. "
        "A **longer bar** = more often than others. Hover to see the value.",
        peers=int(first.peers),
        group=t(PEER_NAMES[first.position_group]),
        minimum=MIN_MINUTES,
    )
    return chart(name, how_to_read, percentile_bars(player), "profile")


def recoveries_chart(player):
    first = player.iloc[0]
    recoveries = load("recovery_points", match_id=None, team_id=LEICESTER_ID)
    own = recoveries[recoveries["player_id"] == first.player_id]
    return chart(
        t("{player}: where he won the ball ({count})", player=first.player_name, count=len(own)),
        t("Each **point** is a recovery in the season. **Diamond**: a shot followed within {window} seconds.", window=SHOT_WINDOW),
        recovery_map(own),
        "player_recoveries",
    )


def xt_zones_chart():
    return chart(
        t("How dangerous each part of the pitch is"),
        t(
            "The **number** is the chance, in percent, that a team with the ball in this zone goes on to score. "
            "It is based on the whole league. A **stronger colour** means a higher chance."
        ),
        xt_zone_map(load("xt_zone_values")),
        "xt_zones",
    )


def xt_place(player):
    if player.position_group == "Goalkeeper":
        return t(player.position_group)
    return t(
        "{rank} of {peers} {group} in the league",
        rank=rank_text(player.league_rank),
        peers=int(player.peers),
        group=t(PEER_NAMES[player.position_group]),
    )


def xt_players_chart(players):
    ranked = players[(players["measure"] == "xt") & players["has_enough_minutes"]].sort_values("value", ascending=False)
    ranked = ranked.assign(detail=[xt_place(player) for player in ranked.itertuples()])
    kante = ranked[ranked["player_name"] == DEFAULT_PLAYER].iloc[0]
    return chart(
        t("Who moved the ball to more dangerous places"),
        t(
            "**xT per 90 minutes**: how much the player's accurate passes and carries raised the chance of a goal. "
            "Moving the ball backwards counts against him. Minimum {minimum} minutes. "
            "This is **not Kanté's strength**: {place}.",
            minimum=MIN_MINUTES,
            place=kante.detail,
        ),
        player_bars(ranked),
        "xt_players",
    )


def chains_chart(chains):
    return chart(
        t("Most common chains from recovery to shot"),
        t(
            "**Consecutive players** on the ball in attacks that ended in a shot within {window} s. "
            "Exact repeats are rare, so this is a **small sample**.",
            window=SHOT_WINDOW,
        ),
        chain_bars(chains.head(10)),
        "chains",
    )


def pairs_chart(chains):
    pairs = chains.groupby(["recovered_by", "shot_by"], as_index=False)[["times", "goals", "xg"]].sum()
    pairs = pairs[pairs["recovered_by"] != pairs["shot_by"]]
    pairs["chain"] = pairs["recovered_by"].map(surname) + " … " + pairs["shot_by"].map(surname)
    return chart(
        t("Who won the ball and who took the shot"),
        t("The **first and last player** of the same attack, no matter who touched the ball in between."),
        chain_bars(pairs.nlargest(10, ["times", "xg"])),
        "pairs",
    )


def chain_charts():
    chains = load("player_chains", team_id=LEICESTER_ID)
    chains["chain"] = chains["chain"].map(surname_chain)
    shared = chains[chains["players_in_chain"] >= 2]
    return columns([chains_chart(shared)], [pairs_chart(shared)])


def player_charts(players, name):
    player = players[players["player_name"] == name]
    return [columns([profile_block(player)], [recoveries_chart(player)])]


def screen():
    players = leicester_players()
    names = players.drop_duplicates("player_name").sort_values("minutes", ascending=False)["player_name"]
    options = {name: name for name in names}
    return [
        title(t("Players")),
        *key_players(players),
        heading(t("Choose a player")),
        select(t("Leicester player"), options, DEFAULT_PLAYER, lambda name: player_charts(players, name)),
        heading(t("Danger added by passes and carries (xT)")),
        columns([xt_zones_chart()], [xt_players_chart(players)]),
        heading(t("Attack chains")),
        chain_charts(),
    ]
