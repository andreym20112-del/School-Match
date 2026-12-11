"""The Admin page: accounts, places, images, sports, weekends, history."""
from datetime import date, timedelta

import streamlit as st

import accounts
import stats
import school_match as sm
import theme
from common import do, nice_day, show_place

PHOTO_TYPES = ["jpg", "jpeg", "png", "webp"]


def quick_photo(store, user, place):
    """Change a picture from the Places tab."""
    with st.expander("Change picture (admin)"):
        # a new key after saving empties the upload box
        key = f"quick{place['id']}{place['photo']}"
        upload = st.file_uploader("Choose or take a photo", type=PHOTO_TYPES,
                                  key=key)
        st.caption("No faces of students in the photo.")
        if upload and st.button("Save picture", key=f"save{key}",
                                type="primary"):
            do(store, sm.set_photo, user, place["id"], upload.getvalue(),
               done="Picture saved.")
        if place["photo"] and st.button("Remove picture", key=f"del{key}"):
            do(store, sm.remove_photo, user, place["id"])


def accounts_part(store, data, user):
    players = data["players"]
    waiting = [n for n, p in players.items() if p["status"] == "pending"]
    st.subheader(f"Waiting for approval ({len(waiting)})")
    st.caption("Approve only if you know this student and the class is right.")
    for name in waiting:
        with st.container(border=True):
            st.text(f"{name}  {players[name]['class']}")
            teacher = players[user]["role"] == "teacher"
            yes, boss, no = st.columns(3) if teacher else (
                *st.columns(2), None)
            if yes.button("Approve", key=f"approve{name}", type="primary"):
                do(store, accounts.approve, user, name)
            if teacher and boss.button("Approve + project admin",
                                       key=f"boss{name}",
                                       help="Can add sports, places, pictures "
                                            "and change matches."):
                do(store, accounts.approve, user, name, True,
                   done=f"{name} is now a project admin.")
            if no.button("Reject", key=f"reject{name}"):
                do(store, accounts.reject, user, name)

    team = [n for n, p in players.items() if p["role"] == "admin"]
    if players[user]["role"] == "teacher":
        st.subheader(f"Project admins ({len(team)})")
        st.caption("Students who can add sports, places and pictures and "
                   "change matches. To add one: approve with 'Approve + "
                   "project admin', or choose the account below and press "
                   "'Make student admin'.")
        if team:
            st.write(", ".join(team))
    st.subheader("Accounts")
    st.dataframe([{"Nickname": n, "Class": p["class"] or "-", "Role": p["role"],
                   "Status": p["status"]} for n, p in players.items()],
                 hide_index=True)
    others = [n for n, p in players.items() if p["status"] != "pending"
              and accounts.can_manage(players, user, n)]
    if not others:
        st.caption("No other account for you to manage yet.")
        return
    name = st.selectbox("Account to manage", others)
    account = players[name]
    level, room = account["class"].split("/")
    with st.form(f"class{name}"):
        level = st.selectbox("Level", sm.LEVELS, sm.LEVELS.index(level))
        room = st.selectbox("Room", sm.ROOMS, sm.ROOMS.index(int(room)))
        if st.form_submit_button("Save class"):
            do(store, accounts.change_class, user, name, level, room)
    with st.form(f"pin{name}", clear_on_submit=True):
        temporary = st.text_input("Temporary PIN (6 or more)", type="password",
                                  max_chars=accounts.MAX_PIN)
        if st.form_submit_button("Reset PIN"):
            do(store, accounts.reset_pin, user, name, temporary,
               done=f"Tell {name} the temporary PIN.")
    blocked = account["status"] == "blocked"
    if st.button("Unblock account" if blocked else "Block account"):
        do(store, accounts.set_blocked, user, name, not blocked)
    if players[user]["role"] == "teacher" and not blocked:
        admin = account["role"] == "admin"
        if st.button("Remove admin role" if admin else "Make student admin"):
            do(store, accounts.set_role, user, name,
               "student" if admin else "admin")


def places_part(store, data, user):
    places = data["places"]
    st.subheader("Add or change a place")
    st.caption("One place holds one match at a time. For two courts, add two "
               "places.")
    by_id = {p["id"]: p for p in places}
    number = st.selectbox(
        "Place to edit", [0] + list(by_id),
        format_func=lambda n: by_id[n]["name"] if n else "+ New place")
    old = by_id.get(number, {"name": "", "sports": [], "note": "",
                             "active": True, "photo": None})
    if number:
        show_place(old, True)
    with st.form(f"place{number}{old['photo']}", clear_on_submit=not number):
        name = st.text_input("Place name", old["name"], max_chars=30)
        sports = st.multiselect(
            "Sports played here", list(sm.SPORTS),
            [s for s in old["sports"] if s in sm.SPORTS])
        note = st.text_area("Note (where it is)", old["note"], max_chars=200)
        upload = st.file_uploader(
            "Picture (optional, no faces of students)", type=PHOTO_TYPES)
        active = True
        if number:
            active = st.checkbox("Available for new matches", old["active"])
        if st.form_submit_button("Save place", type="primary"):
            photo = upload.getvalue() if upload else None
            if number:
                do(store, sm.update_place, user, number, name, sports, note,
                   active, photo)
            else:
                do(store, sm.add_place, user, name, sports, note, photo)


def images_part(store, data, user):
    st.subheader("Pictures of the app")
    st.caption("Wide pictures work best. The edges are cut to fit: banners "
               "1600×400, sport covers 960×540. Place photos are in 'Places'. "
               "Use your own pictures, with no faces of students unless the "
               "school and families agree.")
    slots = sm.image_slots(data)
    key = st.selectbox(
        "Picture space", list(slots),
        format_func=lambda k: ("✅ " if sm.image_path(data, k) else "⬜ ")
        + slots[k])
    theme.banner(data, key, slots[key].split(": ", 1)[1], "Preview", "📷")
    upload = st.file_uploader("Choose a picture", type=PHOTO_TYPES,
                              key=f"image{key}{data['images'].get(key)}")
    if upload and st.button("Save picture", type="primary", key="save_image"):
        do(store, sm.set_image, user, key, upload.getvalue(),
           done="Picture saved.")
    if key in data["images"] and st.button("Remove picture", key="del_image"):
        do(store, sm.remove_image, user, key)


def sports_part(store, data, user):
    st.subheader("Add a sport")
    by_id = {p["id"]: p["name"] for p in data["places"]}
    with st.form("sport", clear_on_submit=True):
        name = st.text_input("Sport name", placeholder="Petanque (doubles)",
                             max_chars=30)
        size = st.number_input("Players per team", 1, 11, 2)
        draw = st.checkbox("A match can end in a draw")
        online = st.checkbox("Online game (no place needed, any hour)")
        where = st.multiselect("Played in these places (not for online games)",
                               list(by_id), format_func=by_id.get)
        cover = st.file_uploader("Cover picture (optional)", type=PHOTO_TYPES)
        if st.form_submit_button("Add sport", type="primary"):
            do(store, sm.add_sport, user, name, int(size), draw,
               [] if online else where, cover.getvalue() if cover else None,
               online,
               done="Sport added." if online or where else
               "Sport added. Now add it to a place so students can play it.")
    st.caption("A sport in a place needs the place in 'Places'. An online "
               "game needs no place.")
    wanted = stats.compute(data)["suggestions"]
    if wanted:
        st.subheader("Sports students asked for")
        st.dataframe([{"Sport": n, "Votes": c} for n, c in wanted],
                     hide_index=True)
    st.subheader("Hide or remove a sport")
    st.caption("Hide a sport to stop new matches. Old matches, ranks and "
               "statistics stay, and you can show it again. A sport you "
               "added with no matches can also be deleted for good.")
    name = st.selectbox(
        "Sport", list(sm.SPORTS), key="manage_sport",
        format_func=lambda s: ("🙈 " if s in sm.HIDDEN else "👁 ") + s
        + (" 🌐" if sm.is_online(s) else ""))
    hidden = name in sm.HIDDEN
    first, second = st.columns(2)
    if first.button("Show sport" if hidden else "Hide sport",
                    key="hide_sport", type="primary"):
        do(store, sm.set_sport_hidden, user, name, not hidden,
           done="Sport shown." if hidden else "Sport hidden.")
    if sm.can_delete_sport(data, name) and second.button(
            "Delete for good", key="del_sport"):
        do(store, sm.remove_sport, user, name, done="Sport deleted.")


def matches_part(store, data, user):
    st.subheader("Change or cancel a match")
    st.caption("Only open matches. Players keep their spot.")
    now = sm.now_in_thailand()
    places = {p["id"]: p for p in data["places"]}
    open_matches = sorted(
        (m for m in data["matches"] if m["status"] == "open"
         and m["day"] >= str(now.date())), key=sm.start_of)
    if not open_matches:
        st.info("No open matches.")
        return
    by_id = {m["id"]: m for m in open_matches}
    number = st.selectbox(
        "Match", list(by_id), format_func=lambda n: (
            f"#{n} {by_id[n]['sport']} · {by_id[n]['day']} "
            f"{by_id[n]['time']} · "
            f"{', '.join(by_id[n]['A'] + by_id[n]['B'])}"))
    match = by_id[number]
    day = st.date_input("Day", date.fromisoformat(match["day"]),
                        min_value=now.date(),
                        max_value=now.date() + timedelta(sm.MAX_DAYS_AHEAD),
                        key=f"evday{number}")
    options = [sm.CUSTOM] + sm.slots_for(day, data["open_days"])
    slot = st.selectbox("Time", options, key=f"evslot{number}",
                        index=options.index(match["slot"])
                        if match["slot"] in options else 0,
                        format_func=sm.slot_label)
    time = end = None
    if slot == sm.CUSTOM:
        first, last = st.columns(2)
        a, b = sm.window_of(match) if match["slot"] == sm.CUSTOM else (
            "16:00", "17:00")
        time = first.text_input("Start (HH:MM)", a, key=f"evfrom{number}")
        end = last.text_input("End (HH:MM)", b, key=f"evto{number}")
    online = sm.is_online(match["sport"])
    fits = [p["id"] for p in data["places"] if p["active"]
            and match["sport"] in p["sports"]] + [None]
    if online:
        st.caption("Online game: no place.")
        place = None
    else:
        place = st.selectbox("Place", fits, key=f"evplace{number}",
                             index=fits.index(match["place_id"])
                             if match["place_id"] in fits else 0,
                             format_func=lambda n: sm.PLACE_LATER if n is None
                             else places[n]["name"])
    save, cancel = st.columns(2)
    if save.button("Save changes", type="primary", key=f"evsave{number}"):
        do(store, sm.update_event, user, number, day, slot, place,
           time=time, end=end, done="Match updated.")
    if cancel.button("Cancel match", key=f"evcancel{number}"):
        do(store, sm.cancel_event, user, number, done="Match cancelled.")


def weekends_part(store, data, user):
    if not sm.WEEKENDS_NEED_OPEN:
        st.info("Saturdays and Sundays are always open. To require opening "
                "each day, set WEEKENDS_NEED_OPEN = True in school_match.py.")
        return
    st.subheader("Open a weekend day")
    today = sm.now_in_thailand().date()
    saturday = today + timedelta(days=(5 - today.weekday()) % 7)
    day = st.date_input("Saturday or Sunday", saturday, min_value=today,
                        key="open_day")
    if st.button("Open this day"):
        do(store, sm.open_day, user, day)
    coming = [d for d in data["open_days"] if d >= str(today)]
    if coming:
        day = st.selectbox("Open days", coming, format_func=nice_day)
        st.caption("Closing a day cancels its matches that are still open.")
        if st.button("Close this day"):
            do(store, sm.close_day, user, day)


def number(value, unit=""):
    return "–" if value is None else f"{value}{unit}"


def statistics_part(store, data, user):
    st.subheader("Project statistics")
    st.caption("Numbers for the report. Times are known only for matches "
               "made since this version.")
    s = stats.compute(data)
    a, b, c = st.columns(3)
    a.metric("Students", s["students"])
    b.metric("Played at least once", s["players"])
    c.metric("Came back (2+ days)", s["returning"])
    a, b, c = st.columns(3)
    a.metric("Matches", s["matches"])
    b.metric("Teams got full", number(s["fill_rate"], "%"),
             help="Of matches whose time already passed.")
    c.metric("Never filled", s["never"])

    st.markdown("**Did the app help find partners?**")
    a, b, c = st.columns(3)
    a.metric("Median wait for a 1st rival",
             number(s["to_first"]["median"], " min"),
             help=f"{s['to_first']['n']} matches")
    b.metric("Median wait until full", number(s["to_full"]["median"], " min"),
             help=f"{s['to_full']['n']} matches")
    c.metric("Median minutes played", number(s["length"]["median"]),
             help=f"{s['length']['n']} matches with minutes")
    a, b, c = st.columns(3)
    a.metric("Different-class matches", number(s["cross_class_rate"], "%"),
             help="Share of full matches with students of 2+ classes.")
    b.metric("Different-level matches", number(s["cross_level_rate"], "%"))
    c.metric("New pairs who played together", s["new_pairs"],
             help=f"Average classmates met per player: "
                  f"{number(s['friends_avg'])}")

    a, b, c = st.columns(3)
    a.metric("Online matches", s["online"])
    b.metric("Outside school hours", s["outside"],
             help="Online, weekend, before or after lessons.")
    c.metric("Share outside school hours", number(s["outside_rate"], "%"))

    st.markdown(f"**Student answers ({s['answers']})**")
    if s["answers"]:
        a, b = st.columns(2)
        a.caption("Did you know the other players before?")
        a.bar_chart(s["knew"], horizontal=True)
        b.caption("Would you have played without the app?")
        b.bar_chart(s["would"], horizontal=True)
        st.caption(f"{number(s['would_not_rate'], '%')} would NOT have "
                   f"played without the app; {number(s['knew_none_rate'], '%')}"
                   " knew no one.")
    else:
        st.caption("No answers yet. Students see the questions after a "
                   "confirmed match.")

    st.markdown("**When and what**")
    for title, rows in (("Matches per sport", s["by_sport"]),
                        ("Matches per free time", s["by_slot"]),
                        ("Matches per weekday", s["by_day"]),
                        ("Matches per week", s["by_week"])):
        if rows:
            st.caption(title)
            st.bar_chart(rows)

    st.markdown("**Files for the report (CSV, open in Excel)**")
    hide = st.checkbox("Hide nicknames (P001, P002...)", True,
                       help="Recommended for any document you share.")
    left, mid, right = st.columns(3)
    left.download_button("Matches", stats.matches_csv(data, hide),
                         "matches.csv", "text/csv", width="stretch")
    mid.download_button("Answers", stats.feedback_csv(data, hide),
                        "answers.csv", "text/csv", width="stretch")
    right.download_button("Players", stats.players_csv(data, hide),
                          "players.csv", "text/csv", width="stretch")


def history_part(store, data, user):
    st.subheader("Latest changes")
    try:
        rows = store.history()
    except OSError as error:
        st.warning(f"Could not read the history. {error}")
        return
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.caption("Nothing yet.")


def show(store, data, user):
    parts = {"Accounts": accounts_part, "Places": places_part,
             "Images": images_part, "Sports": sports_part,
             "Matches": matches_part, "Statistics": statistics_part,
             "Weekends": weekends_part, "History": history_part}
    if not sm.WEEKENDS_NEED_OPEN:
        del parts["Weekends"]
    part = st.pills("Manage", list(parts), default="Accounts", required=True,
                    key="admin_part")
    parts[part](store, data, user)
