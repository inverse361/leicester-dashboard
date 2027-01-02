from src.screens import match, opponent, players, season, style, tempo

SCREENS = {
    "style": ("Style of play", style.screen),
    "tempo": ("Tempo", tempo.screen),
    "opponent": ("How to play them", opponent.screen),
    "players": ("Players", players.screen),
    "season": ("Season", season.screen),
    "match": ("Match", match.screen),
}
