from src.language import is_polish, t

OWN_GOAL = "Own goal"
ENDINGS = {1: "st", 2: "nd", 3: "rd"}


def number(value, digits=1):
    text = f"{value:.{digits}f}"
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


def surname(full_name):
    return full_name.split(" ", 1)[-1]


def surname_chain(names):
    return " → ".join(surname(name) for name in names.split(" → "))


def scorer(name):
    return t(name) if name == OWN_GOAL else name


def plural(count, forms):
    count = int(count)
    words = t(forms).split("|")
    if count == 1:
        return f"{count} {words[0]}"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return f"{count} {words[1]}"
    return f"{count} {words[-1]}"


def compared_to(value, average, tolerance=0.1):
    if value > average * (1 + tolerance):
        return t("more than")
    if value < average * (1 - tolerance):
        return t("less than")
    return t("about the same as")
