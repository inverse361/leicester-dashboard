import streamlit as st

from src.config import BACKGROUND, BLUE, LINE, MUTED, PANEL, ROOT, TEXT
from src.text import place

CHART_CONFIG = {"displayModeBar": False}
WIDE_CHARTS = {"league": 420, "profile": 460, "conceded": 560, "matches": 900}


def phone_style():
    rules = "".join(
        f".st-key-panel_{key}{{overflow-x:auto}}.st-key-panel_{key} .stElementContainer:has(.stPlotlyChart){{min-width:{width}px}}"
        for key, width in WIDE_CHARTS.items()
    )
    return f"@media (max-width:640px){{{rules}}}"


def page_style():
    st.html(
        f"<style>[class*='st-key-panel_']{{background:{PANEL};border-color:{LINE}}}"
        ".stMainBlockContainer{padding-top:4rem}"
        ".js-plotly-plot .nsewdrag{cursor:default!important}"
        "@media (max-width:1000px){.stColumn:has([class*='st-key-panel_']){min-width:100%}}"
        f"{phone_style()}</style>"
    )


def without_zoom(figure):
    figure.update_xaxes(fixedrange=True)
    figure.update_yaxes(fixedrange=True)
    return figure.update_layout(dragmode=False)


def chart_block(title, how_to_read, figure, key):
    with st.container(border=True, key=f"panel_{key}"):
        st.markdown(f"#### {title}")
        st.caption(how_to_read)
        st.plotly_chart(without_zoom(figure), theme=None, config=CHART_CONFIG, key=key)


def table_block(title, how_to_read, frame, key):
    with st.container(border=True, key=f"panel_{key}"):
        st.markdown(f"#### {title}")
        st.caption(how_to_read)
        st.table(frame)


def card(content, accent=LINE):
    style = (
        f"background:{PANEL};border:1px solid {LINE};border-left:4px solid {accent};border-radius:8px;"
        f"padding:14px 16px;color:{TEXT};height:100%;box-sizing:border-box;margin-bottom:4px"
    )
    st.html(f"<div style='{style}'>{content}</div>")


def number_tile(label, value, detail, explanation):
    card(
        f"<div style='font-size:15px;color:{MUTED}'>{label}</div>"
        f"<div style='font-size:42px;font-weight:700;line-height:1.2'>{value}</div>"
        f"<div style='font-size:15px'>{detail}</div>"
        f"<div style='font-size:13px;color:{MUTED};margin-top:6px'>{explanation}</div>",
        BLUE,
    )


def league_detail(average_text, rank):
    return f"średnia ligi {average_text} · {place(rank)}"


def fact_card(headline, evidence, accent):
    card(
        f"<div style='font-size:17px;font-weight:600;line-height:1.35'>{headline}</div>"
        f"<div style='font-size:14px;color:{MUTED};margin-top:8px;line-height:1.45'>{evidence}</div>",
        accent,
    )


def pill(text, strong):
    color, ink = (BLUE, BACKGROUND) if strong else (LINE, TEXT)
    return (
        f"<span style='background:{color};color:{ink};border-radius:12px;padding:2px 10px;font-weight:700'>{text}</span>"
    )


def player_card(name, role, sentence, measures):
    rows = "".join(
        "<div style='display:flex;justify-content:space-between;align-items:center;margin-top:10px;font-size:14px'>"
        f"<span>{label}</span>{pill(text, strong)}</div>"
        for label, text, strong in measures
    )
    return (
        f"<div style='font-size:19px;font-weight:700;line-height:1.25'>{name}</div>"
        f"<div style='font-size:13px;color:{MUTED};margin-top:2px'>{role}</div>"
        f"<div style='font-size:15px;line-height:1.4;margin:12px 0 14px;min-height:63px'>{sentence}</div>{rows}"
    )


def card_grid(cards):
    box = f"background:{PANEL};border:1px solid {LINE};border-radius:8px;padding:16px;color:{TEXT}"
    boxes = "".join(f"<div style='{box}'>{content}</div>" for content in cards)
    st.html(f"<div style='display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))'>{boxes}</div>")


def conclusions(items, note):
    st.markdown("#### Trzy wnioski")
    for column, (headline, evidence) in zip(st.columns(len(items)), items):
        with column:
            fact_card(headline, evidence, BLUE)
    st.caption(note)


def footer():
    st.divider()
    logo, text = st.columns([1, 5], vertical_alignment="center")
    logo.image(str(ROOT / "assets" / "statsbomb_logo.png"), width=170)
    text.caption(
        "Źródło danych: StatsBomb Open Data, Premier League 2015/16. "
        "Analiza i wnioski są własne i nie są stanowiskiem StatsBomb. Projekt niekomercyjny."
    )
