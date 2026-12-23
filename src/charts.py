import plotly.graph_objects as go

from src.config import BACKGROUND, BLUE, LEICESTER_ID, LINE, MUTED, ORANGE, PANEL, TEXT
from src.text import number


def base_chart(height=360, legend=True):
    figure = go.Figure()
    figure.update_layout(
        height=height,
        margin=dict(l=8, r=16, t=36 if legend else 12, b=8),
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, size=13),
        separators=", ",
        showlegend=legend,
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom"),
        hoverlabel=dict(bgcolor=BACKGROUND, font=dict(color=TEXT)),
        bargap=0.35,
        barcornerradius=4,
    )
    figure.update_xaxes(gridcolor=LINE, zerolinecolor=LINE, automargin=True)
    figure.update_yaxes(gridcolor=LINE, zerolinecolor=LINE, automargin=True)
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
            hovertemplate=f"{name}<br>%{{x:.0f}}. min<br>xG %{{y:.2f}}<extra></extra>",
        )
    )
    goals = shots[shots["is_goal"]]
    figure.add_trace(
        go.Scatter(
            x=match_clock(goals), y=goals["xg_so_far"], mode="markers", name=f"{name}: gol",
            text=goals["player_name"], hovertemplate="Gol: %{text}<br>%{x:.0f}. min<extra></extra>",
            marker=dict(symbol="star", size=15, color=color, line=dict(color=TEXT, width=1.5)),
        )
    )


def xg_race(leicester_shots, rival_shots, rival_name, height=340):
    figure = base_chart(height)
    last_minute = max([90, *match_clock(leicester_shots), *match_clock(rival_shots)])
    add_xg_line(figure, leicester_shots, "Leicester", BLUE, last_minute)
    add_xg_line(figure, rival_shots, rival_name, ORANGE, last_minute)
    figure.update_xaxes(title="minuta", tickvals=[0, 15, 30, 45, 60, 75, 90], showgrid=False)
    figure.update_yaxes(title="suma xG", rangemode="tozero")
    return figure


def league_bars(frame, suffix="%", height=520):
    ordered = frame.sort_values("value", ascending=True)
    is_leicester = ordered["team_id"] == LEICESTER_ID
    figure = base_chart(height, legend=False)
    figure.add_trace(
        go.Bar(
            x=ordered["value"], y=ordered["team"], orientation="h",
            marker=dict(color=[BLUE if flag else LINE for flag in is_leicester]),
            text=[number(value) + suffix for value in ordered["value"]],
            textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{text}<extra></extra>",
        )
    )
    average = ordered["value"].mean()
    figure.add_vline(x=average, line=dict(color=MUTED, width=1.5, dash="dash"))
    figure.add_annotation(
        x=average, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
        text=f"średnia ligi {number(average)}{suffix}", font=dict(color=MUTED, size=12),
    )
    figure.update_layout(margin=dict(l=8, r=40, t=28, b=8))
    figure.update_xaxes(visible=False)
    figure.update_yaxes(showgrid=False)
    return figure


def add_grouped_bar(figure, categories, values, name, color, digits, suffix):
    figure.add_trace(
        go.Bar(
            x=categories, y=values, name=name, marker=dict(color=color),
            text=[number(value, digits) + suffix for value in values],
            textposition="outside", cliponaxis=False,
            hovertemplate=f"{name}: %{{text}}<extra>%{{x}}</extra>",
        )
    )


def compare_bars(categories, first, second, names, colors=(BLUE, MUTED), digits=1, suffix="", height=340):
    figure = base_chart(height)
    add_grouped_bar(figure, categories, first, names[0], colors[0], digits, suffix)
    add_grouped_bar(figure, categories, second, names[1], colors[1], digits, suffix)
    figure.update_layout(barmode="group", bargroupgap=0.08)
    figure.update_xaxes(showgrid=False)
    figure.update_yaxes(visible=False, range=[0, 1.18 * max(max(first), max(second), 0.1)])
    return figure


def percentile_bars(measures, height=360):
    ordered = measures.iloc[::-1]
    figure = base_chart(height, legend=False)
    figure.add_trace(
        go.Bar(
            x=ordered["percentile"], y=ordered["label"], orientation="h", marker=dict(color=BLUE),
            text=[number(value, 0) for value in ordered["percentile"]],
            textposition="outside", cliponaxis=False,
            customdata=[number(value, 2) for value in ordered["value"]],
            hovertemplate="%{y}<br>%{customdata} na 90 minut<br>percentyl %{text}<extra></extra>",
        )
    )
    figure.add_vline(x=50, line=dict(color=MUTED, width=1.5, dash="dash"))
    figure.add_annotation(
        x=50, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
        text="środek stawki", font=dict(color=MUTED, size=12),
    )
    figure.update_layout(margin=dict(l=8, r=32, t=28, b=8))
    figure.update_xaxes(range=[0, 108], tickvals=[0, 25, 50, 75, 100])
    figure.update_yaxes(showgrid=False)
    return figure


def season_bars(matches, height=430):
    figure = base_chart(height)
    hover = [
        f"{row.opponent} ({'dom' if row.venue == 'home' else 'wyjazd'}) {row.goals_for}:{row.goals_against}"
        f"<br>xG {number(row.xg, 2)} : {number(row.rival_xg, 2)}"
        for row in matches.itertuples()
    ]
    for column, sign, name, color in (("xg", 1, "xG Leicester", BLUE), ("rival_xg", -1, "xG rywala", ORANGE)):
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
    figure.update_xaxes(showgrid=False, title="kolejny mecz Leicester", dtick=1 if len(matches) < 20 else 2)
    return figure


def chain_bars(chains, height=360):
    ordered = chains.iloc[::-1]
    figure = base_chart(height, legend=False)
    figure.add_trace(
        go.Bar(
            x=ordered["times"], y=ordered["chain"], orientation="h", marker=dict(color=BLUE),
            text=ordered["times"], textposition="outside", cliponaxis=False,
            customdata=ordered[["goals", "xg"]].assign(xg=[number(value, 2) for value in ordered["xg"]]),
            hovertemplate="%{y}<br>razy: %{x}<br>gole: %{customdata[0]:.0f}<br>xG: %{customdata[1]}<extra></extra>",
        )
    )
    figure.update_xaxes(visible=False)
    figure.update_yaxes(showgrid=False)
    return figure
