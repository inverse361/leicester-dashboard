from src.screens import match, opponent, players, season, style

SCREENS = {
    "style": ("Style of play", style.screen),
    "opponent": ("How to play them", opponent.screen),
    "players": ("Players", players.screen),
    "season": ("Season", season.screen),
    "match": ("Match", match.screen),
}
