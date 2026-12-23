import streamlit as st

from src.config import BLUE, DOT, GREEN, LINE, MUTED, NAV, NAV_LINE, PANEL, ROOT, TEXT
from src.text import place

CHART_CONFIG = {"displayModeBar": False}
STYLE = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
WIDE_CHARTS = {"league": 420, "profile": 460, "conceded": 560, "matches": 900}


def phone_style():
    rules = "".join(
        f".st-key-panel_{key}{{overflow-x:auto}}.st-key-panel_{key} .stElementContainer:has(.stPlotlyChart){{min-width:{width}px}}"
        for key, width in WIDE_CHARTS.items()
    )
    return f"@media (max-width:640px){{{rules}}}"


def page_style():
    colors = dict(
        panel=PANEL, nav=NAV, line=LINE, text=TEXT, muted=MUTED, dot=DOT, blue=BLUE, green=GREEN, **{"nav-line": NAV_LINE}
    )
    variables = "".join(f"--{name}:{color};" for name, color in colors.items())
    st.html(f"<style>:root{{{variables}}}{STYLE}{phone_style()}</style>")


def without_zoom(figure):
    figure.update_xaxes(fixedrange=True)
    figure.update_yaxes(fixedrange=True)
    return figure.update_layout(dragmode=False)


def chart_block(title, how_to_read, figure, key):
    with st.container(border=True, key=f"panel_{key}"):
        st.markdown(f"#### {title}")
        st.plotly_chart(without_zoom(figure), theme=None, config=CHART_CONFIG, key=key)
        st.caption(how_to_read)


def table_block(title, how_to_read, frame, key):
    with st.container(border=True, key=f"panel_{key}"):
        st.markdown(f"#### {title}")
        st.table(frame)
        st.caption(how_to_read)


def number_tile(label, value, detail, explanation, strip=""):
    return (
        f"<div><div class='quiet'>{label}</div><strong>{value}</strong>{strip}"
        f"<div>{detail}</div><div class='quiet note'>{explanation}</div></div>"
    )


def number_row(tiles):
    st.html(f"<div class='numbers'>{''.join(number_tile(*tile) for tile in tiles)}</div>")


def strip_position(value, values, lower_is_better):
    share = 100 * (value - min(values)) / (max(values) - min(values))
    return 100 - share if lower_is_better else share


def strip_mark(position, title, kind=""):
    return f"<span class='{kind}' title='{title}' style='left:{position:.1f}%'></span>"


def league_strip(teams, lower_is_better):
    values = [value for _, value, _ in teams]
    spots = [strip_position(value, values, lower_is_better) for value in values]
    others = [strip_mark(spot, title) for spot, (title, _, ours) in zip(spots, teams) if not ours]
    own = [strip_mark(spot, title, "own") for spot, (title, _, ours) in zip(spots, teams) if ours]
    average = strip_mark(sum(spots) / len(spots), "średnia ligi", "average")
    return f"<div class='strip'>{''.join(others)}{average}{''.join(own)}</div>"


def league_detail(average_text, rank):
    return f"średnia ligi {average_text} · {place(rank)}"


def fact(headline, evidence):
    st.html(f"<div class='fact'><b>{headline}</b><p class='quiet'>{evidence}</p></div>")


def player_card(name, role, sentence, measures):
    rows = "".join(
        f"<div class='score'><span>{label}</span><b class='{'high' if strong else ''}'>{text}</b></div>"
        for label, text, strong in measures
    )
    return f"<div><h5>{name}</h5><div class='quiet'>{role}</div><p>{sentence}</p>{rows}</div>"


def card_grid(cards):
    st.html(f"<div class='players'>{''.join(cards)}</div>")


def conclusions(items, note, heading="##"):
    st.markdown(f"{heading} Trzy wnioski")
    st.html(
        "".join(
            f"<div class='row'><b>{headline}</b><div class='quiet'>{evidence}</div></div>"
            for headline, evidence in items
        )
    )
    st.caption(note)


def footer():
    st.divider()
    logo, text = st.columns([1, 5], vertical_alignment="center")
    logo.image(str(ROOT / "assets" / "statsbomb_logo.png"), width=170)
    text.caption(
        "Źródło danych: StatsBomb Open Data, Premier League 2015/16. "
        "Analiza i wnioski są własne i nie są stanowiskiem StatsBomb. Projekt niekomercyjny."
    )
