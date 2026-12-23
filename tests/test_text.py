from src.config import LEICESTER_ID
from src.text import surname, surname_chain


def test_surname_chain_keeps_order_and_long_surnames():
    assert surname_chain("Danny Simpson → Ritchie De Laet → Jamie Vardy") == "Simpson → De Laet → Vardy"


def test_leicester_surnames_are_unique(connection):
    query = f"""
        SELECT DISTINCT player_name FROM players
        JOIN team_matches USING (match_id, team_id)
        WHERE team_id = {LEICESTER_ID}
    """
    names = [row[0] for row in connection.execute(query).fetchall()]
    assert len({surname(name) for name in names}) == len(names)
