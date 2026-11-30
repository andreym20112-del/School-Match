"""School Match v6.

Run:            python -m streamlit run app.py
Presentation:   python -m streamlit run app.py -- --demo

Without secrets the data is saved on this computer. With a [firebase] section
in .streamlit/secrets.toml it is saved in Firebase (see FIREBASE.md).
"""
import secrets
import sqlite3
import sys
from pathlib import Path

import streamlit as st

import accounts
import admin_screen
import demo
import school_match as sm
import screens
import storage
import theme
from common import DB_ERROR, do

st.set_page_config(page_title="School Match", page_icon="🏆",
                   layout="centered")

FOLDER = Path(__file__).parent
DEMO = "--demo" in sys.argv
REAL_DB = FOLDER / "school_match.db"
DB = FOLDER / "demo.db" if DEMO else REAL_DB
SETUP_FILE = FOLDER / "setup_code.txt"
LOGO = "<div class='sm-logo'>SCHOOL <b>MATCH</b></div>"


def secret(name, default=None):
    """Read .streamlit/secrets.toml (or the Secrets box of the web app)."""
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return default


@st.cache_resource
def firebase_client(database_name, project):
    import firebase_store  # only the web version needs it
    return firebase_store.connect(dict(st.secrets["firebase"]), database_name)


def open_store():
    if DEMO:
        return storage.Local(DB)
    key = secret("firebase")
    if not key:
        return storage.Local(DB, FOLDER / "data_v3.json")
    import firebase_store
    client = firebase_client(secret("firebase_database", "(default)"),
                             key["project_id"])
    return firebase_store.Cloud(client)


def same(a, b):
    return secrets.compare_digest(a.strip().encode(), str(b).encode())


def setup_code(web):
    """From the secrets. On one computer, a random code in a file."""
    code = secret("setup_code")
    if code or web:
        return str(code or "")
    if not SETUP_FILE.exists():
        SETUP_FILE.write_text(secrets.token_hex(4), encoding="utf-8")
    return SETUP_FILE.read_text(encoding="utf-8-sig").strip()


def start_session(data, name):
    st.session_state.user = name
    st.session_state.stamp = accounts.stamp(data["players"][name])


def end_session():
    st.session_state.clear()


# ---------- Screens before login ----------

def teacher_setup(web):
    st.header("First start: create the teacher account")
    expected = setup_code(web)
    if web and len(expected) < 12:
        st.error("Add a setup_code of 12 or more characters to the secrets "
                 "of the app, then reload.")
        return
    if secret("setup_code"):
        st.write("Type the **setup_code** written in the secrets.")
    else:
        st.write("Open the file **setup_code.txt** in the app folder on this "
                 "computer and type the code.")
    with st.form("setup"):
        code = st.text_input("Setup code", type="password")
        name = st.text_input("Teacher nickname", max_chars=15)
        pin = st.text_input("PIN or password (6 or more)", type="password",
                            max_chars=accounts.MAX_PIN)
        again = st.text_input("Type it again", type="password",
                              max_chars=accounts.MAX_PIN)
        if st.form_submit_button("Create teacher account", type="primary"):
            if not same(code, expected):
                st.error("Wrong setup code.")
            elif pin != again:
                st.error("The two PINs are different.")
            else:
                try:
                    def create(data):
                        new = accounts.create_teacher(data, name, pin)
                        return new, data

                    name, data = STORE.update(create)
                    start_session(data, name)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
                except DB_ERROR as error:
                    st.error(f"Could not save: {error}")


def login_screen(data, web):
    school_code = str(secret("school_code", ""))
    theme.banner(data, "banner:login", "Play. Win. Rank up.",
                 "The sports league of our school.", "🏆", colour="#a4392b")
    tab_in, tab_new = st.tabs(["Log in", "New student"])
    with tab_in, st.form("login"):
        name = st.text_input("Nickname", max_chars=15)
        pin = st.text_input("PIN", type="password", max_chars=accounts.MAX_PIN)
        if st.form_submit_button("Log in", type="primary", width="stretch"):
            try:
                def check(data):
                    return (*accounts.login(data, name, pin), data)

                found, message, data = STORE.update(check)
                if found:
                    start_session(data, found)
                    st.rerun()
                st.error(message)
            except DB_ERROR as error:
                st.error(f"Could not open the data: {error}")
    with tab_new:
        if web and not school_code:
            st.info("New accounts are closed. The teacher must add a "
                    "school_code to the secrets.")
            return
        st.caption("Only students of our school. An admin checks every new "
                   "account. Do not use a PIN you use somewhere else.")
        with st.form("register"):
            name = st.text_input("Choose a nickname", max_chars=15)
            left, right = st.columns(2)
            level = left.selectbox("Level", sm.LEVELS)
            room = right.selectbox("Room", sm.ROOMS)
            pin = st.text_input("Choose a PIN (6 or more)", type="password",
                                max_chars=accounts.MAX_PIN)
            again = st.text_input("Type the PIN again", type="password",
                                  max_chars=accounts.MAX_PIN)
            code = ""
            if school_code:
                code = st.text_input("School code (ask your teacher)",
                                     type="password", max_chars=60)
            if st.form_submit_button("Ask for an account", width="stretch"):
                if school_code and not same(code, school_code):
                    st.error("Wrong school code.")
                elif pin != again:
                    st.error("The two PINs are different.")
                else:
                    try:
                        STORE.update(lambda data: accounts.register(
                            data, name, level, room, pin))
                        st.success("Sent. Wait for an admin to approve it, "
                                   "then log in.")
                    except ValueError as error:
                        st.error(str(error))
                    except DB_ERROR as error:
                        st.error(f"Could not save: {error}")


def pin_form(user, key):
    with st.form(key, clear_on_submit=True):
        old = st.text_input("Current PIN", type="password",
                            max_chars=accounts.MAX_PIN)
        new = st.text_input("New PIN (6 or more)", type="password",
                            max_chars=accounts.MAX_PIN)
        again = st.text_input("Type the new PIN again", type="password",
                              max_chars=accounts.MAX_PIN)
        if st.form_submit_button("Change PIN"):
            if new != again:
                st.error("The two PINs are different.")
            else:
                do(STORE, accounts.change_pin, user, old, new, done="PIN changed.",
                   after=lambda data: start_session(data, user))


# ---------- Page ----------

theme.apply()
st.html(LOGO)

try:
    if DEMO:
        demo.create(DB, REAL_DB)
    STORE = open_store()
    WEB = not isinstance(STORE, storage.Local)
    sm.photo_cloud = STORE if WEB else None
    STORE.prepare()
    data = STORE.load()
except (OSError, sqlite3.Error, ValueError, KeyError) as error:
    st.error(f"Could not open the data. {type(error).__name__}: {error}")
    st.stop()

players = data["players"]

# empty box that is always there, so the page does not jump after a message
message_box = st.empty()
if "flash" in st.session_state:
    st.session_state.pop("done", None)
    message_box.warning(st.session_state.pop("flash"))
elif "done" in st.session_state:
    message_box.success(st.session_state.pop("done"))

if DEMO:
    names = list(players)
    if st.session_state.get("demo_user") not in names:
        st.session_state.demo_user = "Ant" if "Ant" in names else names[0]
    chosen = st.selectbox(
        "Demo account", names, key="demo_user",
        help="Sample data and no time rules. Real data is not changed.")
    start_session(data, chosen)
elif not any(p["role"] == "teacher" for p in players.values()):
    teacher_setup(WEB)
    st.stop()

user = st.session_state.get("user")
if user and not accounts.session_ok(players, user, st.session_state.stamp):
    end_session()
    user = None
    message_box.warning("Please log in again.")
if not user:
    login_screen(data, WEB)
    st.stop()

me = players[user]
if me["must_change"]:
    st.header("Choose your own PIN")
    st.caption("An admin gave you a temporary PIN. Change it to continue.")
    pin_form(user, "forced")
    st.button("Log out", on_click=end_session)
    st.stop()

page = screens.Page(STORE, DEMO, data, user)
role = {"teacher": "Teacher", "admin": "Student admin",
        "student": "Student"}[me["role"]]
alerts = sum(page.needs_my_answer(m) or page.my_challenge(m)
             for m in page.matches)
theme.hud(user, role + (f" · {me['class']}" if me["class"] else ""),
          theme.pill(f"🔔 {alerts}", "ranked") if alerts else "")
with st.container(horizontal=True):
    st.button("🔄 Refresh", help="See what other people just did.")
    if not DEMO:
        with st.popover("🔑 My PIN"):
            pin_form(user, "own")
        st.button("🚪 Log out", on_click=end_session)

PAGES = {"🏠 Home": screens.home, "🎮 Play": screens.play,
         "📋 Matches": screens.matches, "🏆 Ranking": screens.ranking_page,
         "📍 Places": screens.places}
if page.admin:
    PAGES["🛠 Admin"] = lambda p: admin_screen.show(p.store, p.data, p.user)
if st.session_state.get("menu") not in PAGES:
    st.session_state.menu = "🏠 Home"
choice = st.segmented_control("Menu", list(PAGES), key="menu", required=True,
                              label_visibility="collapsed", width="stretch")
PAGES[choice](page)
