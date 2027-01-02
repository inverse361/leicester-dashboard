from src.charts import without_zoom


def title(text):
    return dict(kind="title", text=text)


def heading(text, level=2):
    return dict(kind="heading", text=text, level=level)


def note(text):
    return dict(kind="note", text=text)


def html(text):
    return dict(kind="html", text=text)


def chart(title, how_to_read, figure, key):
    return dict(kind="chart", title=title, note=how_to_read, figure=without_zoom(figure), key=key)


def guided_chart(title, guide, figure, key):
    return chart(title, "", figure, key) | dict(guide=guide)


def table(title, how_to_read, frame, key):
    return dict(kind="table", title=title, note=how_to_read, frame=frame, key=key)


def columns(*parts, gap="small"):
    return dict(kind="columns", parts=parts, gap=gap)


def buttons(label, options, default, make):
    return dict(kind="buttons", label=label, options=options, default=default, make=make)


def select(label, options, default, make):
    return dict(kind="select", label=label, options=options, default=default, make=make)


def compare(labels, options, default, make):
    return dict(kind="compare", labels=labels, options=options, default=default, make=make)
