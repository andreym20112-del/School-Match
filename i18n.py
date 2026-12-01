"""Thai and English. t("English text") gives the text in the language of
the person. The Thai texts are in i18n_th.py.

How it works: a text is looked up as it is (EXACT). Texts with a number or a
name inside are matched with PATTERNS. A text with no translation is shown in
English, so nothing breaks when a text is missing.
"""
import re
from datetime import date

import streamlit as st

import i18n_th

LANGS = {"en": "EN", "th": "ไทย"}
COOKIE = "sm_lang"
_patterns = [(re.compile(rx), out) for rx, out in i18n_th.PATTERNS]


def lang():
    """The chosen language, else the one of the cookie, else of the browser."""
    chosen = st.session_state.get("lang")
    if chosen not in LANGS:
        try:
            chosen = st.context.cookies.get(COOKIE)
            if chosen not in LANGS:
                chosen = "th" if str(st.context.locale or "").lower(
                ).startswith("th") else "en"
        except (AttributeError, RuntimeError):
            chosen = "en"
        st.session_state.lang = chosen
    return chosen


def thai():
    return lang() == "th"


def _level(text):
    """M3/5 becomes ม.3/5 in Thai."""
    return re.sub(r"\bM([1-6])\b", r"ม.\1", text)


def t(text):
    """Translate one text (other kinds of values are returned as they are)."""
    if not isinstance(text, str) or not thai() or not text.strip():
        return text
    found = i18n_th.EXACT.get(text)
    if found:
        return _level(found)
    for rx, out in _patterns:
        match = rx.fullmatch(text)
        if match:
            return _level(out.format(*(t(g) for g in match.groups())))
    return _level(text)


def cls(text):
    """A class name such as M3/5, in the language of the person."""
    return _level(text) if thai() and isinstance(text, str) else text


def day_text(day, short=False):
    """A date written with the names of days and months in Thai."""
    if not thai():
        return day.strftime("%a %d %b" if short else "%A %d %B")
    weekday = (i18n_th.DAYS_SHORT if short else i18n_th.DAYS)[day.weekday()]
    month = (i18n_th.MONTHS_SHORT if short else i18n_th.MONTHS)[day.month - 1]
    return f"{weekday} {day.day} {month}"


def switch():
    """Small button that changes the language."""
    other = "en" if thai() else "th"

    def change():
        st.session_state.lang = other
        st.session_state.save_lang = True
    st.button("🌐 " + LANGS[other], key="lang_switch", on_click=change,
              help="ภาษาไทย / English")


def remember():
    """After a change, keep the language in a cookie of this device."""
    if st.session_state.pop("save_lang", False):
        st.html(f"<script>document.cookie = '{COOKIE}={lang()}; "
                "max-age=31536000; path=/; SameSite=Lax';</script>",
                unsafe_allow_javascript=True)
