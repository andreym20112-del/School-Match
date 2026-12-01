"""School Match v6.

Run:            python -m streamlit run app.py
Presentation:   python -m streamlit run app.py -- --demo

Without secrets the data is saved on this computer. With a [firebase] section
in .streamlit/secrets.toml it is saved in Firebase (see FIREBASE.md).
"""
import hashlib
import json
import secrets
import sqlite3
import sys
from pathlib import Path

import streamlit as st

import accounts
import admin_screen
import i18n
import demo
import live
import school_match as sm
import screens
import storage
import theme
from common import DB_ERROR, do
from i18n import cls, t

st.set_page_config(page_title="School Match", page_icon="🏆",
                   layout="centered")

FOLDER = Path(__file__).parent
DEMO = "--demo" in sys.argv
REAL_DB = FOLDER / "school_match.db"
DB = FOLDER / "demo.db" if DEMO else REAL_DB
SETUP_FILE = FOLDER / "setup_code.txt"
SECRET_FILE = FOLDER / "session_secret.txt"
COOKIE = "sm_session"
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


def session_secret(web):
    """Key that signs the 'stay logged in' cookie. Never shown to anybody."""
    configured = secret("session_secret")
    if configured:
        return str(configured)
    if web:  # the web app already has a private key in its secrets
        return hashlib.sha256(
            str(secret("firebase")["private_key"]).encode()).hexdigest()
    if not SECRET_FILE.exists():
        SECRET_FILE.write_text(secrets.token_hex(32), encoding="utf-8")
    return SECRET_FILE.read_text(encoding="utf-8").strip()


def start_session(data, name, remember=True):
    """remember: also give this device a cookie (not when it came from one)."""
    st.session_state.user = name
    st.session_state.stamp = accounts.stamp(data["players"][name])
    st.session_state.pop("logged_out", None)
    if remember and st.session_state.get("keep_login", True):
        st.session_state.issue_cookie = True


def end_session():
    chosen = st.session_state.get("lang")
    st.session_state.clear()
    if chosen:  # the language stays after logging out
        st.session_state.lang = chosen
    st.session_state.logged_out = True  # do not log in again from the cookie
    st.session_state.clear_cookie = True


def cookie_script(value, days):
    """Set (or, with days=0, delete) the cookie of this device."""
    age = days * 86400
    return st.html(
        "<script>document.cookie = " + json.dumps(
            f"{COOKIE}={value}; max-age={age}; path=/; SameSite=Lax")
        + " + (location.protocol === 'https:' ? '; Secure' : '');</script>",
        unsafe_allow_javascript=True)


# ---------- Screens before login ----------

def teacher_setup(web):
    st.header(t("First start: create the teacher account"))
    expected = setup_code(web)
    if web and len(expected) < 12:
        st.error(t("Add a setup_code of 12 or more characters to the secrets "
                 "of the app, then reload."))
        return
    if secret("setup_code"):
        st.write(t("Type the **setup_code** written in the secrets."))
    else:
        st.write(t("Open the file **setup_code.txt** in the app folder on this "
                 "computer and type the code."))
    with st.form("setup"):
        code = st.text_input(t("Setup code"), type="password")
        name = st.text_input(t("Teacher nickname"), max_chars=15)
        pin = st.text_input(t("PIN or password (6 or more)"), type="password",
                            max_chars=accounts.MAX_PIN)
        again = st.text_input(t("Type it again"), type="password",
                              max_chars=accounts.MAX_PIN)
        if st.form_submit_button(t("Create teacher account"), type="primary"):
            if not same(code, expected):
                st.error(t("Wrong setup code."))
            elif pin != again:
                st.error(t("The two PINs are different."))
            else:
                try:
                    def create(data):
                        new = accounts.create_teacher(data, name, pin)
                        return new, data

                    name, data = STORE.update(create)
                    start_session(data, name)
                    st.rerun()
                except ValueError as error:
                    st.error(t(str(error)))
                except DB_ERROR as error:
                    st.error(t(f"Could not save: {error}"))


def login_screen(data, web):
    school_code = str(secret("school_code", ""))
    theme.banner(data, "banner:login", "Play. Win. Rank up.",
                 "The sports league of our school.", "🏆", colour="#a4392b")
    tab_in, tab_new = st.tabs([t("Log in"), t("New student")])
    with tab_in, st.form("login"):
        name = st.text_input(t("Nickname"), max_chars=15)
        pin = st.text_input(t("PIN"), type="password", max_chars=accounts.MAX_PIN)
        st.checkbox(t("Keep me logged in on this device"), True,
                    key="keep_login",
                    help=t("Do not tick this on a computer that other people "
                         "use."))
        if st.form_submit_button(t("Log in"), type="primary", width="stretch"):
            try:
                def check(data):
                    return (*accounts.login(data, name, pin), data)

                found, message, data = STORE.update(check)
                if found:
                    start_session(data, found)
                    st.rerun()
                st.error(t(message))
            except DB_ERROR as error:
                st.error(t(f"Could not open the data: {error}"))
    with tab_new:
        if web and not school_code:
            st.info(t("New accounts are closed. The teacher must add a "
                    "school_code to the secrets."))
            return
        st.caption(t("Only students of our school. An admin checks every new "
                   "account. Do not use a PIN you use somewhere else."))
        with st.form("register"):
            name = st.text_input(t("Choose a nickname"), max_chars=15)
            left, right = st.columns(2)
            level = left.selectbox(t("Level"), sm.LEVELS)
            room = right.selectbox(t("Room"), sm.ROOMS)
            pin = st.text_input(t("Choose a PIN (6 or more)"), type="password",
                                max_chars=accounts.MAX_PIN)
            again = st.text_input(t("Type the PIN again"), type="password",
                                  max_chars=accounts.MAX_PIN)
            code = ""
            if school_code:
                code = st.text_input(t("School code (ask your teacher)"),
                                     type="password", max_chars=60)
            if st.form_submit_button(t("Ask for an account"), width="stretch"):
                if school_code and not same(code, school_code):
                    st.error(t("Wrong school code."))
                elif pin != again:
                    st.error(t("The two PINs are different."))
                else:
                    try:
                        STORE.update(lambda data: accounts.register(
                            data, name, level, room, pin))
                        st.success(t("Sent. Wait for an admin to approve it, "
                                   "then log in."))
                    except ValueError as error:
                        st.error(t(str(error)))
                    except DB_ERROR as error:
                        st.error(t(f"Could not save: {error}"))


def pin_form(user, key):
    with st.form(key, clear_on_submit=True):
        old = st.text_input(t("Current PIN"), type="password",
                            max_chars=accounts.MAX_PIN)
        new = st.text_input(t("New PIN (6 or more)"), type="password",
                            max_chars=accounts.MAX_PIN)
        again = st.text_input(t("Type the new PIN again"), type="password",
                              max_chars=accounts.MAX_PIN)
        if st.form_submit_button(t("Change PIN")):
            if new != again:
                st.error(t("The two PINs are different."))
            else:
                do(STORE, accounts.change_pin, user, old, new, done="PIN changed.",
                   after=lambda data: start_session(data, user))


# ---------- Page ----------

theme.apply()
with st.container(horizontal=True, horizontal_alignment="right"):
    i18n.switch()
i18n.remember()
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
    st.error(t(f"Could not open the data. {type(error).__name__}: {error}"))
    st.stop()

players = data["players"]

# empty box that is always there, so the page does not jump after a message
message_box = st.empty()
if "flash" in st.session_state:
    st.session_state.pop("done", None)
    message_box.warning(t(st.session_state.pop("flash")))
elif "done" in st.session_state:
    message_box.success(t(st.session_state.pop("done")))

if DEMO:
    names = list(players)
    if st.session_state.get("demo_user") not in names:
        st.session_state.demo_user = "Ant" if "Ant" in names else names[0]
    chosen = st.selectbox(
        t("Demo account"), names, key="demo_user",
        help=t("Sample data and no time rules. Real data is not changed."))
    start_session(data, chosen)
elif not any(p["role"] == "teacher" for p in players.values()):
    teacher_setup(WEB)
    st.stop()

SECRET = "" if DEMO else session_secret(WEB)
if (not DEMO and not st.session_state.get("user")
        and not st.session_state.get("logged_out")):
    found = accounts.session_from_token(
        players, SECRET, st.context.cookies.get(COOKIE))
    if found:  # a reload on a device that stays logged in
        start_session(data, found, remember=False)

user = st.session_state.get("user")
if user and not accounts.session_ok(players, user, st.session_state.stamp):
    end_session()
    user = None
    message_box.warning(t("Please log in again."))
if st.session_state.pop("clear_cookie", False):
    cookie_script("", 0)
if not user:
    login_screen(data, WEB)
    st.stop()
if st.session_state.pop("issue_cookie", False) and not DEMO:
    cookie_script(accounts.session_token(SECRET, user, players[user]),
                  accounts.SESSION_DAYS)

me = players[user]
if me["must_change"]:
    st.header(t("Choose your own PIN"))
    st.caption(t("An admin gave you a temporary PIN. Change it to continue."))
    pin_form(user, "forced")
    st.button(t("Log out"), on_click=end_session)
    st.stop()

page = screens.Page(STORE, DEMO, data, user)
role = {"teacher": "Teacher", "admin": "Student admin",
        "student": "Student"}[me["role"]]
alerts = sum(page.needs_my_answer(m) or page.my_challenge(m)
             for m in page.matches)
theme.hud(user, t(role) + (f" · {cls(me['class'])}" if me["class"] else ""),
          theme.pill(f"🔔 {alerts}", "ranked") if alerts else "")
with st.container(horizontal=True):
    st.button(t("🔄 Refresh"), help=t("See what other people just did."))
    if not DEMO:
        with st.popover(t("🔑 My PIN")):
            pin_form(user, "own")
        st.button(t("🚪 Log out"), on_click=end_session)

PAGES = {"🏠 Home": screens.home, "🎮 Play": screens.play,
         "📋 Matches": screens.matches, "🏆 Ranking": screens.ranking_page,
         "📍 Places": screens.places}
if page.admin:
    PAGES["🛠 Admin"] = lambda p: admin_screen.show(p.store, p.data, p.user)
    PAGES["📺 Live"] = live.show
if st.session_state.get("menu") not in PAGES:
    st.session_state.menu = "🏠 Home"
choice = st.segmented_control(t("Menu"), list(PAGES), key="menu", required=True,
                              format_func=t,
                              label_visibility="collapsed", width="stretch")
screens.shared_match(page)
PAGES[choice](page)
