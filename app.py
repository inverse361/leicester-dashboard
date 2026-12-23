import streamlit as st

from src.config import PARQUET_DIR, SITE_TITLE
from src.language import t
from src.measures import get_connection
from src.screens import SCREENS
from src.ui import choose_language, page_style

st.set_page_config(page_title=SITE_TITLE, layout="wide")
page_style()
choose_language()

if not (PARQUET_DIR / "events.parquet").exists():
    st.error("No data. First run: python download_data.py, then python prepare_data.py")
    st.stop()

with st.spinner("Calculating measures for the whole league..."):
    get_connection()

pages = [st.Page(f"pages/{name}.py", title=t(title), default=name == "style") for name, (title, _) in SCREENS.items()]
st.navigation(pages, position="top").run()
