import streamlit as st

from src.config import PARQUET_DIR
from src.ui import page_style

st.set_page_config(page_title="Leicester 2015/16 · Hub drużyny", layout="wide")
page_style()

if not (PARQUET_DIR / "events.parquet").exists():
    st.error("Brak danych. Uruchom najpierw: python download_data.py, a potem python prepare_data.py")
    st.stop()

pages = [
    st.Page("pages/styl_gry.py", title="Styl gry", default=True),
    st.Page("pages/jak_grac_przeciwko.py", title="Jak grać przeciwko"),
    st.Page("pages/zawodnicy.py", title="Zawodnicy"),
    st.Page("pages/sezon.py", title="Sezon"),
    st.Page("pages/mecz.py", title="Mecz"),
]

st.navigation(pages, position="top").run()
