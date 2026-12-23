import streamlit as st

from src.config import PARQUET_DIR, SITE_TITLE
from src.measures import get_connection
from src.screens import SCREENS
from src.ui import page_style

st.set_page_config(page_title=SITE_TITLE, layout="wide")
page_style()

if not (PARQUET_DIR / "events.parquet").exists():
    st.error("Brak danych. Uruchom najpierw: python download_data.py, a potem python prepare_data.py")
    st.stop()

with st.spinner("Liczę miary dla całej ligi..."):
    get_connection()

pages = [st.Page(f"pages/{name}.py", title=title, default=name == "styl_gry") for name, (title, _) in SCREENS.items()]
st.navigation(pages, position="top").run()
