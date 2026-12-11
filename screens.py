"""The pages: Home, Play, Matches, Ranking and Places."""
from datetime import datetime, time as clock_time, timedelta
from html import escape as safe

import streamlit as st

from urllib.parse import quote

from i18n import cls, t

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


def slot_text(slot):
    """Name of a free time with its hours, in the language of the person."""
    if slot == sm.CUSTOM:
        return t("Any time (you choose the hours)")
    start, end, levels = sm.SLOTS[slot]
    return f"{t(slot)} {start}-{end} ({t(levels[0])}–{t(levels[-1])})"


def go(page, **choices):
    """Used by buttons to open another page."""
    st.session_state.menu = page
    st.session_state.update(choices)


def score_inputs(key):
    left, right = st.columns(2)
    a = left.number_input(t("Score Team A"), 0, 200, key=f"{key}a")
    b = right.number_input(t("Score Team B"), 0, 200, key=f"{key}b")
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
        if mine and m.get("link") and m["status"] in ("open", "waiting"):
            if m["link"].lower().startswith(("http://", "https://")):
                st.link_button(t("🌐 Open the game"), m["link"],
                               key=f"game{key}")
            else:
                st.caption(t("Game code or link:"))
                st.code(m["link"], language=None)
        if m["status"] == "open":
            open_buttons(page, m, key, mine)
        elif m["status"] == "waiting":
            st.caption(t(f"{m['reported_by']} sent the score."))
            if page.needs_my_answer(m):
                yes, no = st.columns(2)
                if yes.button(t("✅ Confirm"), key=f"yes{key}", type="primary",
                              width="stretch"):
                    do(page.store, sm.answer, m["id"], user, True,
                       done="Result confirmed.")
                if no.button(t("❌ Disagree"), key=f"no{key}", width="stretch"):
                    do(page.store, sm.answer, m["id"], user, False,
                       done="Sent to the teacher.")
            if page.teacher:
                with st.expander(t("Teacher decision")):
                    teacher_decision(page, m, key)
        elif m["status"] == "confirmed" and m["id"] in page.unanswered:
            feedback_form(page, m, key)
        elif m["status"] == "disputed":
            st.caption(t("The teacher must decide this result."))
            if page.teacher:
                teacher_decision(page, m, key)


def feedback_form(page, m, key):
    """Two quick questions for the school project."""
    with st.expander(t("📝 2 quick questions for our school project")):
        knew = st.pills(t("Did you know the other players before this match?"),
                        sm.KNEW, key=f"knew{key}")
        would = st.pills(t("Would you have played today without this app?"),
                         sm.WOULD, key=f"would{key}")
        if st.button(t("Send answers"), key=f"fb{key}", type="primary",
                     disabled=not (knew and would)):
            do(page.store, sm.give_feedback, m["id"], page.user, knew, would,
               done="Thank you! Your answers help our project.")


def teacher_decision(page, m, key):
    a, b = score_inputs(f"dec{key}")
    ok, cancel = st.columns(2)
    if ok.button(t("Save decision"), key=f"ok{key}", width="stretch"):
        do(page.store, sm.resolve, m["id"], page.user, a, b)
    if cancel.button(t("Cancel match"), key=f"cancel{key}", width="stretch"):
        do(page.store, sm.resolve, m["id"], page.user)


def open_buttons(page, m, key, mine):
    db, user = page.store, page.user
    if page.my_challenge(m):
        yes, no = st.columns(2)
        if yes.button(t("⚔ Accept duel"), key=f"acc{key}", type="primary",
                      width="stretch"):
            do(db, sm.join, m["id"], user, demo=page.demo,
               done="Duel accepted!")
        if no.button(t("Decline"), key=f"dec_{key}", width="stretch"):
            do(db, sm.decline, m["id"], user, done="Challenge declined.")
        return
    can_join = (not mine and not page.teacher and not m["invited"]
                and page.current(m) and not sm.is_full(m)
                and sm.can_use(sm.level_of(page.players, user), m["slot"]))
    if can_join and m["mode"] == "ranked":
        if st.button(t("★ Join ranked match"), key=f"join{key}", type="primary",
                     width="stretch"):
            do(db, sm.join, m["id"], user, demo=page.demo,
               done="You are in. Teams are balanced automatically.")
    elif can_join:
        size = sm.SPORTS[m["sport"]][0]
        for col, team in zip(st.columns(2), ("A", "B")):
            if len(m[team]) < size and col.button(
                    t(f"Join team {team}"), key=f"join{team}{key}",
                    width="stretch"):
                do(db, sm.join, m["id"], user, team, demo=page.demo,
                   done="You are in.")
    if not sm.is_full(m) and page.late(m):
        st.caption(t("This match did not get enough players."))
    if mine:
        if page.stuck(m):
            with st.expander(t("📝 Send the score"), expanded=True):
                a, b = score_inputs(f"res{key}")
                minutes = st.number_input(
                    t("Minutes you played (optional, helps our school project)"),
                    1, 300, value=None, key=f"min{key}")
                if st.button(t("Send score"), key=f"send{key}", type="primary"):
                    do(db, sm.report, m["id"], user, a, b, demo=page.demo,
                       minutes=minutes,
                       done="Score sent. The other team must confirm.")
        else:
            st.caption(t("The score opens when the teams are full and the "
                       "match has started."))
        if (not sm.is_full(m) and not m["invited"] and page.current(m)):
            share_buttons(page, m, key)
        mine_made = sm.creator_of(m) == user
        alone = len(m["A"]) + len(m["B"]) <= 1
        if mine_made and st.button(
                t("🗑 Delete this match" if alone else "🗑 Cancel this match"),
                key=f"cancel{key}", type="primary" if alone else "secondary"):
            do(db, sm.cancel_own, m["id"], user, demo=page.demo,
               done="Match deleted." if alone else "Match cancelled.")
        if not (mine_made and alone) and st.button(t("Leave match"),
                                                   key=f"leave{key}"):
            do(db, sm.leave, m["id"], user, demo=page.demo,
               done="You left the match.")
    if page.teacher and page.stuck(m):
        with st.expander(t("Teacher decision (no score sent)")):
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
    text = t(text)
    st.link_button(t("📤 Invite friends on LINE"),
                   "https://line.me/R/msg/text/?" + quote(text),
                   key=f"line{key}")
    with st.expander(t("Copy the message")):
        st.code(text, language=None)


def shared_match(page):
    """A friend sent a link like ?match=12: show that match first."""
    number = st.query_params.get("match", "")
    if not number.isdigit():
        return
    m = next((m for m in page.matches if m["id"] == int(number)), None)
    with st.container(border=True):
        if m:
            st.markdown(t("**📤 A friend shared this match with you**"))
            card(page, m, "shared")
        else:
            st.warning(t("That match does not exist any more."))
        if st.button(t("✖ Close"), key="close_shared"):
            del st.query_params["match"]
            st.rerun()


def cards(page, matches, key, empty, limit=20):
    if not matches:
        st.info(t(empty))
    for m in matches[:limit]:
        card(page, m, key)
    if len(matches) > limit:
        st.caption(t(f"Showing {limit} of {len(matches)} matches."))


def sport_pills(key, label="Sport"):
    return st.pills(t(label), sm.active_sports(), key=key, required=True,
                    default=sm.active_sports()[0],
                    format_func=lambda s: f"{theme.style(s)[0]} {t(s)}")


# ---------- Home ----------

def home(page):
    theme.banner(page.data, "banner:home", f"Ready to play, {page.user}?",
                 "Join a match, win and climb the ranks.", "🔥", page.admin,
                 "#8a2f4f")
    for day in (page.data["open_days"] if sm.WEEKENDS_NEED_OPEN else []):
        if day >= str(page.now.date()):
            st.success(t(f"📣 School is open for matches on {nice_day(day)}."))
    if page.admin and not page.teacher:
        with st.expander(t("🛠 You are a project admin: what you can do")):
            st.markdown("\n".join(t(line) for line in (
                "Open **🛠 Admin** in the menu above.",
                "- **Sports**: add a new sport, choose where it is played and "
                "add a cover picture.",
                "- **Places**: add a place, change its picture or note.",
                "- **Matches**: move or cancel an open match.",
                "- **Statistics**: numbers and CSV files for the report.",
                "- **Images**: banners and sport covers.",
                "- **Accounts**: approve new students, reset their PIN.")))
    waiting = [n for n, p in page.players.items() if p["status"] == "pending"
               and accounts.can_manage(page.players, page.user, n)]
    if waiting:
        st.button(t(f"👤 {len(waiting)} new account(s) to check"), type="primary",
                  on_click=go, args=("🛠 Admin",), width="stretch")
    if page.teacher:
        todo = [m for m in page.by_time if m["status"] == "disputed"
                or m["status"] == "waiting" or page.stuck(m)]
        st.subheader(t("Matches that may need you"))
        cards(page, todo, "todo", "Nothing to decide.")
        return
    challenges = [m for m in page.by_time if page.my_challenge(m)]
    if challenges:
        st.subheader(t("⚔ You have been challenged"))
        cards(page, challenges, "duel", "")
    confirm = [m for m in page.by_time if page.needs_my_answer(m)]
    if confirm:
        st.subheader(t("✅ Confirm these results"))
        cards(page, confirm, "confirm", "")
    if page.unanswered:
        st.subheader(t("📝 Help our school project"))
        st.caption(t("Two quick questions about a match you played."))
        ask = [m for m in page.by_time if m["id"] in page.unanswered]
        cards(page, ask[-2:], "ask", "")
    if not page.teacher:
        st.button(t("➕ Create a match"), on_click=go, args=("🎮 Play",),
                  kwargs={"play_mode": "Friendly"}, type="primary",
                  width="stretch", key="home_create")
        quick, friendly = st.columns(2)
        quick.button(t("★ Play ranked"), on_click=go, args=("🎮 Play",),
                     kwargs={"play_mode": "Ranked"}, width="stretch")
        friendly.button(t("🤝 Play friendly"), on_click=go, args=("🎮 Play",),
                        kwargs={"play_mode": "Friendly"}, width="stretch")

    st.subheader(t("My ranks"))
    played = [s for s in sm.SPORTS if (s, page.user) in page.records]
    if played:
        st.html("<div class='sm-grid'>" + "".join(theme.rank_card(
            page.data, s, page.records[(s, page.user)]) for s in played)
            + "</div>")
    else:
        st.info(t(f"No rank yet. Play {ranking.PLACEMENT} ranked matches of one "
                "sport to get your first rank."))
    others = [s for s in sm.active_sports() if s not in played]
    if others:
        with st.expander(t("Other sports")):
            st.html("<div class='sm-grid'>" + "".join(theme.rank_card(
                page.data, s, ranking.new_record()) for s in others)
                + "</div>")

    st.subheader(t("My next matches"))
    mine = [m for m in page.by_time if page.current(m)
            and sm.team_of(m, page.user)]
    cards(page, mine, "next", "You have no match planned.", 5)
    level = sm.level_of(page.players, page.user)
    around = [m for m in page.by_time if page.current(m) and not m["invited"]
              and not sm.is_full(m) and not sm.team_of(m, page.user)
              and sm.can_use(level, m["slot"])]
    st.subheader(t("Open matches for you"))
    cards(page, around, "around", "No open match now. Start one in Play.", 4)


# ---------- Play ----------

def play(page):
    theme.banner(page.data, "banner:play", "Find your match",
                 "Ranked, friendly or a duel.", "🎮", page.admin, "#2f4fa8")
    if page.teacher:
        st.info(t("The teacher account does not play. Students create matches."))
        return
    st.markdown(t("**Create a match in 3 steps:** 1 sport · 2 when · 3 press "
                  "the ➕ button at the bottom."))
    sport = sport_pills("play_sport")
    suggest_box(page)
    icon, colour = theme.style(sport)
    size = sm.SPORTS[sport][0]
    theme.banner(page.data, f"sport:{sport}", sport,
                 f"{size} against {size}", icon, page.admin, colour)
    modes = ["Ranked", "Friendly"] + (["Duel"] if size == 1 else [])
    if st.session_state.get("play_mode") not in modes:
        st.session_state.play_mode = "Ranked"
    choice = st.segmented_control(t("Mode"), modes, key="play_mode",
                                  format_func=t,
                                  required=True, width="stretch")
    st.caption({
        "Ranked": "Your rank goes up or down. Teams are balanced for you.",
        "Friendly": "Just for fun. No rank change. Choose your team.",
        "Duel": "Challenge one student.",
    }[choice])

    online = sm.is_online(sport)
    left, right = st.columns(2)
    today = page.now.date()
    day = left.date_input(t("Day"), today, min_value=today,
                          max_value=today + timedelta(days=sm.MAX_DAYS_AHEAD))
    level = sm.level_of(page.players, page.user)
    presets = [s for s in sm.slots_for(day, page.data["open_days"], page.demo)
               if sm.can_use(level, s)
               and sm.slot_is_open(day, s, page.now, page.demo)]
    choices = (["Right now"] if day == today else []) + [sm.CUSTOM]
    if presets:
        choices.append("School free times")
    how = st.segmented_control(
        t("When"), choices, key=f"play_when{day == today}",
        format_func=lambda s: t("Any hour you choose" if s == sm.CUSTOM
                                else s),
        required=True, default=choices[0], width="stretch")
    if how == "Right now":
        first, last = sm.rest_of_day(page.now, online)
        if last <= first or (not online and first < sm.CUSTOM_HOURS[0]):
            st.warning(t("It is too late or too early to play in a place now. "
                         "Choose another day, or an online game."))
            return
        when = (sm.CUSTOM, first, last)
        st.caption(t("⚡ Starts now. Others can join for the next hour."))
    elif how == sm.CUSTOM:
        start_default = default_start(page.now, day, online)
        start = right.time_input(t("Start"), start_default,
                                 key=f"start{day}{online}", step=900)
        length = st.select_slider(
            t("How long"), sm.DURATIONS, value=60, key="play_length",
            format_func=lambda m: f"{m} min")
        first = datetime.combine(day, start)
        last = first + timedelta(minutes=length)
        if last.date() != first.date():
            st.warning(t("A match must end before midnight. Start earlier or "
                         "play for less time."))
            return
        when = (sm.CUSTOM, first.strftime("%H:%M"), last.strftime("%H:%M"))
        st.caption(t(f"🕒 {when[1]} to {when[2]}")
                   + ("" if online else t(
                       f" · places are used between {sm.CUSTOM_HOURS[0]} and "
                       f"{sm.CUSTOM_HOURS[1]}")))
    else:
        slot = right.selectbox(t("Free time"), presets, format_func=slot_text)
        when = (slot,) + sm.window(slot)
    link = ""
    if online:
        link = st.text_input(
            t("Game link or room code (optional, only your team sees it)"),
            max_chars=200, key="play_link",
            placeholder="https://lichess.org/…")
    if choice == "Duel":
        duel(page, sport, day, when, link)
    elif choice == "Ranked":
        ranked(page, sport, day, when, link)
    else:
        friendly(page, sport, day, when, link)


def default_start(now, day, online):
    """A start time that is ready to use: in 15 minutes today, else 16:00."""
    if day == now.date():
        soon = now + timedelta(minutes=15)
        soon += timedelta(minutes=-soon.minute % 15)
        latest = 23 * 60 + 30 if online else 21 * 60
        minutes = min(soon.hour * 60 + soon.minute, latest)
        return clock_time(minutes // 60, minutes % 60)
    return clock_time(16, 0)


def suggest_box(page):
    with st.expander(t("💡 Missing a sport? Tell us")):
        with st.form("suggest", clear_on_submit=True):
            text = st.text_input(t("Sport you would like to play"), max_chars=30)
            if st.form_submit_button(t("Send suggestion")):
                do(page.store, sm.suggest_sport, page.user, text,
                   done="Thanks! The project team will see it.")


def ranked(page, sport, day, when, link=""):
    slot, time, end = when
    found = sm.lobby(page.data, page.user, sport, day, slot, "ranked",
                     page.now, page.demo, time)
    if found:
        st.markdown(t("**A match is waiting for you**"))
        card(page, found, "lobby")
        if st.button(t("★ Join this ranked match"), type="primary",
                     width="stretch", key="ranked_join"):
            do(page.store, sm.join, found["id"], page.user, demo=page.demo,
               done="You are in. Teams are balanced automatically.")
    else:
        st.caption(t("Nobody is waiting at this time. Create the match and "
                     "others can join it."))
    free = [] if sm.is_online(sport) else sm.free_places(
        page.data, sport, day, slot, time, end)
    place = free[0]["id"] if free else None
    if not sm.is_online(sport):
        st.caption(t(f"📍 Place: {free[0]['name']}") if free
                   else t("📍 Place to be agreed with your team"))
    if st.button(t("➕ Create a new ranked match"),
                 type="secondary" if found else "primary", width="stretch",
                 key="ranked_create"):
        do(page.store, sm.create_match, page.user, sport, day, slot, place,
           demo=page.demo, mode="ranked", time=time, end=end, link=link,
           done="Match created. Others can join it now.")


def choose_place(page, sport, day, when):
    """The place id, or None when no place is needed or it is agreed later."""
    if sm.is_online(sport):
        st.caption(t("🌐 Online game: no place needed."))
        return None
    slot, time, end = when
    free = {p["id"]: p for p in sm.free_places(page.data, sport, day, slot,
                                               time, end)}
    options = list(free) + [None]
    number = st.selectbox(
        t("Place"), options, index=0,
        format_func=lambda n: t(sm.PLACE_LATER) if n is None
        else t(free[n]["name"]))
    if number is not None:
        show_place(free[number], page.admin)
    else:
        st.caption(t("You and your team will agree on the place in the chat."))
    return number


def friendly(page, sport, day, when, link=""):
    slot, time, end = when
    waiting = [m for m in page.by_time if page.current(m) and not m["invited"]
               and m["mode"] == "friendly" and m["sport"] == sport
               and m["day"] == str(day) and sm.same_time(m, slot, time)
               and not sm.is_full(m) and not sm.team_of(m, page.user)]
    if waiting:
        st.markdown(t("**Join one of these**"))
        cards(page, waiting, "friendly", "")
    st.markdown(t("**Or create your own**"))
    number = choose_place(page, sport, day, when)
    if st.button(t("➕ Create friendly match"), type="primary",
                 width="stretch"):
        do(page.store, sm.create_match, page.user, sport, day, slot, number,
           demo=page.demo, mode="friendly", time=time, end=end, link=link,
           done="Match created. You are in Team A.")


def duel(page, sport, day, when, link=""):
    slot, time, end = when
    rivals = [n for n, p in page.players.items() if n != page.user
              and p["status"] == "active" and p["role"] != "teacher"
              and sm.can_use(sm.level_of(page.players, n), slot)]
    if not rivals:
        st.info(t("No student can play at this time yet."))
        return

    def describe(name):
        row = ranking.record(page.records, sport, name)
        return (f"{name} · {cls(page.players[name]['class'])} · "
                f"{ranking.label(row)}")

    rival = st.selectbox(t("Opponent"), rivals, format_func=describe)
    kind = st.segmented_control(t("Duel type"), ["Ranked", "Friendly"],
                                format_func=t,
                                default="Ranked", required=True,
                                key="duel_kind")
    number = choose_place(page, sport, day, when)
    if st.button(t("⚔ Send challenge"), type="primary", width="stretch"):
        do(page.store, sm.challenge, page.user, rival, sport, day, slot, number,
           kind.lower(), demo=page.demo, time=time, end=end, link=link,
           done=f"Challenge sent to {rival}.")


# ---------- Matches ----------

def matches(page):
    theme.banner(page.data, "banner:matches", "Matches",
                 "Your games and the school's games.", "📋", page.admin,
                 "#1d6b5f")
    if not page.teacher:
        st.button(t("➕ Create a match"), on_click=go, args=("🎮 Play",),
                  kwargs={"play_mode": "Friendly"}, type="primary",
                  width="stretch", key="matches_create")
    views = ["All"] if page.teacher else ["Mine", "All"]
    view = st.segmented_control(t("Show"), views, default=views[0],
                                format_func=t,
                                required=True, key="match_view")
    sport = st.selectbox(t("Sport"), ["All sports"] + list(sm.SPORTS),
                         format_func=t)
    shown = [m for m in reversed(page.by_time)
             if sport in ("All sports", m["sport"])
             and (view == "All" or sm.team_of(m, page.user)
                  or m["invited"] == page.user)]
    now_tab, past_tab = st.tabs([t("Open"), t("Finished")])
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
    view = st.segmented_control(t("Table"), ["Players", "Classes", "By level"],
                                format_func=t,
                                default="Players", required=True,
                                key="rank_view")
    if view == "Classes":
        rows = ranking.class_board(page.players, page.records, sport)
        st.caption(t("Average rating of ranked players. A class needs "
                   f"{ranking.CLASS_PLAYERS} of them."))
        if not rows:
            st.info(t("No ranked players yet."))
            return
        top = [r for r in rows if r["ranked"]][:3]
        if top:
            theme.podium([(theme.badge(dict(r, games=ranking.PLACEMENT)),
                           cls(r["group"]), t(f"{r['rating']} rating")) for r in top])
        st.html("".join(theme.row_html(
            r["number"] or "–", "", cls(r["group"]),
            safe(t(f"{r['players']} ranked player(s)")
                 + ("" if r["ranked"] else t(" · needs more"))),
            r["rating"], t("average"),
            r["group"] == page.me["class"]) for r in rows))
        return
    level = None
    if view == "By level":
        level = st.pills(t("Level"), sm.LEVELS, default="M3", required=True,
                         format_func=t,
                         key="rank_level")
    rows = ranking.leaderboard(page.players, page.records, sport, level)
    if not rows:
        st.info(t("No ranked matches yet. Be the first!"))
        return
    top = [r for r in rows if r["ranked"]][:3]
    if top:
        theme.podium([(theme.badge(r), r["player"], ranking.label(r))
                      for r in top])
    st.html("".join(theme.row_html(
        r["number"] or "–", theme.badge(r, True),
        r["player"] + (t(" (you)") if r["player"] == page.user else ""),
        f"{safe(cls(r['group']))} · {ranking.label(r)} · "
        + t(f"{r['wins']}W {r['losses']}L {r['draws']}D"),
        r["rating"] if r["ranked"] else "–", t("rating"),
        r["player"] == page.user) for r in rows[:50]))
    with st.expander(t("How do ranks work?")):
        st.write(
            t(f"Everybody starts at {ranking.START}. Winning adds rating and "
            "losing takes it away. Beating a stronger team gives more. The "
            f"first {ranking.PLACEMENT} matches decide your first rank. "
            "Bronze from 700, Silver 1000, Gold 1300, Platinum 1600, "
            f"Diamond 1900. The same players count at most {sm.WEEKLY_LIMIT} "
            "ranked matches per sport in 7 days."))


# ---------- Places ----------

def places(page):
    theme.banner(page.data, "banner:places", "Places",
                 "Where we play.", "📍", page.admin, "#5b3a96")
    shown = [p for p in page.places if p["active"]]
    if not shown:
        st.info(t("No places yet."))
    columns = st.columns(2)
    for number, p in enumerate(shown):
        with columns[number % 2], st.container(border=True,
                                               key=f"cardplace{p['id']}"):
            show_place(p, page.admin)
            st.subheader(t(p["name"]))
            st.html("".join(theme.pill(f"{theme.style(s)[0]} {t(s)}")
                            for s in p["sports"]))
            if p["note"]:
                st.text(p["note"])
            if page.admin:
                admin_screen.quick_photo(page.store, page.user, p)
