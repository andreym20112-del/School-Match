"""Small helpers used by the screen files."""
import sqlite3
from datetime import date

import streamlit as st

import accounts
import school_match as sm
import theme

DB_ERROR = (OSError, sqlite3.Error)


def do(store, rule, *args, done="Saved.", after=None, **extra):
    """Run one rule inside a transaction, then refresh the screen."""
    try:
        def change(data):
            user = st.session_state.get("user")
            if not accounts.session_ok(data["players"], user,
                                       st.session_state.get("stamp")):
                raise ValueError("Please log in again.")
            result = rule(data, *args, **extra)
            return result, data

        result, data = store.update(change)
        if after:  # only when the change was saved
            after(data)
        st.session_state.done = done(result) if callable(done) else done
    except ValueError as error:
        st.session_state.flash = str(error)
    except DB_ERROR as error:
        st.session_state.flash = (f"Could not save the data. "
                                  f"{type(error).__name__}: {error}")
    st.rerun()


def nice_day(day):
    return date.fromisoformat(day).strftime("%A %d %B")


def show_place(place, admin=False):
    sport = place["sports"][0] if place["sports"] else ""
    st.html(theme.place_picture(sm.photo_path(place), theme.style(sport)[0],
                                admin))
