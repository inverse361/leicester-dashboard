from src.config import BACKGROUND, BLUE, DOT, GREEN, LINE, MUTED, NAV, NAV_LINE, PANEL, ROOT, SOFT, TEXT

COLORS = {
    "background": BACKGROUND, "panel": PANEL, "nav": NAV, "nav-line": NAV_LINE, "line": LINE,
    "text": TEXT, "muted": MUTED, "soft": SOFT, "dot": DOT, "blue": BLUE, "green": GREEN,
}


def read_asset(name):
    return (ROOT / "assets" / name).read_text(encoding="utf-8")


def style_sheet(*names):
    variables = "".join(f"--{name}:{color};" for name, color in COLORS.items())
    return f":root{{{variables}}}" + "".join(read_asset(name) for name in names)
