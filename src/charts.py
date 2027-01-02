import pandas as pd
import plotly.graph_objects as go

from src.ball import add_goals
from src.config import AVERAGE, BACKGROUND, BLUE, FONT, GREEN, GRID, LEICESTER_ID, LINE, MUTED, PANEL, TEXT
from src.language import separators, t
from src.text import number, percent, rank_text, scorer, surname

AVERAGE_ID = 0
LABEL_GAP = 12
TEXT_GAP = "\u00a0"
BAR_START = 1e-6
BAR_HEADROOM = 1.25
RACE_LEGEND_HEIGHT = 68
RACE_BALL_MINUTES = 6
RACE_BALL_SHARE = 0.08
CLOSE_POINTS = (0.2, 0.11)
AXIS_NAME_GAP = 30


def base_chart(height=360, legend=True):
    figure = go.Figure()
    figure.update_layout(
        height=height,
        margin=dict(l=8, r=16, t=36 if legend else 12, b=8),
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, size=14, family=FONT),
        separators=separators(),
        showlegend=legend,
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom"),
        hoverlabel=dict(bgcolor=BACKGROUND, font=dict(color=TEXT)),
        bargap=0.35,
        barcornerradius=4,
    )
    figure.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, automargin=True)
    figure.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, automargin=True)
    return figure


def match_clock(shots):
    minutes = shots["minute"] + shots["second"] / 60
    return minutes.where(shots["period"] == 2, minutes.clip(upper=45))


def add_xg_line(figure, shots, name, color, last_minute):
    minutes = [0, *match_clock(shots), last_minute]
    values = [0, *shots["xg_so_far"], shots["xg"].sum()]
    figure.add_trace(
        go.Scatter(
            x=minutes, y=values, mode="lines", name=name, line=dict(color=color, width=2, shape="hv"),
            hovertemplate=f"{name}<br>{t('minute {minute}', minute='%{x:.0f}')}<br>xG %{{y:.2f}}<extra></extra>",
        )
    )


def add_race_goals(figure, shots, name, color, highest):
    goals = shots[shots["is_goal"]]
    minutes = match_clock(goals)
    hovers = [
        f"{t('Goal: {player}', player=scorer(player))}<br>{t('minute {minute}', minute=f'{minute:.0f}')}"
        for player, minute in zip(goals["player_name"], minutes)
    ]
    add_goals(
        figure, minutes, goals["xg_so_far"], hovers, t("{team}: goal", team=name), color,
        [RACE_BALL_MINUTES] * len(goals), [RACE_BALL_SHARE * highest] * len(goals),
    )


def xg_race(leicester_shots, rival_shots, rival_name, height=340):
    figure = base_chart(height)
    figure.update_layout(margin=dict(t=RACE_LEGEND_HEIGHT))
    last_minute = max([90, *match_clock(leicester_shots), *match_clock(rival_shots)])
    add_xg_line(figure, leicester_shots, "Leicester", BLUE, last_minute)
    add_xg_line(figure, rival_shots, rival_name, GREEN, last_minute)
    highest = max(leicester_shots["xg"].sum(), rival_shots["xg"].sum())
    add_race_goals(figure, leicester_shots, "Leicester", BLUE, highest)
    add_race_goals(figure, rival_shots, rival_name, GREEN, highest)
    figure.update_xaxes(
        title=t("minute"), tickvals=[0, 15, 30, 45, 60, 75, 90], showgrid=False, zeroline=False,
        range=[-RACE_BALL_MINUTES / 2, last_minute + RACE_BALL_MINUTES / 2],
    )
    figure.update_yaxes(title=t("total xG"), range=[-0.05 * highest, 1.08 * highest])
    return figure


def with_average_row(frame):
    average = pd.DataFrame([{"team": t("league average"), "team_id": AVERAGE_ID, "value": frame["value"].mean()}])
    return pd.concat([frame[["team", "team_id", "value"]], average]).sort_values("value")


def add_rounded_bars(figure, values, names, text, colors, hovertemplate, customdata=None, series=None):
    figure.add_trace(
        go.Bar(
            name=series, x=values, y=names, base=[BAR_START] * len(names), orientation="h", marker=dict(color=colors),
            text=[f"{TEXT_GAP}{value}" for value in text], textposition="outside", cliponaxis=False,
            customdata=customdata, hovertemplate=hovertemplate,
        )
    )
    figure.update_xaxes(visible=False, range=[0, BAR_HEADROOM * max(values)])
    figure.update_yaxes(showgrid=False, ticklabelstandoff=LABEL_GAP)


def highlight(text, team_id):
    if team_id == LEICESTER_ID:
        return f"<b>{text}</b>"
    if team_id == AVERAGE_ID:
        return f"<i>{text}</i>"
    return text


def league_bars(frame, height=600):
    ordered = with_average_row(frame)
    colors = {LEICESTER_ID: BLUE, AVERAGE_ID: AVERAGE}
    values = [percent(value) for value in ordered["value"]]
    figure = base_chart(height, legend=False)
    add_rounded_bars(
        figure, ordered["value"], ordered["team"],
        [highlight(value, team_id) for value, team_id in zip(values, ordered["team_id"])],
        [colors.get(team_id, LINE) for team_id in ordered["team_id"]],
        "%{y}: %{customdata}<extra></extra>", values,
    )
    figure.update_layout(margin=dict(l=8, r=8, t=8, b=8))
    figure.update_yaxes(
        tickvals=ordered["team"],
        ticktext=[highlight(row.team, row.team_id) for row in ordered.itertuples()],
    )
    return figure


def window_bars(rows, height=300):
    figure = base_chart(height)
    names = [
        t("<b>{seconds} seconds</b><br>ranked {rank}", seconds=row.window_seconds, rank=rank_text(row.league_rank))
        for row in rows
    ]
    leicester = [row.value for row in rows]
    average = [row.league_average for row in rows]
    for series, values, color in (("Leicester", leicester, BLUE), (t("league average"), average, AVERAGE)):
        add_rounded_bars(
            figure, values, names, [number(value) + "%" for value in values], color,
            f"{series}:%{{text}}<extra></extra>", series=series,
        )
    figure.update_layout(barmode="group", bargap=0.3, bargroupgap=0.12)
    figure.update_xaxes(range=[0, BAR_HEADROOM * max(leicester + average)])
    figure.update_yaxes(autorange="reversed")
    return figure


def add_grouped_bar(figure, categories, values, name, color, digits):
    figure.add_trace(
        go.Bar(
            x=categories, y=values, name=name, marker=dict(color=color),
            text=[number(value, digits) for value in values],
            textposition="outside", cliponaxis=False,
            hovertemplate=f"{name}: %{{text}}<extra>%{{x}}</extra>",
        )
    )


def compare_bars(categories, first, second, names, colors=(BLUE, AVERAGE), digits=(1, 1), height=340):
    figure = base_chart(height)
    add_grouped_bar(figure, categories, first, names[0], colors[0], digits[0])
    add_grouped_bar(figure, categories, second, names[1], colors[1], digits[1])
    figure.update_layout(barmode="group", bargroupgap=0.08)
    figure.update_xaxes(showgrid=False)
    figure.update_yaxes(visible=False, range=[0, 1.18 * max(max(first), max(second), 0.1)])
    return figure


def percentile_bars(measures, height=360):
    ordered = measures.iloc[::-1]
    figure = base_chart(height, legend=False)
    add_rounded_bars(
        figure, ordered["percentile"], ordered["label"],
        [number(value, 0) for value in ordered["percentile"]], BLUE,
        f"%{{y}}<br>{t('{value} per 90 minutes', value='%{customdata}')}"
        f"<br>{t('percentile {value}', value='%{text}')}<extra></extra>",
        [number(value, 2) for value in ordered["value"]],
    )
    figure.add_vline(x=50, line=dict(color=MUTED, width=1.5, dash="dash"))
    figure.add_annotation(
        x=50, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
        text=t("middle of the group"), font=dict(color=MUTED, size=12),
    )
    figure.update_layout(margin=dict(l=8, r=32, t=28, b=8))
    figure.update_xaxes(visible=True, range=[0, 108], tickvals=[0, 25, 50, 75, 100])
    return figure


def player_bars(players, height=385):
    ordered = players.iloc[::-1]
    figure = base_chart(height, legend=False)
    add_rounded_bars(
        figure, ordered["value"], ordered["player_name"], [number(value, 2) for value in ordered["value"]], BLUE,
        "%{y}: %{text}<br>%{customdata}<extra></extra>", ordered["detail"],
    )
    figure.update_layout(margin=dict(l=8, r=8, t=8, b=8))
    return figure


def label_places(xs, ys):
    width, height = CLOSE_POINTS[0] * (max(xs) - min(xs)), CLOSE_POINTS[1] * (max(ys) - min(ys))
    points = list(zip(xs, ys))
    return [
        "bottom center" if any(abs(other_x - x) < width and 0 < other_y - y < height for other_x, other_y in points)
        else "top center"
        for x, y in points
    ]


def player_tempo_hover(row):
    return "<br>".join([
        f"{row.player_name}, {t(row.position_group)}",
        t("time on the ball: {value} s", value=number(row.seconds_on_ball, 2)),
        t("kept under pressure: {value}", value=percent(row.kept_under_pressure)),
        t("receptions under pressure: {value}", value=int(row.pressed_receipts)),
    ])


def add_axis_names(figure, across, upwards):
    font = dict(color=TEXT, size=15)
    figure.add_annotation(
        text=f"<b>↑ {upwards}</b>", x=0, y=1, xref="paper", yref="paper", xanchor="left", yanchor="bottom",
        yshift=6, showarrow=False, font=font,
    )
    figure.add_annotation(
        text=f"<b>{across} →</b>", x=1, y=0, xref="paper", yref="paper", xanchor="right", yanchor="top",
        yshift=-AXIS_NAME_GAP, showarrow=False, font=font,
    )
    figure.update_layout(margin=dict(t=36, b=AXIS_NAME_GAP + 28))


def player_tempo_points(players, height=520):
    xs, ys = players["seconds_on_ball"].tolist(), players["kept_under_pressure"].tolist()
    figure = base_chart(height, legend=False)
    figure.add_trace(
        go.Scatter(
            x=xs, y=ys, mode="markers+text", text=[surname(name) for name in players["player_name"]],
            textposition=label_places(xs, ys), textfont=dict(color=TEXT, size=14), cliponaxis=False,
            marker=dict(color=BLUE, size=13, line=dict(color=PANEL, width=2)),
            customdata=[player_tempo_hover(row) for row in players.itertuples()],
            hovertemplate="%{customdata}<extra></extra>",
        )
    )
    add_axis_names(figure, t("Time on the ball (median, s)"), t("Ball kept under pressure"))
    figure.update_xaxes(range=[0, 1.15 * max(xs)], dtick=0.2, tickformat=".1f")
    figure.update_yaxes(range=[min(ys) - 5, max(ys) + 5], dtick=5, ticksuffix="%", zeroline=False)
    return figure


def season_bars(matches, height=430):
    figure = base_chart(height)
    hover = [
        f"{row.opponent} ({t(row.venue)}) {row.goals_for}:{row.goals_against}"
        f"<br>xG {number(row.xg, 2)} : {number(row.rival_xg, 2)}"
        for row in matches.itertuples()
    ]
    for column, sign, name, color in (("xg", 1, t("Leicester xG"), BLUE), ("rival_xg", -1, t("Opponent's xG"), GREEN)):
        figure.add_trace(
            go.Bar(
                x=matches["match_number"], y=sign * matches[column], name=name, marker=dict(color=color),
                text=hover, textposition="none", hovertemplate="%{text}<extra></extra>",
            )
        )
    figure.update_layout(barmode="relative")
    limit = max(matches["xg"].max(), matches["rival_xg"].max()) + 0.3
    for row in matches.itertuples():
        figure.add_annotation(
            x=row.match_number, y=-limit - 0.25, text=f"{row.goals_for}:{row.goals_against}",
            showarrow=False, font=dict(size=11, color=TEXT if row.points == 3 else MUTED), textangle=0,
        )
    ticks = [value for value in (-4, -3, -2, -1, 0, 1, 2, 3, 4, 5) if -limit <= value <= limit]
    figure.update_yaxes(range=[-limit - 0.5, limit], tickvals=ticks, ticktext=[str(abs(tick)) for tick in ticks])
    figure.update_xaxes(showgrid=False, title=t("match number"), dtick=1 if len(matches) < 20 else 2)
    return figure


def chain_bars(chains, height=360):
    ordered = chains.iloc[::-1]
    figure = base_chart(height, legend=False)
    add_rounded_bars(
        figure, ordered["times"], ordered["chain"], ordered["times"], BLUE,
        f"%{{y}}<br>{t('times: {value}', value='%{text}')}<br>{t('goals: {value}', value='%{customdata[0]:.0f}')}"
        "<br>xG: %{customdata[1]}<extra></extra>",
        ordered[["goals", "xg"]].assign(xg=[number(value, 2) for value in ordered["xg"]]),
    )
    return figure


def without_zoom(figure):
    figure.update_xaxes(fixedrange=True)
    figure.update_yaxes(fixedrange=True)
    return figure.update_layout(dragmode=False)
