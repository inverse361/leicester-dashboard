import json
import re
from base64 import b64decode, b64encode
from html import escape

import numpy as np
from plotly.offline import get_plotlyjs_version

from src.ball import legend_ball_style, legend_balls
from src.config import NO_COMPARISON, ROOT, SITE_TITLE, SOURCE_NOTE, WIDE_CHARTS
from src.language import LANGUAGES, language, t
from src.screens import SCREENS
from src.site_look import on_band, restyled
from src.style import read_asset
from src.text import with_bold

OUTPUT = ROOT / "index.html"


def plain(value):
    if isinstance(value, dict):
        if "bdata" in value:
            return plain(np.frombuffer(b64decode(value["bdata"]), dtype=value["dtype"]).tolist())
        return {key: item if key == "base" else plain(item) for key, item in value.items()}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return round(value, 2) if isinstance(value, float) else value


def add_figure(figure, key, charts):
    content = plain(json.loads(figure.to_json()))
    content["layout"].pop("template")
    charts.append(restyled(content, key))
    return len(charts) - 1


def panel(block, content):
    note = block.get("guide") or f"<p class='note'>{with_bold(escape(block['note']))}</p>"
    return (
        f"<article class='panel{' band' if on_band(block['key']) else ''}'><h4>{escape(block['title'])}</h4>"
        f"<div class='scroll'>{content}</div>{note}</article>"
    )


def chart_html(block, charts):
    number = add_figure(block["figure"], block["key"], charts)
    width = WIDE_CHARTS.get(block["key"], 0)
    return panel(block, f"<div class='chart' data-chart='{number}' data-name='{block['key']}' style='--wide:{width}px'></div>")


def table_html(block, charts):
    return panel(block, block["frame"].reset_index().to_html(index=False, border=0))


def columns_html(block, charts):
    parts = "".join(f"<div>{blocks_html(blocks, charts)}</div>" for blocks in block["parts"])
    return f"<div class='columns {block['gap']}'>{parts}</div>"


def variants_html(contents, default):
    return "".join(
        f"<div class='variant' data-key='{escape(str(key))}'{'' if key == default else ' hidden'}>{content}</div>"
        for key, content in contents.items()
    )


def choice_html(block, control, charts):
    contents = {key: blocks_html(block["make"](key), charts) for key in block["options"]}
    stage = " stage" if contents[block["default"]].startswith("<article class='panel band'") else ""
    return (
        f"<div class='choice{stage}'>{control}"
        f"<div class='variants'>{variants_html(contents, block['default'])}</div></div>"
    )


def buttons_html(block, charts):
    name = f"{language.get()}-{len(charts)}"
    options = "".join(
        f"<label><input type='radio' name='{name}' value='{key}'{' checked' if key == block['default'] else ''}>"
        f"<span>{escape(label)}</span></label>"
        for key, label in block["options"].items()
    )
    control = f"<fieldset class='buttons'><legend>{escape(block['label'])}</legend>{options}</fieldset>"
    return choice_html(block, control, charts)


def list_html(label, options, default):
    items = "".join(
        f"<option value='{escape(str(key))}'{' selected' if key == default else ''}>{escape(text)}</option>"
        for key, text in options.items()
    )
    return f"<label class='list'>{escape(label)}<select autocomplete='off'>{items}</select></label>"


def select_html(block, charts):
    return choice_html(block, list_html(block["label"], block["options"], block["default"]), charts)


def compare_html(block, charts):
    options, (first, second) = block["options"], block["labels"]
    lists = list_html(first, options, block["default"]) + list_html(second, {"": t(NO_COMPARISON), **options}, "")
    contents = {key: blocks_html(block["make"](key, "single"), charts) for key in options}
    return (
        f"<div class='choice'><div class='lists'>{lists}</div>"
        f"<div class='variants'>{variants_html(contents, block['default'])}</div></div>"
    )


def title_html(block, charts):
    return f"<div class='hero'><div class='art' aria-hidden='true'></div><h1>{escape(block['text'])}</h1></div>"


def heading_html(block, charts):
    text = re.sub(r"\d+:\d+", r"<span class='result'>\g<0></span>", escape(block["text"]))
    return f"<h{block['level']}>{text}</h{block['level']}>"


RENDER = {
    "title": title_html,
    "heading": heading_html,
    "note": lambda block, charts: f"<p class='note'>{with_bold(escape(block['text']))}</p>",
    "html": lambda block, charts: block["text"],
    "chart": chart_html,
    "table": table_html,
    "columns": columns_html,
    "buttons": buttons_html,
    "select": select_html,
    "compare": compare_html,
}


def blocks_html(blocks, charts):
    return "".join(RENDER[block["kind"]](block, charts) for block in blocks)


def data_link(path, kind):
    return f"data:{kind};base64,{b64encode((ROOT / path).read_bytes()).decode()}"


def in_both(tag, render):
    versions = []
    for code in LANGUAGES:
        language.set(code)
        versions.append(f"<{tag} lang='{code}'>{render(code)}</{tag}>")
    language.set(LANGUAGES[0])
    return "".join(versions)


def text_in_both(text):
    return in_both("span", lambda code: escape(t(text)))


def merged(english, polish):
    if english == polish:
        return english
    if isinstance(english, dict) and isinstance(polish, dict) and english.keys() == polish.keys():
        return {key: merged(english[key], polish[key]) for key in english}
    if isinstance(english, list) and isinstance(polish, list) and len(english) == len(polish):
        return [merged(first, second) for first, second in zip(english, polish)]
    return {"en": english, "pl": polish}


def build_page():
    charts = {code: [] for code in LANGUAGES}
    screens = "".join(
        f"<section data-screen='{name}'>"
        + in_both("div", lambda code: blocks_html(make(), charts[code]))
        + "</section>"
        for name, (_, make) in SCREENS.items()
    )
    navigation = "".join(f"<a href='#{name}'>{text_in_both(title)}</a>" for name, (title, _) in SCREENS.items())
    all_charts = merged(charts["en"], charts["pl"])
    values = {
        "title": SITE_TITLE,
        "plotly": get_plotlyjs_version(),
        "style": read_asset("page.css") + legend_ball_style(),
        "legend_balls": legend_balls(),
        "font_latin": data_link("static/archivo-latin-variable.woff2", "font/woff2"),
        "font_latin_ext": data_link("static/archivo-latin-ext-variable.woff2", "font/woff2"),
        "icon": data_link("assets/ball.svg", "image/svg+xml"),
        "logo": data_link("assets/statsbomb_logo.png", "image/png"),
        "navigation": navigation,
        "screens": screens,
        "problem": text_in_both("The charts could not be loaded. Check your internet connection and refresh the page."),
        "source": text_in_both(SOURCE_NOTE),
        "code": text_in_both("Code and SQL:"),
        "charts": json.dumps(all_charts, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
        "script": read_asset("page.js"),
    }
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    for name, value in values.items():
        page = page.replace(f"{{{{{name}}}}}", value)
    return page


if __name__ == "__main__":
    OUTPUT.write_text(build_page(), encoding="utf-8", newline="\n")
    print(f"Saved {OUTPUT.name}: {OUTPUT.stat().st_size / 1e6:.1f} MB")
