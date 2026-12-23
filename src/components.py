from src.language import t
from src.text import place


def number_tile(label, value, detail, explanation, strip=""):
    return (
        f"<div><div class='quiet'>{label}</div><strong>{value}</strong>{strip}"
        f"<div>{detail}</div><div class='quiet note'>{explanation}</div></div>"
    )


def number_row(tiles):
    return f"<div class='numbers'>{''.join(number_tile(*tile) for tile in tiles)}</div>"


def strip_position(value, values, lower_is_better):
    share = 100 * (value - min(values)) / (max(values) - min(values))
    return 100 - share if lower_is_better else share


def strip_mark(position, title, kind=""):
    return f"<span class='{kind}' title='{title}' style='left:{position:.1f}%'></span>"


def league_strip(teams, lower_is_better):
    values = [value for _, value, _ in teams]
    spots = [strip_position(value, values, lower_is_better) for value in values]
    others = [strip_mark(spot, title) for spot, (title, _, ours) in zip(spots, teams) if not ours]
    own = [strip_mark(spot, title, "own") for spot, (title, _, ours) in zip(spots, teams) if ours]
    average = strip_mark(sum(spots) / len(spots), t("league average"), "average")
    return f"<div class='strip'>{''.join(others)}{average}{''.join(own)}</div>"


def league_detail(average_text, rank):
    return t("league average {average} · {place}", average=average_text, place=place(rank))


def fact(headline, evidence):
    return f"<div class='fact'><b>{headline}</b><p class='quiet'>{evidence}</p></div>"


def player_card(name, role, sentence, measures):
    rows = "".join(
        f"<div class='score'><span>{label}</span><b class='{'high' if strong else ''}'>{text}</b></div>"
        for label, text, strong in measures
    )
    return f"<div><h5>{name}</h5><div class='quiet'>{role}</div><p>{sentence}</p>{rows}</div>"


def card_grid(cards):
    return f"<div class='players'>{''.join(cards)}</div>"


def profile_row(label, value, detail, explanation, strip):
    return (
        f"<div class='row profile'><div><b>{label}</b><div class='quiet'>{explanation}</div></div>{strip}"
        f"<div><strong>{value}</strong><div class='quiet'>{detail}</div></div></div>"
    )


def profile_rows(rows):
    return "".join(profile_row(*row) for row in rows)


def conclusion_rows(items):
    return "".join(
        f"<div class='row'><b>{headline}</b><div class='quiet'>{evidence}</div></div>" for headline, evidence in items
    )
