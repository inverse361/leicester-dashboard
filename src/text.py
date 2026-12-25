import re
from decimal import ROUND_HALF_UP, Decimal

from src.language import is_polish, t

OWN_GOAL = "Own goal"
ENDINGS = {1: "st", 2: "nd", 3: "rd"}
TOLERANCE = 0.1


def number(value, digits=1):
    step = Decimal(1).scaleb(-digits)
    text = str(Decimal(str(float(value))).quantize(step, rounding=ROUND_HALF_UP))
    return text.replace(".", ",") if is_polish() else text


def percent(value, digits=1):
    return f"{number(value, digits)}%"


def rank_text(rank):
    rank = int(rank)
    if is_polish():
        return f"{rank}."
    return f"{rank}th" if rank % 100 in (11, 12, 13) else f"{rank}{ENDINGS.get(rank % 10, 'th')}"


def place(rank):
    return t("{rank} of 20", rank=rank_text(rank))


def place_from_top(rank):
    if int(rank) == 1:
        return t("the most in the league")
    return t("{rank} highest in the league", rank=rank_text(rank))


def with_bold(text):
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def surname(full_name):
    return full_name.split(" ", 1)[-1]


def surname_chain(names):
    return " → ".join(surname(name) for name in names.split(" → "))


def scorer(name):
    return t(name) if name == OWN_GOAL else name


def compared_to(value, average):
    if value > average * (1 + TOLERANCE):
        return t("more than")
    if value < average * (1 - TOLERANCE):
        return t("less than")
    return t("about the same as")
