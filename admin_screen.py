"""The Admin page: accounts, places, images, sports, weekends, history."""
from datetime import timedelta

import streamlit as st

import accounts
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
            yes, no = st.columns(2)
            if yes.button("Approve", key=f"approve{name}", type="primary"):
                do(store, accounts.approve, user, name)
            if no.button("Reject", key=f"reject{name}"):
                do(store, accounts.reject, user, name)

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
    with st.form("sport", clear_on_submit=True):
        name = st.text_input("Sport name", placeholder="Petanque (doubles)",
                             max_chars=30)
        size = st.number_input("Players per team", 1, 11, 2)
        draw = st.checkbox("A match can end in a draw")
        if st.form_submit_button("Add sport"):
            do(store, sm.add_sport, user, name, int(size), draw)
    st.caption("Then add this sport to a place in 'Places'.")
    if data["sports"]:
        name = st.selectbox("Added sports", list(data["sports"]))
        if st.button("Remove sport"):
            do(store, sm.remove_sport, user, name)


def weekends_part(store, data, user):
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
             "Weekends": weekends_part, "History": history_part}
    part = st.pills("Manage", list(parts), default="Accounts", required=True,
                    key="admin_part")
    parts[part](store, data, user)
