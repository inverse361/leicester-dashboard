from base64 import b64encode

import plotly.graph_objects as go

from src.config import BLUE, PANEL, ROOT, TEXT

BALL_SVG = (ROOT / "assets" / "ball.svg").read_text(encoding="utf-8")


def ball_source(ring):
    encoded = b64encode(BALL_SVG.replace(BLUE, ring).encode()).decode()
    return f"data:image/svg+xml;base64,{encoded}"


def add_balls(figure, xs, ys, widths, heights, ring):
    source = ball_source(ring)
    for x, y, width, height in zip(xs, ys, widths, heights):
        figure.add_layout_image(
            source=source, x=x, y=y, sizex=width, sizey=height, xref="x", yref="y",
            xanchor="center", yanchor="middle", sizing="contain", layer="above",
        )


def add_goals(figure, xs, ys, hovers, name, ring, widths, heights):
    figure.add_trace(
        go.Scatter(
            x=xs, y=ys, mode="markers", text=hovers, hovertemplate="%{text}<extra></extra>",
            marker=dict(size=20, color=PANEL, opacity=0), showlegend=False,
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[None], y=[None], mode="markers", name=name,
            marker=dict(symbol="circle-dot", size=13, color=TEXT, line=dict(color=ring, width=2.5)),
        )
    )
    figure.update_layout(legend=dict(itemclick=False, itemdoubleclick=False))
    add_balls(figure, xs, ys, widths, heights, ring)
