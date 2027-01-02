import plotly.graph_objects as go

from src.ball import add_goals
from src.config import (
    BACKGROUND,
    BLUE,
    FONT,
    GREEN,
    LINE,
    MIN_ZONE_RECOVERIES,
    MUTED,
    ORANGE,
    PANEL,
    PITCH_LENGTH,
    PITCH_WIDTH,
    SHOT_WINDOW,
    TEXT,
    XT_COLUMNS,
    XT_ROWS,
    ZONE_COLUMNS,
    ZONE_ROWS,
)
from src.language import separators, t
from src.text import number, percent, scorer

ZONE_WIDTH = PITCH_LENGTH / ZONE_COLUMNS
ZONE_HEIGHT = PITCH_WIDTH / ZONE_ROWS
ZONE_SIZE = (ZONE_WIDTH, ZONE_HEIGHT)
XT_ZONE_SIZE = (PITCH_LENGTH / XT_COLUMNS, PITCH_WIDTH / XT_ROWS)
ROUTE_BALL = 3.2
TWO_ROW_LEGEND = 62
SPEED_WEAKEST = 0.02
SPEED_STRONGEST = 0.5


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


def direction_label(text, x, anchor):
    return dict(
        text=text, x=x, y=-4, xanchor=anchor, yanchor="middle", showarrow=False, font=dict(color=MUTED, size=13)
    )


def draw_pitch(height=460, direction=None, labels=None):
    figure = go.Figure()
    figure.update_layout(
        shapes=pitch_shapes(),
        annotations=labels or [direction_label(direction or t("Leicester attacking direction →"), 60, "center")],
        height=height,
        margin=dict(l=4, r=4, t=4, b=4),
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, size=14, family=FONT),
        separators=separators(),
        legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.01, yanchor="top"),
        hoverlabel=dict(bgcolor=BACKGROUND, font=dict(color=TEXT)),
    )
    figure.update_xaxes(range=[-3, 123], visible=False, constrain="domain")
    figure.update_yaxes(
        range=[82, -8], visible=False, scaleanchor="x", scaleratio=1, constrain="domain", constraintoward="top"
    )
    return figure


def flipped(frame):
    return frame.assign(x=PITCH_LENGTH - frame["x"], y=PITCH_WIDTH - frame["y"])


def shot_hover(shots):
    return [
        f"{scorer(row.player_name)}, {t('minute {minute}', minute=row.minute + 1)}<br>xG {number(row.xg, 2)}"
        + (f" · {t('goal')}" if row.is_goal else "")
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
                line=dict(color=PANEL, width=1.5),
            ),
        )
    )
    sizes = 3 + 6.5 * goals["xg"] ** 0.5
    add_goals(figure, goals["x"], goals["y"], shot_hover(goals), t("{team}: goal", team=name), color, sizes, sizes)


def shot_map(leicester_shots, rival_shots, rival_name, height=430):
    labels = [
        direction_label(f"← {rival_name}", 0, "left"),
        direction_label("Leicester →", 120, "right"),
    ]
    figure = draw_pitch(height, labels=labels)
    figure.update_layout(legend=dict(itemsizing="constant"), margin=dict(b=TWO_ROW_LEGEND))
    add_shots(figure, leicester_shots, "Leicester", BLUE)
    add_shots(figure, flipped(rival_shots), rival_name, GREEN)
    return figure


def recovery_hover(recoveries):
    return [
        f"{row.player_name}<br>{t(row.recovery_kind)}"
        + (f"<br>{t('shot after {seconds} s', seconds=number(row.seconds_to_shot))}" if row.shot_in_window else "")
        for row in recoveries.itertuples()
    ]


def recovery_groups(recoveries):
    shot = recoveries["shot_in_window"]
    danger = recoveries["danger_in_window"] & ~shot
    return [
        (t("no threat"), recoveries[~shot & ~danger], PANEL, dict(color=MUTED, size=7, opacity=0.35)),
        (
            t("entry into the box within {window} s", window=SHOT_WINDOW),
            recoveries[danger], BLUE, dict(color=BLUE, size=9, symbol="circle-open"),
        ),
        (
            t("shot within {window} s", window=SHOT_WINDOW),
            recoveries[shot], PANEL, dict(color=BLUE, size=13, symbol="diamond"),
        ),
    ]


def recovery_map(recoveries, height=430):
    figure = draw_pitch(height)
    figure.update_layout(margin=dict(b=TWO_ROW_LEGEND))
    for name, part, outline, marker in recovery_groups(recoveries):
        figure.add_trace(
            go.Scatter(
                x=part["x"],
                y=part["y"],
                mode="markers",
                name=f"{name} ({len(part)})",
                text=recovery_hover(part),
                hovertemplate="%{text}<extra></extra>",
                marker=dict(line=dict(color=outline, width=1.5), **marker),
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
        f"<br>{t('{seconds} s from recovery to shot', seconds=number(row.seconds_to_shot))}<br>xG {number(row.xg, 2)}"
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
            marker=dict(symbol=symbol, color=color, size=size, line=dict(color=PANEL, width=1.5)),
        )
    )


def route_map(actions, height=620):
    figure = draw_pitch(height)
    count = actions.groupby(["match_id", "spell_id"]).ngroups
    xs, ys = route_points(actions)
    figure.add_trace(
        go.Scatter(
            x=xs, y=ys, mode="lines", name=t("ball path"), hoverinfo="skip",
            line=dict(color=BLUE, width=2 if count <= 40 else 1.2),
            opacity=0.7 if count <= 40 else 0.3,
        )
    )
    spells = actions.groupby(["match_id", "spell_id"])
    first, last = spells.head(1), spells.tail(1)
    add_route_markers(figure, first, t("recovery"), "circle", MUTED, 9)
    add_route_markers(figure, last[~last["is_goal"]], t("shot"), "diamond", BLUE, 11)
    goals = last[last["is_goal"]]
    if len(goals):
        sizes = [ROUTE_BALL] * len(goals)
        add_goals(figure, goals["x"], goals["y"], route_hover(goals), t("goal"), BLUE, sizes, sizes)
    return figure


def zone_shape(zone, color, opacity, size=ZONE_SIZE):
    width, height = size
    x0, y0 = zone.zone_column * width, zone.zone_row * height
    return dict(
        type="rect", x0=x0 + 0.3, y0=y0 + 0.3, x1=x0 + width - 0.3, y1=y0 + height - 0.3,
        fillcolor=color, opacity=opacity, line=dict(width=0), layer="below",
    )


def zone_text(headline, *details):
    return f"<b style='font-size:16px'>{headline}</b>" + "".join(f"<br>{detail}" for detail in details)


def zone_label(zone, text, size=ZONE_SIZE):
    width, height = size
    return dict(
        x=(zone.zone_column + 0.5) * width,
        y=(zone.zone_row + 0.5) * height,
        text=text, showarrow=False, font=dict(color=TEXT, size=12, family=FONT),
    )


def add_zone_hover(figure, zones, texts, size=ZONE_SIZE):
    width, height = size
    figure.add_trace(
        go.Scatter(
            x=(zones["zone_column"] + 0.5) * width,
            y=(zones["zone_row"] + 0.5) * height,
            mode="markers",
            marker=dict(size=60, opacity=0),
            text=texts,
            hovertemplate="%{text}<extra></extra>",
            showlegend=False,
        )
    )


def paint_zones(zones, labels, hovers, colors, opacities, direction, height, size=ZONE_SIZE):
    figure = draw_pitch(height, direction)
    shapes = [
        zone_shape(zone, color, opacity, size) for zone, color, opacity in zip(zones.itertuples(), colors, opacities)
    ]
    annotations = [zone_label(zone, label, size) for zone, label in zip(zones.itertuples(), labels)]
    figure.layout.shapes = shapes + pitch_shapes()
    figure.layout.annotations = list(figure.layout.annotations) + annotations
    add_zone_hover(figure, zones, hovers, size)
    return figure


def draw_zones(zones, labels, hovers, color, direction, height, size=ZONE_SIZE, contrast=1):
    strengths = (zones["value"] / zones["value"].max()) ** contrast
    return paint_zones(
        zones, labels, hovers, [color] * len(zones), 0.06 + 0.36 * strengths, direction, height, size
    )


def danger_zone_label(zone):
    warning = "*" if zone.recoveries < MIN_ZONE_RECOVERIES else ""
    return zone_text(
        f"{percent(zone.value, 0)}{warning}",
        t("{count} of {total}", count=int(zone.dangerous), total=int(zone.recoveries)),
        t("league {value}", value=percent(zone.league_average, 0)),
    )


def danger_zone_hover(zone):
    return "<br>".join([
        f"Leicester: {percent(zone.value)}",
        t("League average: {value}", value=percent(zone.league_average)),
        t("League rank: {rank}", rank=int(zone.league_rank)),
    ])


def danger_zone_map(zones, direction=None, height=385):
    labels = [danger_zone_label(zone) for zone in zones.itertuples()]
    hovers = [danger_zone_hover(zone) for zone in zones.itertuples()]
    return draw_zones(zones, labels, hovers, BLUE, direction, height)


def speed_zone_label(zone):
    return zone_text(number(zone.value, 2), t("league {value}", value=number(zone.league_average, 2)))


def speed_zone_hover(zone):
    return "<br>".join([
        f"Leicester: {number(zone.value, 2)} m/s",
        t("League average: {value}", value=f"{number(zone.league_average, 2)} m/s"),
        t("League rank: {rank}", rank=int(zone.league_rank)),
    ])


def faded(color, opacity):
    red, green, blue = bytes.fromhex(color[1:])
    return f"rgba({red},{green},{blue},{opacity:.2f})"


def speed_zone_map(zones, height=560, contrast=0.6):
    labels = [speed_zone_label(zone) for zone in zones.itertuples()]
    hovers = [speed_zone_hover(zone) for zone in zones.itertuples()]
    difference = zones["value"] - zones["league_average"]
    colors = [BLUE if value > 0 else ORANGE for value in difference]
    opacities = SPEED_WEAKEST + (SPEED_STRONGEST - SPEED_WEAKEST) * (difference.abs() / difference.abs().max()) ** contrast
    return paint_zones(zones, labels, hovers, colors, opacities, None, height)


def flipped_zones(zones):
    return zones.assign(
        zone_column=ZONE_COLUMNS - 1 - zones["zone_column"],
        zone_row=ZONE_ROWS - 1 - zones["zone_row"],
    )


def entry_zone_label(zone):
    return zone_text(int(zone.value), t("league {value}", value=number(zone.league_average, 0)))


def entry_zone_hover(zone):
    return "<br>".join([
        t("Opponent entries into the box: {value}", value=int(zone.value)),
        t("League average: {value}", value=number(zone.league_average)),
        t("League rank: {rank}", rank=int(zone.league_rank)),
    ])


def entry_zone_map(zones, direction, height=385):
    labels = [entry_zone_label(zone) for zone in zones.itertuples()]
    hovers = [entry_zone_hover(zone) for zone in zones.itertuples()]
    return draw_zones(zones, labels, hovers, GREEN, direction, height)


def xt_zone_map(zones, height=385):
    labels = [number(100 * value) for value in zones["value"]]
    hovers = [t("Chance of a goal from here: {value}", value=percent(100 * value)) for value in zones["value"]]
    return draw_zones(zones, labels, hovers, BLUE, t("Attacking direction →"), height, XT_ZONE_SIZE, contrast=0.5)
