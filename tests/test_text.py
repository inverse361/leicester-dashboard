from src.config import LEICESTER_ID
from src.text import number, surname, surname_chain


def test_surname_chain_keeps_order_and_long_surnames():
    assert surname_chain("Danny Simpson → Ritchie De Laet → Jamie Vardy") == "Simpson → De Laet → Vardy"


def test_number_rounds_halves_up():
    assert [number(value) for value in (51.65, 12.85, 7.74)] == ["51.7", "12.9", "7.7"]
    assert [number(value, 0) for value in (0.5, 2.5)] == ["1", "3"]


def test_leicester_surnames_are_unique(connection):
    query = f"""
        SELECT DISTINCT player_name FROM players
        JOIN team_matches USING (match_id, team_id)
        WHERE team_id = {LEICESTER_ID}
    """
    names = [row[0] for row in connection.execute(query).fetchall()]
    assert len({surname(name) for name in names}) == len(names)
