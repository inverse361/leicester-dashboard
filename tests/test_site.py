import json
import re

import pytest

from build import OUTPUT, build_page
from src.config import LEICESTER_ID
from src.language import LANGUAGES
from src.screens import SCREENS


@pytest.fixture(scope="module")
def page():
    return build_page()


@pytest.fixture(scope="module")
def charts(page):
    text = re.search(r'<script id="charts" type="application/json">(.*?)</script>', page, re.S).group(1)
    return json.loads(text)


def screen_in(page, screen, language):
    section = page.split(f"<section data-screen='{screen}'>")[1].split("</section>")[0]
    english, polish = section.split("<div lang='pl'>")
    return polish if language == "pl" else english


def variants(page, screen, language):
    return screen_in(page, screen, language).split("<div class='variant' data-key='")[1:]


def numbers_of_charts(text):
    return [int(number) for number in re.findall(r"data-chart='(\d+)'", text)]


def test_saved_page_is_up_to_date(page):
    assert OUTPUT.read_text(encoding="utf-8") == page


def test_template_has_no_empty_places(page):
    assert not re.findall(r"{{\w+}}", page)


def test_every_chart_on_the_page_has_data(page, charts):
    for language in LANGUAGES:
        text = "".join(screen_in(page, screen, language) for screen in SCREENS)
        assert numbers_of_charts(text) == list(range(len(charts)))
    assert all(chart["data"] and "template" not in chart["layout"] for chart in charts)


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_match_has_its_own_score_and_charts(page, connection, language):
    query = f"SELECT match_id, goals_for, goals_against, venue FROM team_matches WHERE team_id = {LEICESTER_ID}"
    matches = {str(match_id): result for match_id, *result in connection.execute(query).fetchall()}
    contents = {part.split("'")[0]: part for part in variants(page, "match", language)}
    assert contents.keys() == matches.keys()
    for match_id, (goals_for, goals_against, venue) in matches.items():
        score = f"{goals_for}:{goals_against}" if venue == "home" else f"{goals_against}:{goals_for}"
        heading = re.search(r"<h2>(.*?)</h2>", contents[match_id]).group(1)
        assert f" {score} " in re.sub(r"<.*?>", "", heading)
        assert contents[match_id].count("data-chart=") == 3


@pytest.mark.parametrize("language", LANGUAGES)
def test_filters_have_all_options(page, language):
    assert len(variants(page, "style", language)) == 3
    assert len(variants(page, "season", language)) == 3
    heading = "miary na 90 minut" if language == "pl" else "measures per 90 minutes"
    players = set(re.findall(rf"<h4>(.*?): {heading}</h4>", page))
    assert len(variants(page, "players", language)) == len(players) > 20


def test_english_version_has_no_polish_words(page):
    english = "".join(screen_in(page, screen, "en") for screen in SCREENS)
    assert not re.findall(r"\b(?:strzał|odbiór|średnia|miejsce|bramki|mecz|drużyn)\w*", english)


def test_page_does_not_contain_source_columns(page):
    assert not [name for name in ("player_id", "spell_id", "event_type", "bdata") if name in page]
