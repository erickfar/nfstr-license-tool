"""Tiny translation layer.

Spanish is the source language: every UI string is written in Spanish in the
code and the tables in ``locales/`` map it to the other languages.  Missing
keys fall back to the Spanish text, so a partial translation never breaks the
interface.
"""
from __future__ import annotations

import json
import locale
import os
import tempfile

from .locales import de, en, fr, pl, ru

__all__ = [
    "LANGUAGES", "LANG", "tr", "set_language", "load_language",
    "save_language", "language_name",
]

LANGUAGES = {
    "es": "Espa\u00f1ol",
    "en": "English",
    "de": "Deutsch",
    "fr": "Fran\u00e7ais",
    "pl": "Polski",
    "ru": "\u0420\u0443\u0441\u0441\u043a\u0438\u0439",
}

TABLES = {
    "en": en.TABLE,
    "de": de.TABLE,
    "fr": fr.TABLE,
    "pl": pl.TABLE,
    "ru": ru.TABLE,
}

LANG = "es"


def language_name(code: str) -> str:
    return LANGUAGES.get(code, code)


def _settings_path() -> str:
    base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    folder = os.path.join(base, "NFSTR License Tool")
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        folder = tempfile.gettempdir()
    return os.path.join(folder, "settings.json")


def load_language() -> str:
    code = os.environ.get("NFSTR_TOOL_LANG", "").strip().lower()
    if code in LANGUAGES:
        return code
    try:
        with open(_settings_path(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        code = str(data.get("language", "")).lower()
        if code in LANGUAGES:
            return code
    except (OSError, ValueError):
        pass
    try:
        system = locale.getdefaultlocale()[0] or ""
    except Exception:
        system = ""
    prefix = system.lower().replace("_", "-").split("-", 1)[0]
    return prefix if prefix in LANGUAGES else "en"


def save_language(code: str) -> None:
    try:
        path = _settings_path()
        data = {}
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    data = json.load(fh) or {}
            except (OSError, ValueError):
                data = {}
        data["language"] = code
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
    except OSError:
        pass


def set_language(code: str) -> None:
    global LANG
    if code in LANGUAGES:
        LANG = code


def tr(text: str, **kwargs) -> str:
    """Translate ``text`` (a Spanish source string) into the active language."""
    if LANG != "es":
        table = TABLES.get(LANG) or {}
        text = table.get(text, text)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text
    return text


LANG = load_language()
