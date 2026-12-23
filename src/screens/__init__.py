from src.screens import match, opponent, players, season, style

SCREENS = {
    "styl_gry": ("Styl gry", style.screen),
    "jak_grac_przeciwko": ("Jak grać przeciwko", opponent.screen),
    "zawodnicy": ("Zawodnicy", players.screen),
    "sezon": ("Sezon", season.screen),
    "mecz": ("Mecz", match.screen),
}
