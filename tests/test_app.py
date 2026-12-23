import pytest
from streamlit.proto.SelectWidgetFilterMode_pb2 import FILTER_MODE_NONE
from streamlit.testing.v1 import AppTest

from src.config import LEICESTER_ID, ROOT
from src.screens import SCREENS


def open_page(name):
    return AppTest.from_file(str(ROOT / "pages" / f"{name}.py"), default_timeout=60).run()


@pytest.mark.parametrize("name", SCREENS)
def test_page_opens_without_errors(name):
    assert not open_page(name).exception


def test_route_title_shows_share_of_all_goals():
    page = open_page("style")
    expected = {
        "goals": "30 of 68 goals",
        "best": "30 attacks, including 13 of 68 goals",
        "all": "256 attacks, including 30 of 68 goals",
    }
    for choice, text in expected.items():
        page.segmented_control[0].set_value(choice).run()
        assert f"#### From recovery to shot in 15 seconds: {text}" in [item.value for item in page.markdown]


def test_every_match_opens(connection):
    query = f"SELECT match_id FROM team_matches WHERE team_id = {LEICESTER_ID}"
    match_ids = [row[0] for row in connection.execute(query).fetchall()]
    page = open_page("match")
    for match_id in match_ids:
        page.selectbox[0].set_value(match_id).run()
        assert not page.exception
    assert len(match_ids) == 38


def test_every_player_opens():
    page = open_page("players")
    for player in page.selectbox[0].options:
        page.selectbox[0].select(player).run()
        assert not page.exception


def test_match_comparison_shows_both_scores():
    page = open_page("match")
    page.selectbox[1].set_value(3754237).run()
    assert not page.exception
    scores = [item.value for item in page.markdown if item.value.startswith("## ")]
    assert scores == ["## Manchester City 1:3 Leicester City", "## Leicester City 4:2 Sunderland"]


def chart_ids(page):
    return {chart.proto.id for chart in page.get("plotly_chart")}


def test_comparison_uses_separate_charts():
    page = open_page("match")
    single = chart_ids(page)
    page.selectbox[1].set_value(3754237).run()
    assert single and not single & chart_ids(page)


def test_season_filter_changes_points():
    page = open_page("season")
    whole_season = page.get("html")[0].proto.body
    page.segmented_control[0].set_value("away").run()
    assert not page.exception
    assert page.get("html")[0].proto.body != whole_season


def test_lists_do_not_accept_typing():
    for name in ("match", "players"):
        lists = open_page(name).selectbox
        assert len(lists) > 0
        assert all(box.proto.filter_mode == FILTER_MODE_NONE for box in lists)


@pytest.mark.parametrize(
    ("code", "title"),
    [("en", "What set Leicester apart in 2015/16?"), ("pl", "Co wyróżniało Leicester w sezonie 2015/16?")],
)
def test_app_opens_in_chosen_language(code, title):
    page = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    page.session_state["language"] = code
    page.run()
    assert not page.exception
    assert page.title[0].value == title
