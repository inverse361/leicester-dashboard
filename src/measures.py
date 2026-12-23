import streamlit as st

from src.config import LEICESTER_ID, SHOT_WINDOW
from src.database import connect, run_measure


@st.cache_resource(show_spinner="Liczę miary dla całej ligi...")
def get_connection():
    return connect()


@st.cache_data(show_spinner=False)
def load(name, **parameters):
    return run_measure(get_connection(), name, parameters)


def leicester_rows(name, scope="all"):
    frame = load(name)
    return frame[(frame["team_id"] == LEICESTER_ID) & (frame["scope"] == scope)]


def leicester_row(name, scope="all"):
    return leicester_rows(name, scope).iloc[0]


def shot_row(scope="all", window=SHOT_WINDOW, definition="pełna"):
    rows = leicester_rows("shot_after_recovery", scope)
    return rows[(rows["window_seconds"] == window) & (rows["definition"] == definition)].iloc[0]
