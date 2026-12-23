import streamlit as st

from src.config import BLUE, HEADING_FONT, LINE, MUTED, ROOT, TEXT
from src.text import place

CHART_CONFIG = {"displayModeBar": False}
STRIP_DOT = "#5b6b8c"
WIDE_CHARTS = {"league": 420, "profile": 460, "conceded": 560, "matches": 900}


def phone_style():
    rules = "".join(
        f".st-key-panel_{key}{{overflow-x:auto}}.st-key-panel_{key} .stElementContainer:has(.stPlotlyChart){{min-width:{width}px}}"
        for key, width in WIDE_CHARTS.items()
    )
    return f"@media (max-width:640px){{{rules}}}"


def page_style():
    st.html(
        "<style>.stMainBlockContainer{padding-top:4.5rem;max-width:1340px}"
        f"[class*='st-key-panel_']{{border:0;border-top:1px solid {LINE};border-radius:0;padding:1.1rem 0 1.5rem}}"
        f"[data-testid='stCaptionContainer']{{opacity:1}}[data-testid='stCaptionContainer'] p{{color:{MUTED}}}"
        "[data-testid='stTopNavLink']{background:none!important;border-radius:0}"
        f"[data-testid='stTopNavLink'][aria-current='page']{{box-shadow:inset 0 -2px 0 {BLUE}}}"
        "[data-testid='stSelectbox'] [role='group'] *{cursor:pointer!important}"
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


def big_number(value, size):
    return f"<div style='font-family:{HEADING_FONT};font-size:{size}px;font-weight:600;line-height:1.05'>{value}</div>"


def number_tile(label, value, detail, explanation, size=42):
    st.html(
        f"<div style='font-size:15px;color:{MUTED};margin-bottom:4px'>{label}</div>"
        f"<div style='height:76px;display:flex;align-items:flex-end'>{big_number(value, size)}</div>"
        f"<div style='font-size:15px;margin-top:6px'>{detail}</div>"
        f"<div style='font-size:14px;color:{MUTED};margin-top:2px'>{explanation}</div>"
    )


def number_row(tiles):
    widths = [1.4] + [1] * (len(tiles) - 1)
    for position, (column, tile) in enumerate(zip(st.columns(widths), tiles)):
        with column:
            number_tile(*tile, size=42 if position else 76)


def strip_position(value, values, lower_is_better):
    share = 100 * (value - min(values)) / (max(values) - min(values))
    return 100 - share if lower_is_better else share


def strip_mark(position, width, height, color, title="", radius="0"):
    return (
        f"<span title='{title}' style='position:absolute;left:{position:.1f}%;top:50%;width:{width}px;height:{height}px;"
        f"background:{color};border-radius:{radius};transform:translate(-50%,-50%)'></span>"
    )


def league_strip(teams, lower_is_better):
    values = [value for _, value, _ in teams]
    spots = [strip_position(value, values, lower_is_better) for value in values]
    others = [strip_mark(spot, 9, 9, STRIP_DOT, team[0], "50%") for spot, team in zip(spots, teams) if not team[2]]
    own = [strip_mark(spot, 17, 17, BLUE, team[0], "50%") for spot, team in zip(spots, teams) if team[2]]
    average = strip_mark(sum(spots) / len(spots), 2, 24, TEXT, "średnia ligi")
    return (
        f"<div style='position:relative;height:28px;margin:0 9px;background:linear-gradient({LINE},{LINE}) center/100% 1px no-repeat'>"
        f"{''.join(others)}{average}{''.join(own)}</div>"
    )


def measure_table(measures):
    rows = "".join(
        f"<div class='measure'><div><div style='font-size:17px;font-weight:600'>{label}</div>"
        f"<div style='font-size:14px;color:{MUTED};line-height:1.4'>{explanation}</div></div>"
        f"{big_number(value, 42 if position else 68)}"
        f"<div>{league_strip(teams, lower_is_better)}<div style='font-size:14px;margin-top:4px'>{detail}</div></div></div>"
        for position, (label, value, detail, explanation, teams, lower_is_better) in enumerate(measures)
    )
    st.html(
        "<style>.measure{display:grid;grid-template-columns:minmax(0,1.1fr) 150px minmax(0,1.5fr);gap:8px 32px;"
        f"align-items:center;padding:14px 0;border-top:1px solid {LINE}}}"
        "@media (max-width:760px){.measure{grid-template-columns:minmax(0,1fr)}}</style>" + rows
    )


def league_detail(average_text, rank):
    return f"średnia ligi {average_text} · {place(rank)}"


def fact(headline, evidence, size=17):
    st.html(
        f"<div style='border-top:1px solid {LINE};padding-top:10px'>"
        f"<div style='font-size:{size}px;font-weight:600;line-height:1.3'>{headline}</div>"
        f"<div style='font-size:15px;color:{MUTED};margin-top:4px;line-height:1.45'>{evidence}</div></div>"
    )


def player_card(name, role, sentence, measures):
    rows = "".join(
        f"<div style='display:flex;justify-content:space-between;align-items:baseline;margin-top:6px;font-size:15px'>"
        f"<span>{label}</span><span style='font-family:{HEADING_FONT};font-size:24px;font-weight:600;"
        f"color:{BLUE if strong else MUTED}'>{text}</span></div>"
        for label, text, strong in measures
    )
    return (
        f"<div style='font-family:{HEADING_FONT};font-size:26px;font-weight:600;line-height:1.1'>{name}</div>"
        f"<div style='font-size:14px;color:{MUTED};margin-top:2px'>{role}</div>"
        f"<div style='font-size:15px;line-height:1.4;margin:10px 0 12px;min-height:63px'>{sentence}</div>{rows}"
    )


def card_grid(cards):
    boxes = "".join(f"<div style='border-top:1px solid {LINE};padding-top:12px'>{content}</div>" for content in cards)
    st.html(f"<div style='display:grid;gap:28px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))'>{boxes}</div>")


def conclusions(items, note):
    st.markdown("### Trzy wnioski")
    st.html(
        "".join(
            f"<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:4px 32px;"
            f"padding:12px 0;border-top:1px solid {LINE}'>"
            f"<div style='font-size:18px;font-weight:600;line-height:1.3'>{headline}</div>"
            f"<div style='font-size:15px;color:{MUTED};line-height:1.5'>{evidence}</div></div>"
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
