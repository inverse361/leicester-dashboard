import plotly.graph_objects as go

from src.ball import add_goals
from src.config import (
    BACKGROUND,
    BLUE,
    FONT,
    LINE,
    MIN_ZONE_RECOVERIES,
    MUTED,
    ORANGE,
    PANEL,
    PITCH_LENGTH,
    PITCH_WIDTH,
    SHOT_WINDOW,
    TEXT,
    ZONE_COLUMNS,
    ZONE_ROWS,
)
from src.text import number, percent

ZONE_WIDTH = PITCH_LENGTH / ZONE_COLUMNS
ZONE_HEIGHT = PITCH_WIDTH / ZONE_ROWS
ROUTE_BALL = 3.2


def rectangle(x0, y0, x1, y1):
    return dict(type="rect", x0=x0, y0=y0, x1=x1, y1=y1, line=dict(color=LINE, width=1.5), layer="below")


def pitch_shapes():
    return [
        rectangle(0, 0, 120, 80),
        rectangle(0, 18, 18, 62),
        rectangle(102, 18, 120, 62),
        rectangle(0, 30, 6, 50),
        rectangle(114, 30, 120, 50),
        rectangle(-2, 36, 0, 44),
        rectangle(120, 36, 122, 44),
        dict(type="line", x0=60, y0=0, x1=60, y1=80, line=dict(color=LINE, width=1.5), layer="below"),
        dict(type="circle", x0=50, y0=30, x1=70, y1=50, line=dict(color=LINE, width=1.5), layer="below"),
    ]


def direction_label(text, x, anchor, color=MUTED):
    return dict(
        text=text, x=x, y=-4, xanchor=anchor, yanchor="middle", showarrow=False, font=dict(color=color, size=13)
    )


def draw_pitch(height=460, direction="Kierunek ataku Leicester →", labels=None):
    figure = go.Figure()
    figure.update_layout(
        shapes=pitch_shapes(),
        annotations=labels or [direction_label(direction, 60, "center")],
        height=height,
        margin=dict(l=4, r=4, t=4, b=4),
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,
        font=dict(color=TEXT, size=14, family=FONT),
        separators=", ",
        legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.01, yanchor="top"),
        hoverlabel=dict(bgcolor=PANEL, font=dict(color=TEXT)),
    )
    figure.update_xaxes(range=[-3, 123], visible=False, constrain="domain")
    figure.update_yaxes(range=[82, -8], visible=False, scaleanchor="x", scaleratio=1, constrain="domain")
    return figure


def flipped(frame):
    return frame.assign(x=PITCH_LENGTH - frame["x"], y=PITCH_WIDTH - frame["y"])


def shot_hover(shots):
    return [
        f"{row.player_name}, {row.minute + 1}. min<br>xG {number(row.xg, 2)}"
        + (" · gol" if row.is_goal else "")
        for row in shots.itertuples()
    ]


def add_shots(figure, shots, name, color):
    missed, goals = shots[~shots["is_goal"]], shots[shots["is_goal"]]
    figure.add_trace(
        go.Scatter(
            x=missed["x"],
            y=missed["y"],
            mode="markers",
            name=name,
            text=shot_hover(missed),
            hovertemplate="%{text}<extra></extra>",
            marker=dict(
                size=9 + 32 * missed["xg"] ** 0.5,
                color=color,
                opacity=0.45,
                line=dict(color=BACKGROUND, width=1.5),
            ),
        )
    )
    sizes = 3 + 6.5 * goals["xg"] ** 0.5
    add_goals(figure, goals["x"], goals["y"], shot_hover(goals), f"{name}: gol", color, sizes, sizes)


def shot_map(leicester_shots, rival_shots, rival_name, height=460):
    labels = [
        direction_label(f"← {rival_name}", 0, "left"),
        direction_label("Leicester →", 120, "right"),
    ]
    figure = draw_pitch(height, labels=labels)
    figure.update_layout(legend=dict(itemsizing="constant"))
    add_shots(figure, leicester_shots, "Leicester", BLUE)
    add_shots(figure, flipped(rival_shots), rival_name, ORANGE)
    return figure


def recovery_hover(recoveries):
    return [
        f"{row.player_name}<br>{row.recovery_kind}"
        + (f"<br>strzał po {number(row.seconds_to_shot)} s" if row.shot_in_window else "")
        for row in recoveries.itertuples()
    ]


def recovery_groups(recoveries):
    shot = recoveries["shot_in_window"]
    danger = recoveries["danger_in_window"] & ~shot
    return [
        ("bez zagrożenia", recoveries[~shot & ~danger], dict(color=MUTED, size=7, opacity=0.35)),
        (f"wejście w pole karne w {SHOT_WINDOW} s", recoveries[danger], dict(color=BLUE, size=9, symbol="circle-open")),
        (f"strzał w {SHOT_WINDOW} s", recoveries[shot], dict(color=BLUE, size=13, symbol="diamond")),
    ]


def recovery_map(recoveries, height=460):
    figure = draw_pitch(height)
    for name, part, marker in recovery_groups(recoveries):
        figure.add_trace(
            go.Scatter(
                x=part["x"],
                y=part["y"],
                mode="markers",
                name=f"{name} ({len(part)})",
                text=recovery_hover(part),
                hovertemplate="%{text}<extra></extra>",
                marker=dict(line=dict(color=BLUE if name.startswith("wejście") else BACKGROUND, width=1.5), **marker),
            )
        )
    return figure


def route_points(actions):
    xs, ys = [], []
    for _, route in actions.groupby(["match_id", "spell_id"], sort=False):
        for row in route.itertuples():
            xs.append(row.x)
            ys.append(row.y)
            if row.event_type in ("Pass", "Carry"):
                xs.append(row.end_x)
                ys.append(row.end_y)
        xs.append(None)
        ys.append(None)
    return xs, ys


def route_hover(route_ends):
    return [
        f"{row.player_name}<br>{row.opponent}, {row.match_date}"
        f"<br>{number(row.seconds_to_shot)} s od odbioru do strzału<br>xG {number(row.xg, 2)}"
        for row in route_ends.itertuples()
    ]


def add_route_markers(figure, ends, name, symbol, color, size):
    figure.add_trace(
        go.Scatter(
            x=ends["x"],
            y=ends["y"],
            mode="markers",
            name=name,
            text=route_hover(ends),
            hovertemplate="%{text}<extra></extra>",
            marker=dict(symbol=symbol, color=color, size=size, line=dict(color=BACKGROUND, width=1.5)),
        )
    )


def route_map(actions, height=620):
    figure = draw_pitch(height)
    count = actions.groupby(["match_id", "spell_id"]).ngroups
    xs, ys = route_points(actions)
    figure.add_trace(
        go.Scatter(
            x=xs, y=ys, mode="lines", name="droga piłki", hoverinfo="skip",
            line=dict(color=BLUE, width=2 if count <= 40 else 1.2),
            opacity=0.7 if count <= 40 else 0.3,
        )
    )
    spells = actions.groupby(["match_id", "spell_id"])
    first, last = spells.head(1), spells.tail(1)
    add_route_markers(figure, first, "odbiór", "circle", MUTED, 9)
    add_route_markers(figure, last[~last["is_goal"]], "strzał", "diamond", BLUE, 11)
    goals = last[last["is_goal"]]
    if len(goals):
        sizes = [ROUTE_BALL] * len(goals)
        add_goals(figure, goals["x"], goals["y"], route_hover(goals), "gol", BLUE, sizes, sizes)
    return figure


def zone_shape(zone, color, opacity):
    x0, y0 = zone.zone_column * ZONE_WIDTH, zone.zone_row * ZONE_HEIGHT
    return dict(
        type="rect", x0=x0 + 0.3, y0=y0 + 0.3, x1=x0 + ZONE_WIDTH - 0.3, y1=y0 + ZONE_HEIGHT - 0.3,
        fillcolor=color, opacity=opacity, line=dict(width=0), layer="below",
    )


def zone_text(headline, *details):
    return f"<b style='font-size:16px'>{headline}</b>" + "".join(f"<br>{detail}" for detail in details)


def zone_label(zone, text):
    return dict(
        x=(zone.zone_column + 0.5) * ZONE_WIDTH,
        y=(zone.zone_row + 0.5) * ZONE_HEIGHT,
        text=text, showarrow=False, font=dict(color=TEXT, size=12, family=FONT),
    )


def add_zone_hover(figure, zones, texts):
    figure.add_trace(
        go.Scatter(
            x=(zones["zone_column"] + 0.5) * ZONE_WIDTH,
            y=(zones["zone_row"] + 0.5) * ZONE_HEIGHT,
            mode="markers",
            marker=dict(size=60, opacity=0),
            text=texts,
            hovertemplate="%{text}<extra></extra>",
            showlegend=False,
        )
    )


def draw_zones(zones, labels, hovers, color, direction, height):
    figure = draw_pitch(height, direction)
    highest = zones["value"].max()
    shapes = [zone_shape(zone, color, 0.08 + 0.62 * zone.value / highest) for zone in zones.itertuples()]
    annotations = [zone_label(zone, label) for zone, label in zip(zones.itertuples(), labels)]
    figure.layout.shapes = shapes + pitch_shapes()
    figure.layout.annotations = list(figure.layout.annotations) + annotations
    add_zone_hover(figure, zones, hovers)
    return figure


def danger_zone_label(zone):
    warning = "*" if zone.recoveries < MIN_ZONE_RECOVERIES else ""
    return zone_text(
        f"{percent(zone.value, 0)}{warning}",
        f"{int(zone.dangerous)} z {int(zone.recoveries)}",
        f"liga {percent(zone.league_average, 0)}",
    )


def danger_zone_hover(zone):
    return (
        f"Leicester: {percent(zone.value)}<br>Średnia ligi: {percent(zone.league_average)}"
        f"<br>Miejsce w lidze: {int(zone.league_rank)}"
    )


def danger_zone_map(zones, color=BLUE, direction="Kierunek ataku Leicester →", height=460):
    labels = [danger_zone_label(zone) for zone in zones.itertuples()]
    hovers = [danger_zone_hover(zone) for zone in zones.itertuples()]
    return draw_zones(zones, labels, hovers, color, direction, height)


def flipped_zones(zones):
    return zones.assign(
        zone_column=ZONE_COLUMNS - 1 - zones["zone_column"],
        zone_row=ZONE_ROWS - 1 - zones["zone_row"],
    )


def entry_zone_map(zones, direction, height=460):
    labels = [zone_text(int(zone.value), f"liga {number(zone.league_average, 0)}") for zone in zones.itertuples()]
    hovers = [
        f"Wejścia rywali w pole karne: {int(zone.value)}<br>Średnia ligi: {number(zone.league_average)}"
        f"<br>Miejsce w lidze: {int(zone.league_rank)}"
        for zone in zones.itertuples()
    ]
    return draw_zones(zones, labels, hovers, ORANGE, direction, height)
