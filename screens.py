"""The pages: Home, Play, Matches, Ranking and Places."""
from datetime import timedelta
from html import escape as safe

import streamlit as st

from urllib.parse import quote

import accounts
import admin_screen
import ranking
import school_match as sm
import theme
from common import do, match_link, nice_day, show_place


class Page:
    """Everything a page needs about the data and the person using it."""

    def __init__(self, store, demo, data, user):
        self.store, self.demo, self.data, self.user = store, demo, data, user
        self.players, self.matches = data["players"], data["matches"]
        self.places = data["places"]
        self.me = self.players[user]
        self.teacher = self.me["role"] == "teacher"
        self.admin = self.me["role"] in ("admin", "teacher")
        self.now = sm.now_in_thailand()
        self.records, self.changes = ranking.compute(self.matches)
        self.by_time = sorted(self.matches, key=sm.start_of)
        self.unanswered = [] if self.teacher else [
            m["id"] for m in sm.needs_feedback(data, user)]

    def late(self, match):
        return not self.demo and sm.too_late(match, self.now)

    def current(self, match):
        """Open and still possible to play."""
        return (match["status"] == "open"
                and match["day"] >= str(self.now.date())
                and (sm.is_full(match) or not self.late(match)))

    def needs_my_answer(self, match):
        mine = sm.team_of(match, self.user)
        return (match["status"] == "waiting" and mine is not None
                and mine != sm.team_of(match, match["reported_by"]))

    def my_challenge(self, match):
        return (match["invited"] == self.user and not match["B"]
                and self.current(match))

    def stuck(self, match):
        """Full, started, and nobody sent a score."""
        return (match["status"] == "open" and sm.is_full(match)
                and (self.demo or self.now >= sm.start_of(match)))


def go(page, **choices):
    """Used by buttons to open another page."""
    st.session_state.menu = page
    st.session_state.update(choices)


def score_inputs(key):
    left, right = st.columns(2)
    a = left.number_input("Score Team A", 0, 200, key=f"{key}a")
    b = right.number_input("Score Team B", 0, 200, key=f"{key}b")
    return int(a), int(b)


def card(page, m, where_key):
    """One match with its buttons. where_key keeps buttons different."""
    key = f"{where_key}{m['id']}"
    user = page.user
    place = next((p for p in page.places if p["id"] == m["place_id"]), None)
    where = place["name"] if place else m["place"]
    mine = sm.team_of(m, user)
    with st.container(border=True, key=f"card{key}"):
        st.html(theme.match_html(page.data, m, page.records, page.changes,
                                 user, page.now.date(), where))
        if m["status"] == "open":
            open_buttons(page, m, key, mine)
        elif m["status"] == "waiting":
            st.caption(f"{m['reported_by']} sent the score.")
            if page.needs_my_answer(m):
                yes, no = st.columns(2)
                if yes.button("✅ Confirm", key=f"yes{key}", type="primary",
                              width="stretch"):
                    do(page.store, sm.answer, m["id"], user, True,
                       done="Result confirmed.")
                if no.button("❌ Disagree", key=f"no{key}", width="stretch"):
                    do(page.store, sm.answer, m["id"], user, False,
                       done="Sent to the teacher.")
            if page.teacher:
                with st.expander("Teacher decision"):
                    teacher_decision(page, m, key)
        elif m["status"] == "confirmed" and m["id"] in page.unanswered:
            feedback_form(page, m, key)
        elif m["status"] == "disputed":
            st.caption("The teacher must decide this result.")
            if page.teacher:
                teacher_decision(page, m, key)


def feedback_form(page, m, key):
    """Two quick questions for the school project."""
    with st.expander("📝 2 quick questions for our school project"):
        knew = st.pills("Did you know the other players before this match?",
                        sm.KNEW, key=f"knew{key}")
        would = st.pills("Would you have played today without this app?",
                         sm.WOULD, key=f"would{key}")
        if st.button("Send answers", key=f"fb{key}", type="primary",
                     disabled=not (knew and would)):
            do(page.store, sm.give_feedback, m["id"], page.user, knew, would,
               done="Thank you! Your answers help our project.")


def teacher_decision(page, m, key):
    a, b = score_inputs(f"dec{key}")
    ok, cancel = st.columns(2)
    if ok.button("Save decision", key=f"ok{key}", width="stretch"):
        do(page.store, sm.resolve, m["id"], page.user, a, b)
    if cancel.button("Cancel match", key=f"cancel{key}", width="stretch"):
        do(page.store, sm.resolve, m["id"], page.user)


def open_buttons(page, m, key, mine):
    db, user = page.store, page.user
    if page.my_challenge(m):
        yes, no = st.columns(2)
        if yes.button("⚔ Accept duel", key=f"acc{key}", type="primary",
                      width="stretch"):
            do(db, sm.join, m["id"], user, demo=page.demo,
               done="Duel accepted!")
        if no.button("Decline", key=f"dec_{key}", width="stretch"):
            do(db, sm.decline, m["id"], user, done="Challenge declined.")
        return
    can_join = (not mine and not page.teacher and not m["invited"]
                and page.current(m) and not sm.is_full(m)
                and sm.can_use(sm.level_of(page.players, user), m["slot"]))
    if can_join and m["mode"] == "ranked":
        if st.button("★ Join ranked match", key=f"join{key}", type="primary",
                     width="stretch"):
            do(db, sm.join, m["id"], user, demo=page.demo,
               done="You are in. Teams are balanced automatically.")
    elif can_join:
        size = sm.SPORTS[m["sport"]][0]
        for col, team in zip(st.columns(2), ("A", "B")):
            if len(m[team]) < size and col.button(
                    f"Join team {team}", key=f"join{team}{key}",
                    width="stretch"):
                do(db, sm.join, m["id"], user, team, demo=page.demo,
                   done="You are in.")
    if not sm.is_full(m) and page.late(m):
        st.caption("This match did not get enough players.")
    if mine:
        if page.stuck(m):
            with st.expander("📝 Send the score", expanded=True):
                a, b = score_inputs(f"res{key}")
                minutes = st.number_input(
                    "Minutes you played (optional, helps our school project)",
                    1, 300, value=None, key=f"min{key}")
                if st.button("Send score", key=f"send{key}", type="primary"):
                    do(db, sm.report, m["id"], user, a, b, demo=page.demo,
                       minutes=minutes,
                       done="Score sent. The other team must confirm.")
        else:
            st.caption("The score opens when the teams are full and the "
                       "match has started.")
        if (not sm.is_full(m) and not m["invited"] and page.current(m)):
            share_buttons(page, m, key)
        if st.button("Leave match", key=f"leave{key}"):
            do(db, sm.leave, m["id"], user, demo=page.demo,
               done="You left the match.")
    if page.teacher and page.stuck(m):
        with st.expander("Teacher decision (no score sent)"):
            teacher_decision(page, m, key)


def share_buttons(page, m, key):
    """Invite friends: a LINE message with a link that opens this match."""
    place = next((p["name"] for p in page.places
                  if p["id"] == m["place_id"]), m["place"])
    size = sm.SPORTS[m["sport"]][0]
    missing = 2 * size - len(m["A"]) - len(m["B"])
    text = (f"{theme.style(m['sport'])[0]} {m['sport']} · "
            f"{nice_day(m['day'])} {m['time']} · {place}\n"
            f"We need {missing} more player(s). Join here:\n"
            f"{match_link(m['id'])}")
    st.link_button("📤 Invite friends on LINE",
                   "https://line.me/R/msg/text/?" + quote(text),
                   key=f"line{key}")
    with st.expander("Copy the message"):
        st.code(text, language=None)


def shared_match(page):
    """A friend sent a link like ?match=12: show that match first."""
    number = st.query_params.get("match", "")
    if not number.isdigit():
        return
    m = next((m for m in page.matches if m["id"] == int(number)), None)
    with st.container(border=True):
        if m:
            st.markdown("**📤 A friend shared this match with you**")
            card(page, m, "shared")
        else:
            st.warning("That match does not exist any more.")
        if st.button("✖ Close", key="close_shared"):
            del st.query_params["match"]
            st.rerun()


def cards(page, matches, key, empty, limit=20):
    if not matches:
        st.info(empty)
    for m in matches[:limit]:
        card(page, m, key)
    if len(matches) > limit:
        st.caption(f"Showing {limit} of {len(matches)} matches.")


def sport_pills(key, label="Sport"):
    return st.pills(label, list(sm.SPORTS), key=key, required=True,
                    default=list(sm.SPORTS)[0],
                    format_func=lambda s: f"{theme.style(s)[0]} {s}")


# ---------- Home ----------

def home(page):
    theme.banner(page.data, "banner:home", f"Ready to play, {page.user}?",
                 "Join a match, win and climb the ranks.", "🔥", page.admin,
                 "#8a2f4f")
    for day in (page.data["open_days"] if sm.WEEKENDS_NEED_OPEN else []):
        if day >= str(page.now.date()):
            st.success(f"📣 School is open for matches on {nice_day(day)}.")
    if page.admin and not page.teacher:
        with st.expander("🛠 You are a project admin: what you can do"):
            st.markdown(
                "Open **🛠 Admin** in the menu above.\n"
                "- **Sports**: add a new sport, choose where it is played and "
                "add a cover picture.\n"
                "- **Places**: add a place, change its picture or note.\n"
                "- **Matches**: move or cancel an open match.\n"
                "- **Statistics**: numbers and CSV files for the report.\n"
                "- **Images**: banners and sport covers.\n"
                "- **Accounts**: approve new students, reset their PIN.")
    waiting = [n for n, p in page.players.items() if p["status"] == "pending"
               and accounts.can_manage(page.players, page.user, n)]
    if waiting:
        st.button(f"👤 {len(waiting)} new account(s) to check", type="primary",
                  on_click=go, args=("🛠 Admin",), width="stretch")
    if page.teacher:
        todo = [m for m in page.by_time if m["status"] == "disputed"
                or m["status"] == "waiting" or page.stuck(m)]
        st.subheader("Matches that may need you")
        cards(page, todo, "todo", "Nothing to decide.")
        return
    challenges = [m for m in page.by_time if page.my_challenge(m)]
    if challenges:
        st.subheader("⚔ You have been challenged")
        cards(page, challenges, "duel", "")
    confirm = [m for m in page.by_time if page.needs_my_answer(m)]
    if confirm:
        st.subheader("✅ Confirm these results")
        cards(page, confirm, "confirm", "")
    if page.unanswered:
        st.subheader("📝 Help our school project")
        st.caption("Two quick questions about a match you played.")
        ask = [m for m in page.by_time if m["id"] in page.unanswered]
        cards(page, ask[-2:], "ask", "")
    quick, friendly = st.columns(2)
    quick.button("★ Play ranked", on_click=go, args=("🎮 Play",),
                 kwargs={"play_mode": "Ranked"}, type="primary",
                 width="stretch")
    friendly.button("🤝 Play friendly", on_click=go, args=("🎮 Play",),
                    kwargs={"play_mode": "Friendly"}, width="stretch")

    st.subheader("My ranks")
    played = [s for s in sm.SPORTS if (s, page.user) in page.records]
    if played:
        st.html("<div class='sm-grid'>" + "".join(theme.rank_card(
            page.data, s, page.records[(s, page.user)]) for s in played)
            + "</div>")
    else:
        st.info(f"No rank yet. Play {ranking.PLACEMENT} ranked matches of one "
                "sport to get your first rank.")
    others = [s for s in sm.SPORTS if s not in played]
    if others:
        with st.expander("Other sports"):
            st.html("<div class='sm-grid'>" + "".join(theme.rank_card(
                page.data, s, ranking.new_record()) for s in others)
                + "</div>")

    st.subheader("My next matches")
    mine = [m for m in page.by_time if page.current(m)
            and sm.team_of(m, page.user)]
    cards(page, mine, "next", "You have no match planned.", 5)
    level = sm.level_of(page.players, page.user)
    around = [m for m in page.by_time if page.current(m) and not m["invited"]
              and not sm.is_full(m) and not sm.team_of(m, page.user)
              and sm.can_use(level, m["slot"])]
    st.subheader("Open matches for you")
    cards(page, around, "around", "No open match now. Start one in Play.", 4)


# ---------- Play ----------

def play(page):
    theme.banner(page.data, "banner:play", "Find your match",
                 "Ranked, friendly or a duel.", "🎮", page.admin, "#2f4fa8")
    if page.teacher:
        st.info("The teacher account does not play. Students create matches.")
        return
    sport = sport_pills("play_sport")
    suggest_box(page)
    icon, colour = theme.style(sport)
    size = sm.SPORTS[sport][0]
    theme.banner(page.data, f"sport:{sport}", sport,
                 f"{size} against {size}", icon, page.admin, colour)
    modes = ["Ranked", "Friendly"] + (["Duel"] if size == 1 else [])
    if st.session_state.get("play_mode") not in modes:
        st.session_state.play_mode = "Ranked"
    choice = st.segmented_control("Mode", modes, key="play_mode",
                                  required=True, width="stretch")
    st.caption({
        "Ranked": "Your rank goes up or down. Teams are balanced for you.",
        "Friendly": "Just for fun. No rank change. Choose your team.",
        "Duel": "Challenge one student.",
    }[choice])

    left, right = st.columns(2)
    today = page.now.date()
    day = left.date_input("Day", today, min_value=today,
                          max_value=today + timedelta(days=sm.MAX_DAYS_AHEAD))
    level = sm.level_of(page.players, page.user)
    slots = [s for s in sm.slots_for(day, page.data["open_days"], page.demo)
             if sm.can_use(level, s)
             and sm.slot_is_open(day, s, page.now, page.demo)]
    if not slots:
        st.info("No free time left on this day. Choose another day.")
        return
    slot = right.selectbox("Free time", slots, format_func=sm.slot_label)
    if choice == "Duel":
        duel(page, sport, day, slot)
    elif choice == "Ranked":
        ranked(page, sport, day, slot)
    else:
        friendly(page, sport, day, slot)


def suggest_box(page):
    with st.expander("💡 Missing a sport? Tell us"):
        with st.form("suggest", clear_on_submit=True):
            text = st.text_input("Sport you would like to play", max_chars=30)
            if st.form_submit_button("Send suggestion"):
                do(page.store, sm.suggest_sport, page.user, text,
                   done="Thanks! The project team will see it.")


def ranked(page, sport, day, slot):
    found = sm.lobby(page.data, page.user, sport, day, slot, "ranked",
                     page.now, page.demo)
    if found:
        st.markdown("**A match is waiting for you**")
        card(page, found, "lobby")
        label = "★ Find match (join this one)"
    else:
        label = "★ Find match (open a new lobby)"
        st.caption("Nobody is waiting at this time. You will open a lobby and "
                   "others can join it.")
    if st.button(label, type="primary", width="stretch"):
        do(page.store, sm.find_match, page.user, sport, day, slot, "ranked",
           demo=page.demo, done=lambda r: (
               "Lobby opened. Wait for players." if r[1]
               else "Match found! Look in Matches."))


def choose_place(page, sport, day, slot):
    free = {p["id"]: p for p in sm.free_places(page.data, sport, day, slot)}
    if not free:
        st.info("No free place for this sport at this time.")
        return None
    number = st.selectbox("Place", list(free),
                          format_func=lambda n: free[n]["name"])
    show_place(free[number], page.admin)
    return number


def friendly(page, sport, day, slot):
    waiting = [m for m in page.by_time if page.current(m) and not m["invited"]
               and m["mode"] == "friendly" and m["sport"] == sport
               and m["day"] == str(day) and m["slot"] == slot
               and not sm.is_full(m) and not sm.team_of(m, page.user)]
    if waiting:
        st.markdown("**Join one of these**")
        cards(page, waiting, "friendly", "")
    st.markdown("**Or create your own**")
    number = choose_place(page, sport, day, slot)
    if number and st.button("Create friendly match", type="primary",
                            width="stretch"):
        do(page.store, sm.create_match, page.user, sport, day, slot, number,
           demo=page.demo, mode="friendly",
           done="Match created. You are in Team A.")


def duel(page, sport, day, slot):
    rivals = [n for n, p in page.players.items() if n != page.user
              and p["status"] == "active" and p["role"] != "teacher"
              and sm.can_use(sm.level_of(page.players, n), slot)]
    if not rivals:
        st.info("No student can play at this time yet.")
        return

    def describe(name):
        row = ranking.record(page.records, sport, name)
        return f"{name} · {page.players[name]['class']} · {ranking.label(row)}"

    rival = st.selectbox("Opponent", rivals, format_func=describe)
    kind = st.segmented_control("Duel type", ["Ranked", "Friendly"],
                                default="Ranked", required=True,
                                key="duel_kind")
    number = choose_place(page, sport, day, slot)
    if number and st.button("⚔ Send challenge", type="primary",
                            width="stretch"):
        do(page.store, sm.challenge, page.user, rival, sport, day, slot, number,
           kind.lower(), demo=page.demo, done=f"Challenge sent to {rival}.")


# ---------- Matches ----------

def matches(page):
    theme.banner(page.data, "banner:matches", "Matches",
                 "Your games and the school's games.", "📋", page.admin,
                 "#1d6b5f")
    views = ["All"] if page.teacher else ["Mine", "All"]
    view = st.segmented_control("Show", views, default=views[0],
                                required=True, key="match_view")
    sport = st.selectbox("Sport", ["All sports"] + list(sm.SPORTS))
    shown = [m for m in reversed(page.by_time)
             if sport in ("All sports", m["sport"])
             and (view == "All" or sm.team_of(m, page.user)
                  or m["invited"] == page.user)]
    now_tab, past_tab = st.tabs(["Open", "Finished"])
    with now_tab:
        live = [m for m in reversed(shown)
                if m["status"] in ("waiting", "disputed") or page.current(m)
                or page.stuck(m)]
        live.sort(key=lambda m: not page.needs_my_answer(m))
        cards(page, live, "live", "No open matches here.")
    with past_tab:
        done = [m for m in shown if m["status"] in ("confirmed", "cancelled")]
        cards(page, done, "past", "No finished matches yet.")


# ---------- Ranking ----------

def ranking_page(page):
    theme.banner(page.data, "banner:ranking", "Ranking",
                 "Who rules each sport?", "🏆", page.admin, "#8a6a12")
    sport = sport_pills("rank_sport")
    view = st.segmented_control("Table", ["Players", "Classes", "By level"],
                                default="Players", required=True,
                                key="rank_view")
    if view == "Classes":
        rows = ranking.class_board(page.players, page.records, sport)
        st.caption("Average rating of ranked players. A class needs "
                   f"{ranking.CLASS_PLAYERS} of them.")
        if not rows:
            st.info("No ranked players yet.")
            return
        top = [r for r in rows if r["ranked"]][:3]
        if top:
            theme.podium([(theme.badge(dict(r, games=ranking.PLACEMENT)),
                           r["group"], f"{r['rating']} rating") for r in top])
        st.html("".join(theme.row_html(
            r["number"] or "–", "", r["group"],
            safe(f"{r['players']} ranked player(s)"
                 + ("" if r["ranked"] else " · needs more")),
            r["rating"], "average",
            r["group"] == page.me["class"]) for r in rows))
        return
    level = None
    if view == "By level":
        level = st.pills("Level", sm.LEVELS, default="M3", required=True,
                         key="rank_level")
    rows = ranking.leaderboard(page.players, page.records, sport, level)
    if not rows:
        st.info("No ranked matches yet. Be the first!")
        return
    top = [r for r in rows if r["ranked"]][:3]
    if top:
        theme.podium([(theme.badge(r), r["player"], ranking.label(r))
                      for r in top])
    st.html("".join(theme.row_html(
        r["number"] or "–", theme.badge(r, True),
        r["player"] + (" (you)" if r["player"] == page.user else ""),
        f"{safe(r['group'])} · {ranking.label(r)} · {r['wins']}W "
        f"{r['losses']}L {r['draws']}D",
        r["rating"] if r["ranked"] else "–", "rating",
        r["player"] == page.user) for r in rows[:50]))
    with st.expander("How do ranks work?"):
        st.write(
            f"Everybody starts at {ranking.START}. Winning adds rating and "
            "losing takes it away. Beating a stronger team gives more. The "
            f"first {ranking.PLACEMENT} matches decide your first rank. "
            "Bronze from 700, Silver 1000, Gold 1300, Platinum 1600, "
            f"Diamond 1900. The same players count at most {sm.WEEKLY_LIMIT} "
            "ranked matches per sport in 7 days.")


# ---------- Places ----------

def places(page):
    theme.banner(page.data, "banner:places", "Places",
                 "Where we play.", "📍", page.admin, "#5b3a96")
    shown = [p for p in page.places if p["active"]]
    if not shown:
        st.info("No places yet.")
    columns = st.columns(2)
    for number, p in enumerate(shown):
        with columns[number % 2], st.container(border=True,
                                               key=f"cardplace{p['id']}"):
            show_place(p, page.admin)
            st.subheader(p["name"])
            st.html("".join(theme.pill(f"{theme.style(s)[0]} {s}")
                            for s in p["sports"]))
            if p["note"]:
                st.text(p["note"])
            if page.admin:
                admin_screen.quick_photo(page.store, page.user, p)
