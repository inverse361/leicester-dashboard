import json
import re

import pytest

from build import OUTPUT, build_page
from src.config import LEICESTER_ID


@pytest.fixture(scope="module")
def page():
    return build_page()


@pytest.fixture(scope="module")
def charts(page):
    text = re.search(r'<script id="charts" type="application/json">(.*?)</script>', page, re.S).group(1)
    return json.loads(text)


def variants(page, screen):
    section = page.split(f"<section data-screen='{screen}'>")[1].split("</section>")[0]
    return section.split("<div class='variant' data-key='")[1:]


def test_saved_page_is_up_to_date(page):
    assert OUTPUT.read_text(encoding="utf-8") == page


def test_template_has_no_empty_places(page):
    assert not re.findall(r"{{\w+}}", page)


def test_every_chart_on_the_page_has_data(page, charts):
    numbers = [int(number) for number in re.findall(r"data-chart='(\d+)'", page)]
    assert numbers == list(range(len(charts)))
    assert all(chart["data"] and "template" not in chart["layout"] for chart in charts)


def test_every_match_has_its_own_score_and_charts(page, connection):
    query = f"SELECT match_id, goals_for, goals_against, venue FROM team_matches WHERE team_id = {LEICESTER_ID}"
    matches = {str(match_id): result for match_id, *result in connection.execute(query).fetchall()}
    contents = {part.split("'")[0]: part for part in variants(page, "mecz")}
    assert contents.keys() == matches.keys()
    for match_id, (goals_for, goals_against, venue) in matches.items():
        score = f"{goals_for}:{goals_against}" if venue == "home" else f"{goals_against}:{goals_for}"
        assert f" {score} " in re.search(r"<h2>(.*?)</h2>", contents[match_id]).group(1)
        assert contents[match_id].count("data-chart=") == 3


def test_filters_have_all_options(page):
    assert len(variants(page, "styl_gry")) == 3
    assert len(variants(page, "sezon")) == 3
    assert len(variants(page, "zawodnicy")) == len(set(re.findall(r"<h4>(.*?): miary na 90 minut</h4>", page)))


def test_page_does_not_contain_source_columns(page):
    assert not [name for name in ("player_id", "spell_id", "event_type", "bdata") if name in page]
