import json
from base64 import b64decode, b64encode
from html import escape

import numpy as np
from plotly.offline import get_plotlyjs_version

from src.config import NO_COMPARISON, ROOT, SITE_TITLE, SOURCE_NOTE, WIDE_CHARTS
from src.screens import SCREENS
from src.style import read_asset, style_sheet

OUTPUT = ROOT / "index.html"


def plain(value):
    if isinstance(value, dict):
        if "bdata" in value:
            return plain(np.frombuffer(b64decode(value["bdata"]), dtype=value["dtype"]).tolist())
        return {key: item if key == "base" else plain(item) for key, item in value.items()}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return round(value, 2) if isinstance(value, float) else value


def add_figure(figure, charts):
    content = plain(json.loads(figure.to_json()))
    content["layout"].pop("template")
    charts.append(content)
    return len(charts) - 1


def panel(block, content):
    return (
        f"<article class='panel'><h4>{escape(block['title'])}</h4>"
        f"<div class='scroll'>{content}</div><p class='note'>{escape(block['note'])}</p></article>"
    )


def chart_html(block, charts):
    number = add_figure(block["figure"], charts)
    width = WIDE_CHARTS.get(block["key"], 0)
    return panel(block, f"<div class='chart' data-chart='{number}' style='--wide:{width}px'></div>")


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
    return f"<div class='choice'>{control}<div class='variants'>{variants_html(contents, block['default'])}</div></div>"


def buttons_html(block, charts):
    name = f"choice-{len(charts)}"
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
    lists = list_html(first, options, block["default"]) + list_html(second, {"": NO_COMPARISON, **options}, "")
    contents = {key: blocks_html(block["make"](key, "single"), charts) for key in options}
    return (
        f"<div class='choice'><div class='lists'>{lists}</div>"
        f"<div class='variants'>{variants_html(contents, block['default'])}</div></div>"
    )


RENDER = {
    "title": lambda block, charts: f"<h1>{escape(block['text'])}</h1>",
    "heading": lambda block, charts: f"<h{block['level']}>{escape(block['text'])}</h{block['level']}>",
    "note": lambda block, charts: f"<p class='note'>{escape(block['text'])}</p>",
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


def build_page():
    charts = []
    screens = "".join(
        f"<section data-screen='{name}'>{blocks_html(make(), charts)}</section>"
        for name, (_, make) in SCREENS.items()
    )
    values = {
        "title": SITE_TITLE,
        "plotly": get_plotlyjs_version(),
        "style": style_sheet("common.css", "page.css"),
        "font_latin": data_link("static/afacad-latin-wght-normal.woff2", "font/woff2"),
        "font_latin_ext": data_link("static/afacad-latin-ext-wght-normal.woff2", "font/woff2"),
        "icon": data_link("assets/ball.svg", "image/svg+xml"),
        "logo": data_link("assets/statsbomb_logo.png", "image/png"),
        "navigation": "".join(f"<a href='#{name}'>{title}</a>" for name, (title, _) in SCREENS.items()),
        "screens": screens,
        "source": SOURCE_NOTE,
        "charts": json.dumps(charts, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
        "script": read_asset("page.js"),
    }
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    for name, value in values.items():
        page = page.replace(f"{{{{{name}}}}}", value)
    return page


if __name__ == "__main__":
    OUTPUT.write_text(build_page(), encoding="utf-8", newline="\n")
    print(f"Zapisano {OUTPUT.name}: {OUTPUT.stat().st_size / 1e6:.1f} MB")
