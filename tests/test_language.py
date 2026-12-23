import ast
from string import Formatter

import pytest

from src.config import LEICESTER_ID, NO_COMPARISON, ROOT, SCOPE_NAMES, SITE_TITLE, SOURCE_NOTE
from src.language import POLISH, language, separators, t
from src.measures import load
from src.screens import SCREENS
from src.screens.players import MEASURE_LABELS, PEER_NAMES, SHORT_LABELS
from src.text import number, place, plural, rank_text


@pytest.fixture
def polish():
    token = language.set("pl")
    yield
    language.reset(token)


def fields(text):
    return {name for _, name, _, _ in Formatter().parse(text) if name}


def texts_in_code():
    files = [ROOT / "build.py", *(ROOT / "src").rglob("*.py")]
    calls = [node for file in files for node in ast.walk(ast.parse(file.read_text(encoding="utf-8")))]
    return {
        node.args[0].value
        for node in calls
        if isinstance(node, ast.Call)
        and getattr(node.func, "id", "") in ("t", "text_in_both", "plural")
        and node.args
        and isinstance(node.args[-1 if node.func.id == "plural" else 0], ast.Constant)
        and isinstance(node.args[0], ast.Constant)
    }


def test_every_text_has_a_translation():
    labels = [*MEASURE_LABELS.values(), *SHORT_LABELS.values(), *PEER_NAMES, *PEER_NAMES.values(), *SCOPE_NAMES.values()]
    screens = [title for title, _ in SCREENS.values()]
    assert not {*texts_in_code(), *labels, *screens, NO_COMPARISON, SITE_TITLE, SOURCE_NOTE} - POLISH.keys()


def test_translations_keep_all_values():
    different = [text for text, translation in POLISH.items() if fields(text) != fields(translation)]
    assert different == []


def test_labels_from_sql_have_translations():
    columns = [("goal_sources", "source"), ("recovery_points", "recovery_kind"), ("player_measures", "position_group")]
    for name, column in columns:
        parameters = {"match_id": None, "team_id": LEICESTER_ID} if name == "recovery_points" else {}
        assert set(load(name, **parameters)[column].dropna()) <= POLISH.keys()


def test_english_numbers_and_ranks():
    assert (number(7.74), separators()) == ("7.7", ".,")
    assert [rank_text(rank) for rank in (1, 2, 3, 4, 11, 12, 13)] == ["1st", "2nd", "3rd", "4th", "11th", "12th", "13th"]
    assert place(2) == "2nd of 20"
    assert [plural(count, "shot|shots") for count in (0, 1, 2, 5)] == ["0 shots", "1 shot", "2 shots", "5 shots"]


def test_polish_numbers_and_ranks(polish):
    assert (number(7.74), separators()) == ("7,7", ", ")
    assert place(2) == "2. miejsce na 20"
    assert [plural(count, "shot|shots") for count in (1, 2, 5, 12, 22)] == [
        "1 strzał", "2 strzały", "5 strzałów", "12 strzałów", "22 strzały",
    ]
    assert t("Goals") == "Gole"
