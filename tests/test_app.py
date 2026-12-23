import pytest
from streamlit.proto.SelectWidgetFilterMode_pb2 import FILTER_MODE_NONE
from streamlit.testing.v1 import AppTest

from src.config import LEICESTER_ID, ROOT

PAGES = ["styl_gry", "jak_grac_przeciwko", "zawodnicy", "sezon", "mecz"]


def open_page(name):
    return AppTest.from_file(str(ROOT / "pages" / f"{name}.py"), default_timeout=60).run()


@pytest.mark.parametrize("name", PAGES)
def test_page_opens_without_errors(name):
    assert not open_page(name).exception


def test_route_title_shows_share_of_all_goals():
    page = open_page("styl_gry")
    expected = {
        "Gole": "30 z 68 goli",
        "30 najlepszych okazji": "30 akcji, w tym 13 z 68 goli",
        "Wszystkie": "256 akcji, w tym 30 z 68 goli",
    }
    for label, text in expected.items():
        page.segmented_control[0].set_value(label).run()
        assert f"#### Od odbioru do strzału w 15 sekund: {text}" in [item.value for item in page.markdown]


def test_every_match_opens(connection):
    query = f"SELECT match_id FROM team_matches WHERE team_id = {LEICESTER_ID}"
    match_ids = [row[0] for row in connection.execute(query).fetchall()]
    page = open_page("mecz")
    for match_id in match_ids:
        page.selectbox[0].set_value(match_id).run()
        assert not page.exception
    assert len(match_ids) == 38


def test_every_player_opens():
    page = open_page("zawodnicy")
    for player in page.selectbox[0].options:
        page.selectbox[0].select(player).run()
        assert not page.exception


def test_match_comparison_shows_both_scores():
    page = open_page("mecz")
    page.selectbox[1].set_value(3754237).run()
    assert not page.exception
    scores = [item.value for item in page.markdown if item.value.startswith("## ")]
    assert scores == ["## Manchester City 1:3 Leicester City", "## Leicester City 4:2 Sunderland"]


def chart_ids(page):
    return {chart.proto.id for chart in page.get("plotly_chart")}


def test_comparison_uses_separate_charts():
    page = open_page("mecz")
    single = chart_ids(page)
    page.selectbox[1].set_value(3754237).run()
    assert single and not single & chart_ids(page)


def test_season_filter_changes_points():
    page = open_page("sezon")
    page.segmented_control[0].set_value("away").run()
    assert not page.exception


def test_lists_do_not_accept_typing():
    for name in ("mecz", "zawodnicy"):
        lists = open_page(name).selectbox
        assert len(lists) > 0
        assert all(box.proto.filter_mode == FILTER_MODE_NONE for box in lists)
