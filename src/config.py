from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PARQUET_DIR = ROOT / "data" / "parquet"
SQL_DIR = ROOT / "sql"

BASE_URL = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
COMPETITION_ID = 2
SEASON_ID = 27
EXPECTED_MATCHES = 380

DOWNLOAD_WORKERS = 16
DOWNLOAD_ATTEMPTS = 5
DOWNLOAD_TIMEOUT = 60

LEICESTER_ID = 22
LEICESTER = "Leicester City"

SHOT_WINDOW = 15
SHOT_WINDOWS = [10, 15, 20]

PITCH_LENGTH = 120
PITCH_WIDTH = 80
BOX_X = 102
BOX_Y_MIN = 18
BOX_Y_MAX = 62
PPDA_PASS_MAX_X = 72

ZONE_COLUMNS = 6
ZONE_ROWS = 3
MIN_ZONE_RECOVERIES = 40

MIN_MINUTES = 900
HIGH_PERCENTILE = 75

BACKGROUND = "#0e1320"
PANEL = "#161e2f"
LINE = "#33405c"
TEXT = "#e8ecf4"
MUTED = "#9aa6bd"
BLUE = "#4c8dff"
ORANGE = "#ff9f43"
FONT = "Barlow, sans-serif"
HEADING_FONT = "Barlow Condensed, Barlow, sans-serif"

SCOPE_NAMES = {"all": "Wszystkie", "home": "Dom", "away": "Wyjazd"}
KEY_PLAYERS = ["Jamie Vardy", "Riyad Mahrez", "N'Golo Kanté", "Danny Drinkwater", "Wes Morgan"]
