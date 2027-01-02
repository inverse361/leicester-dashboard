from src.language import t
from src.text import place, with_bold


def number_tile(label, value, detail, explanation, strip=""):
    return (
        f"<div><div class='quiet'>{label}</div><strong>{value}</strong>{strip}"
        f"<div class='detail'>{with_bold(detail)}</div><div class='quiet note'>{with_bold(explanation)}</div></div>"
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
    return t("league average {average} · **{place}**", average=average_text, place=place(rank))


def fact(headline, evidence):
    return f"<div class='fact'><b>{headline}</b><p class='quiet'>{with_bold(evidence)}</p></div>"


def swatch(*colors):
    return f"<i class='swatch' style='background:linear-gradient(90deg,{','.join(colors)})'></i>"


def reading_guide(items, wide=False):
    rows = "".join(f"<div>{mark}<p><b>{label}</b>{with_bold(text)}</p></div>" for mark, label, text in items)
    return f"<div class='guide{' wide' if wide else ''}'>{rows}</div>"


def player_card(name, role, sentence, measures):
    rows = "".join(
        f"<div class='score'><span>{label}</span><b class='{'high' if strong else ''}'>{text}</b></div>"
        for label, text, strong in measures
    )
    return f"<div><h5>{name}</h5><div class='quiet'>{role}</div><p>{with_bold(sentence)}</p>{rows}</div>"


def card_grid(cards):
    return f"<div class='players'>{''.join(cards)}</div>"


def conclusion_rows(items):
    return "".join(
        f"<div class='row'><b>{headline}</b><div class='quiet'>{with_bold(evidence)}</div></div>" for headline, evidence in items
    )
