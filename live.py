"""The Live page: a screen to show at the open house.

Only admins can open it (it shows nicknames). It reloads itself every 30
seconds. Press F11 in the browser for full screen.
"""
import streamlit as st

from i18n import t
import ranking
import school_match as sm
import screens
import theme
from common import app_url


def qr_picture(url):
    try:
        import segno  # small package from requirements.txt
    except ImportError:
        return f"<div class='sm-muted'>{url}</div>"
    source = segno.make(url, error="m").svg_data_uri(scale=7, border=2)
    return (f"<img src='{source}' style='width:190px;border-radius:12px;"
            "background:white;padding:6px'>")


@st.fragment(run_every=30)
def board(store, demo, user):
    data = store.load()
    page = screens.Page(store, demo, data, user)
    today = str(page.now.date())
    students = [p for p in page.players.values()
                if p["role"] != "teacher" and p["status"] == "active"]
    today_matches = [m for m in page.by_time if m["day"] == today
                     and m["status"] != "cancelled"]
    played = [m for m in page.matches if m["status"] == "confirmed"]

    left, right = st.columns([3, 1], vertical_alignment="center")
    with left:
        st.html("<div style='font-size:2.2rem;font-weight:800'>"
                "Join the school league</div>"
                "<div class='sm-muted' style='font-size:1.1rem'>"
                "Scan the code, ask for an account and find someone to "
                "play with.</div>")
    with right:
        st.html(qr_picture(app_url()))

    a, b, c, d = st.columns(4)
    a.metric(t("Students in the app"), len(students))
    b.metric(t("Matches played"), len(played))
    c.metric(t("Matches today"), len(today_matches))
    d.metric(t("Players needed now"), sum(
        2 * sm.SPORTS[m["sport"]][0] - len(m["A"]) - len(m["B"])
        for m in page.by_time if page.current(m) and not sm.is_full(m)))

    st.subheader(t("Next matches"))
    coming = [m for m in page.by_time if page.current(m)][:4]
    if not coming:
        st.info(t("No match planned yet. Be the first!"))
    for pair in (coming[i:i + 2] for i in range(0, len(coming), 2)):
        for column, m in zip(st.columns(2), pair):
            place = next((p["name"] for p in page.places
                          if p["id"] == m["place_id"]), m["place"])
            with column, st.container(border=True):
                st.html(theme.match_html(data, m, page.records, page.changes,
                                         user, page.now.date(), place))

    busiest = sorted({m["sport"] for m in played if m["mode"] == "ranked"},
                     key=lambda s: -sum(m["sport"] == s for m in played))[:2]
    for sport in busiest:
        rows = [r for r in ranking.leaderboard(page.players, page.records,
                                               sport) if r["ranked"]][:3]
        if rows:
            st.subheader(t(f"{theme.style(sport)[0]} {t(sport)}: top players"))
            theme.podium([(theme.badge(r), r["player"], ranking.label(r))
                          for r in rows])
    st.caption(t(f"Updated {page.now:%H:%M:%S}"))


def show(page):
    board(page.store, page.demo, page.user)
