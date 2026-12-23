def number(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def percent(value, digits=1):
    return f"{number(value, digits)}%"


def place(rank):
    return f"{int(rank)}. miejsce na 20"


def place_from_top(rank):
    if int(rank) == 1:
        return "najwięcej w lidze"
    return f"{int(rank)}. najwyższy wynik w lidze"


def surname(full_name):
    return full_name.split(" ", 1)[-1]


def surname_chain(names):
    return " → ".join(surname(name) for name in names.split(" → "))


def plural(count, one, few, many):
    count = int(count)
    if count == 1:
        return f"{count} {one}"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return f"{count} {few}"
    return f"{count} {many}"


def compared_to(value, average, tolerance=0.1):
    if value > average * (1 + tolerance):
        return "więcej niż"
    if value < average * (1 - tolerance):
        return "mniej niż"
    return "mniej więcej tyle, ile"
