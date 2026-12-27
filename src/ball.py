from base64 import b64encode

import plotly.graph_objects as go

from src.config import BLUE, GREEN, PANEL, ROOT, TEXT

BALL_SVG = (ROOT / "assets" / "ball.svg").read_text(encoding="utf-8")
LEGEND_BALLS = {"ball-blue": BLUE, "ball-green": GREEN}
LEGEND_CIRCLE = "M7.3,0A7.3,7.3 0 1,1 0,-7.3A7.3,7.3 0 0,1 7.3,0Z"
LEGEND_BALL_BOX = "4.5 4.5 91 91"


def ball_svg(ring):
    return BALL_SVG.replace(BLUE, ring)


def sized_ball(ring):
    return ball_svg(ring).replace("<svg ", '<svg width="100" height="100" ', 1)


def legend_balls():
    patterns = "".join(
        f'<pattern id="{name}" width="1" height="1" viewBox="{LEGEND_BALL_BOX}">{sized_ball(ring)}</pattern>'
        for name, ring in LEGEND_BALLS.items()
    )
    return f'<svg id="legend-balls" width="0" height="0" style="position:absolute" aria-hidden="true">{patterns}</svg>'


def rgb(color):
    red, green, blue = bytes.fromhex(color[1:])
    return f"rgb({red}, {green}, {blue})"


def legend_ball_style():
    return "".join(
        f'.legendpoints path[style*="fill: {rgb(TEXT)}"][style*="stroke: {rgb(ring)}"]'
        f'{{d:path("{LEGEND_CIRCLE}");fill:url(#{name})!important;stroke-width:1.4px!important}}'
        for name, ring in LEGEND_BALLS.items()
    )


def ball_source(ring):
    encoded = b64encode(ball_svg(ring).encode()).decode()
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
            marker=dict(symbol="circle", size=13, color=TEXT, line=dict(color=ring, width=2.5)),
        )
    )
    figure.update_layout(legend=dict(itemclick=False, itemdoubleclick=False))
    add_balls(figure, xs, ys, widths, heights, ring)
