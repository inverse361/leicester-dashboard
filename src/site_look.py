from src.config import AVERAGE, BACKGROUND, BLUE, FONT, GREEN, GRID, LINE, MUTED, PANEL, TEXT

SITE_FONT = "Archivo, sans-serif"
HOLLOW = "rgba(0,0,0,0)"

BASE = {
    AVERAGE: "#b9c6d3", MUTED: "#93a9bf", LINE: "#3b556e", GRID: "#182739", PANEL: "#05090f", BACKGROUND: "#05090f",
    BLUE: BLUE, GREEN: GREEN, TEXT: TEXT,
}
BAND = {**BASE, MUTED: "#7f97ae", PANEL: "#0b1726", GRID: "#1c2f45"}
BAND_CHARTS = {"routes", "matches", "speed_zones"}


def on_band(key):
    return key in BAND_CHARTS


def replaced(value, changes):
    if isinstance(value, dict):
        return {key: replaced(item, changes) for key, item in value.items()}
    if isinstance(value, list):
        return [replaced(item, changes) for item in value]
    return changes.get(value, value) if isinstance(value, str) else value


def hollow_context_bars(trace, line_color):
    colors = trace.get("marker", {}).get("color")
    if trace["type"] == "bar" and isinstance(colors, list):
        outlines = [line_color if color == line_color else HOLLOW for color in colors]
        fills = [HOLLOW if color == line_color else color for color in colors]
        trace["marker"] = {"color": fills, "line": {"color": outlines, "width": 1}}


def quiet_axis_titles(layout, color):
    for axis in ("xaxis", "yaxis"):
        if "title" in layout.get(axis, {}):
            layout[axis]["title"] |= {"font": {"size": 13, "color": color}, "standoff": 12}


def quiet_lines_under_zones(layout):
    shapes = layout.get("shapes", [])
    if any("fillcolor" in shape for shape in shapes):
        for shape in shapes:
            if "fillcolor" not in shape:
                shape["opacity"] = 0.75


def restyled(content, key):
    palette = BAND if on_band(key) else BASE
    content = replaced(content, {**palette, FONT: SITE_FONT})
    for trace in content["data"]:
        hollow_context_bars(trace, palette[LINE])
    quiet_axis_titles(content["layout"], palette[MUTED])
    quiet_lines_under_zones(content["layout"])
    content["layout"]["hoverlabel"] = {
        "bgcolor": TEXT, "bordercolor": TEXT, "font": {"color": BASE[PANEL], "family": SITE_FONT, "size": 14},
    }
    return content
