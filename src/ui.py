import json

import streamlit as st

from src.ball import legend_ball_style, legend_balls
from src.config import NO_COMPARISON, ROOT, SOURCE_NOTE, WIDE_CHARTS
from src.language import language, t
from src.style import style_sheet

CHART_CONFIG = {"displayModeBar": False}


def phone_style():
    rules = "".join(
        f".st-key-panel_{key}{{overflow-x:auto}}.st-key-panel_{key} .stElementContainer:has(.stPlotlyChart){{min-width:{width}px}}"
        for key, width in WIDE_CHARTS.items()
    )
    return f"@media (max-width:640px){{{rules}}}"


def page_style():
    st.html(f"<style>{style_sheet('common.css', 'streamlit.css')}{legend_ball_style()}{phone_style()}</style>")
    balls = json.dumps(legend_balls()).replace("<", "\\u003c")
    st.container(key="hidden").html(
        f"<script>document.getElementById('legend-balls') || "
        f"document.body.insertAdjacentHTML('beforeend', {balls})</script>",
        unsafe_allow_javascript=True,
    )


def show_panel(block, draw):
    with st.container(border=True, key=f"panel_{block['key']}"):
        st.markdown(f"#### {block['title']}")
        draw()
        if "guide" in block:
            st.html(block["guide"])
        else:
            st.caption(block["note"])


def show_chart(block):
    show_panel(
        block, lambda: st.plotly_chart(block["figure"], theme=None, config=CHART_CONFIG, key=block["key"])
    )


def show_table(block):
    show_panel(block, lambda: st.table(block["frame"]))


def show_columns(block):
    for column, blocks in zip(st.columns(len(block["parts"]), gap=block["gap"]), block["parts"]):
        with column:
            show(blocks)


def show_buttons(block):
    options = block["options"]
    chosen = st.segmented_control(
        block["label"], list(options), default=block["default"], required=True, format_func=options.get
    )
    show(block["make"](chosen))


def show_select(block):
    options = block["options"]
    keys = list(options)
    chosen = st.selectbox(
        block["label"], keys, index=keys.index(block["default"]), format_func=options.get, filter_mode=None
    )
    show(block["make"](chosen))


def show_compare(block):
    options = block["options"]
    keys = list(options)
    first, second = st.columns(2)
    chosen = first.selectbox(
        block["labels"][0], keys, index=keys.index(block["default"]), format_func=options.get, filter_mode=None
    )
    other = second.selectbox(
        block["labels"][1], [None] + keys, format_func=lambda key: options.get(key, t(NO_COMPARISON)), filter_mode=None
    )
    if other in (None, chosen):
        show(block["make"](chosen, "single"))
        return
    with st.container(key="pair"):
        for column, key in zip(st.columns(2, gap="medium"), (chosen, other)):
            with column:
                show(block["make"](key, "pair"))


SHOW = {
    "title": lambda block: st.title(block["text"]),
    "heading": lambda block: st.markdown(f"{'#' * block['level']} {block['text']}"),
    "note": lambda block: st.caption(block["text"]),
    "html": lambda block: st.html(block["text"]),
    "chart": show_chart,
    "table": show_table,
    "columns": show_columns,
    "buttons": show_buttons,
    "select": show_select,
    "compare": show_compare,
}


def show(blocks):
    for block in blocks:
        SHOW[block["kind"]](block)


def footer():
    st.divider()
    logo, text = st.columns([1, 5], vertical_alignment="center")
    logo.image(str(ROOT / "assets" / "statsbomb_logo.png"), width=170)
    text.caption(t(SOURCE_NOTE))


def choose_language():
    chosen = st.segmented_control(
        "Language", ["pl", "en"], default="en", required=True, format_func=str.upper,
        key="language", label_visibility="collapsed",
    )
    language.set(chosen)


def show_screen(make):
    show(make())
    footer()
