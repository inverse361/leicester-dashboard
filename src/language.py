import json
from contextvars import ContextVar

from src.config import ROOT

LANGUAGES = ("en", "pl")
POLISH = json.loads((ROOT / "translations" / "pl.json").read_text(encoding="utf-8"))
language = ContextVar("language", default="en")


def is_polish():
    return language.get() == "pl"


def t(text, **values):
    template = POLISH[text] if is_polish() else text
    return template.format(**values)


def translated(options):
    return {key: t(label) for key, label in options.items()}


def separators():
    return ", " if is_polish() else ".,"
