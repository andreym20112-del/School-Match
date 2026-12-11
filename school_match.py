"""Rules of matches, places, sports and pictures.

Plain Python: lists, dictionaries and functions. Ranks are in ranking.py and saving is in storage.py.
"""
from io import BytesIO
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from uuid import uuid4

from PIL import Image, ImageOps  # installed together with Streamlit

import ranking

PHOTO_DIR = Path(__file__).with_name("photos")
# In the web version the app puts Firebase here: pictures are saved there too,
# because the files of a web server can disappear at any time.
photo_cloud = None

# sport: (players per team, can end in a draw)
DEFAULT_SPORTS = {
    "Football (5-a-side)": (5, True),  # only sport with draws
    "Badminton (doubles)": (2, False),
    "Basketball (3x3)": (3, False),
    "Volleyball": (6, False),
    "Sepak Takraw": (3, False),
    "Table Tennis (singles)": (1, False),
    "Chess (online)": (1, True),  # played online, no place needed
}
SPORTS = dict(DEFAULT_SPORTS)  # use_sports() adds the ones made by admins
ONLINE_DEFAULT = {"Chess (online)"}
ONLINE = set(ONLINE_DEFAULT)  # sports played online (no place, any hour)
HIDDEN = set()                # sports hidden from new matches (history stays)
# example places: (name, sport). Admins change them in the app.
DEFAULT_PLACES = [
    ("Football field (example)", "Football (5-a-side)"),
    ("Badminton court (example)", "Badminton (doubles)"),
    ("Basketball court (example)", "Basketball (3x3)"),
    ("Volleyball court (example)", "Volleyball"),
    ("Back court (example)", "Sepak Takraw"),
    ("Table tennis area (example)", "Table Tennis (singles)"),
]
MAX_PHOTO_MB = 15
LATE_MINUTES = 30  # a player can still join this long after the start (more in long slots)
WEEKLY_LIMIT = 2  # ranked matches per week that count for the same players
MODES = ["ranked", "friendly"]
MAX_OPEN = 5      # open matches one player can be in
MAX_DUELS = 3     # challenges waiting for an answer
# places in the app where an admin can put a picture: key, title, size
BANNERS = {"login": "Login screen", "home": "Home", "play": "Play",
           "matches": "Matches", "ranking": "Ranking", "places": "Places"}
BANNER_SIZE, COVER_SIZE = (1600, 400), (960, 540)
LEVELS = [f"M{n}" for n in range(1, 7)]  # M1 to M6
ROOMS = list(range(1, 12))  # rooms 1 to 11

JUNIOR = LEVELS[:3]  # M1 to M3
UPPER = LEVELS[3:]  # M4 to M6
# Free time: (start, end, levels that can join). EDIT THIS LIST to match your
# school. Keep the order from early to late. Names already used by saved
# matches must stay (you can change their times).
# Junior/Upper slots are lesson time of the school, so they stay limited.
# Everything outside lessons is open to every level.
SLOTS = {
    "Before school": ("06:30", "07:30", LEVELS),
    "Junior break": ("11:15", "12:10", JUNIOR),
    "Upper break": ("12:10", "13:05", UPPER),
    "Junior after period 7": ("14:55", "15:50", JUNIOR),
    "After class": ("15:50", "16:45", LEVELS),
    "Waiting time": ("16:45", "17:30", LEVELS),
    "Evening": ("17:30", "19:00", LEVELS),
    "Late evening": ("19:00", "21:00", LEVELS),
    "Weekend early": ("06:00", "09:00", LEVELS),
    "Weekend morning": ("09:00", "12:00", LEVELS),
    "Weekend noon": ("12:00", "13:00", LEVELS),
    "Weekend afternoon": ("13:00", "16:00", LEVELS),
    "Weekend evening": ("16:00", "21:00", LEVELS),
}
WEEKEND_SLOTS = [s for s in SLOTS if s.startswith("Weekend")]
# False: Saturday and Sunday are always open for matches.
# True: an admin must open each weekend day first (the old behaviour).
WEEKENDS_NEED_OPEN = False
MAX_DAYS_AHEAD = 30
# "Any time": the player chooses the start and the length of the match.
CUSTOM = "Any time"
CUSTOM_HOURS = ("06:00", "22:00")  # matches in a real place stay in this range
MAX_MINUTES = 240                  # longest match
DURATIONS = [30, 45, 60, 90, 120, 180]
PLACE_LATER = "Place to be agreed"
PLACE_ONLINE = "Online"
SCHOOL_HOURS = ("07:30", "15:50")  # Monday to Friday; the rest is "outside school"


def level_of(players, name):
    return players[name]["class"].split("/")[0]


def can_use(level, slot):
    return slot == CUSTOM or level in SLOTS[slot][2]


def levels_of(slot):
    return LEVELS if slot == CUSTOM else SLOTS[slot][2]


def slot_label(slot):
    if slot == CUSTOM:
        return "Any time (you choose the hours)"
    start, end, levels = SLOTS[slot]
    return f"{slot} {start}-{end} ({levels[0]} to {levels[-1]})"


def window(slot, time=None, end=None):
    """(start, end) of a free time. For "Any time" they are given."""
    if slot == CUSTOM:
        return (time, end)
    return SLOTS[slot][:2]


def window_of(match):
    return window(match["slot"], match.get("time"), match.get("end_time"))


def clock(text):
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def overlap(first, second):
    """Do two times (start, end) share some minutes?"""
    return first[0] < second[1] and second[0] < first[1]


def is_online(sport):
    return sport in ONLINE


def active_sports():
    return [s for s in SPORTS if s not in HIDDEN]


def custom_window(time, end, online):
    """Check the hours of an "Any time" match and return them as text."""
    try:
        start, finish = clock(str(time)[:5]), clock(str(end)[:5])
    except (ValueError, TypeError):
        raise ValueError("Choose a start time and a length.") from None
    if finish <= start:
        raise ValueError("The match must end after it starts. Online games "
                         "can not go past midnight.")
    if finish - start > MAX_MINUTES:
        raise ValueError(f"A match can last up to {MAX_MINUTES // 60} hours.")
    time, end = f"{start // 60:02d}:{start % 60:02d}", \
        f"{finish // 60:02d}:{finish % 60:02d}"
    if not online and (time < CUSTOM_HOURS[0] or end > CUSTOM_HOURS[1]):
        raise ValueError(f"Matches in a place are between {CUSTOM_HOURS[0]} "
                         f"and {CUSTOM_HOURS[1]}. Online games can be at any "
                         "hour.")
    return time, end


def clean_link(link):
    link = (link or "").strip()
    if len(link) > 200 or any(c.isspace() or c in "<>\"'`" for c in link):
        raise ValueError("The game link or code must be short, with no spaces.")
    return link


def busy(matches, player, day, slot, ignore=None, time=None, end=None):
    """Is the player already in another match at this time?"""
    mine = window(slot, time, end)
    return any(m["day"] == str(day) and overlap(window_of(m), mine)
               and m["status"] != "cancelled" and team_of(m, player)
               and m["id"] != ignore for m in matches)


def late_minutes(slot, time=None, end=None):
    """How long after the start a player can still join: 30 minutes, or half
    of the slot when it is longer than an hour."""
    start, finish = window(slot, time, end)
    return max(LATE_MINUTES, (clock(finish) - clock(start)) // 2)


def slot_is_open(day, slot, now, demo=False, time=None, end=None):
    """A slot can be used until a little after it starts."""
    if demo:
        return True
    start = datetime.fromisoformat(f"{day}T{window(slot, time, end)[0]}")
    return now <= start + timedelta(minutes=late_minutes(slot, time, end))


def same_time(match, slot, time=None):
    """Is this match at the same free time? "Any time" matches count as the
    same when they start within 30 minutes."""
    if match["slot"] != slot:
        return False
    return slot != CUSTOM or abs(clock(match["time"]) - clock(time)) <= 30


def rest_of_day(now, online):
    """(start, end) of a match that begins now and lasts up to 2 hours,
    but not past the last hour of the day."""
    start = now.replace(second=0, microsecond=0)
    limit = "23:59" if online else CUSTOM_HOURS[1]
    stop = min(start + timedelta(minutes=120),
               datetime.fromisoformat(f"{start.date()}T{limit}"))
    return start.strftime("%H:%M"), stop.strftime("%H:%M")


def now_in_thailand():
    return datetime.now(ZoneInfo("Asia/Bangkok")).replace(tzinfo=None)


def stamp_now(now=None):
    return (now or now_in_thailand()).isoformat(" ", "seconds")


def track_fill(match, now=None):
    """Remember when the first rival joined and when the teams got full.
    These times are used for the project statistics."""
    players = len(match["A"]) + len(match["B"])
    if players >= 2 and not match.get("first_join_at"):
        match["first_join_at"] = stamp_now(now)
    match["full_at"] = ((match.get("full_at") or stamp_now(now))
                        if is_full(match) else None)


def start_of(match):
    return datetime.fromisoformat(f"{match['day']}T{match['time']}")


def use_sports(extra, flags=None):
    """Make SPORTS hold the normal sports plus the ones in the database.
    flags: {sport: {"online": bool, "hidden": bool}}."""
    for name in list(SPORTS):
        if name not in DEFAULT_SPORTS and name not in extra:
            SPORTS.pop(name, None)
    for name, rules in extra.items():
        SPORTS[name] = tuple(rules)
    flags = flags or {}
    ONLINE.clear()
    ONLINE.update(ONLINE_DEFAULT
                  | {n for n, f in flags.items() if f.get("online")})
    HIDDEN.clear()
    HIDDEN.update(n for n, f in flags.items() if f.get("hidden"))


def apply_sports(data):
    use_sports(data["sports"], data.get("sport_flags"))


def default_places():
    return [{"id": number, "name": name, "sports": [sport], "note": "",
             "photo": None, "active": True}
            for number, (name, sport) in enumerate(DEFAULT_PLACES, start=1)]


def log(data, actor, action):
    """Remember who changed what. database.py saves these lines."""
    data.setdefault("new_log", []).append(
        (now_in_thailand().isoformat(" ", "seconds"), actor, action))


def class_name(level, room):
    if level not in LEVELS or room not in ROOMS:
        raise ValueError("Choose a level from M1 to M6 and a room from 1 to 11.")
    return f"{level}/{room}"


def find(matches, match_id):
    for match in matches:
        if match["id"] == match_id:
            return match
    raise ValueError("Match not found. It may have been removed.")


def team_of(match, player):
    for team in ("A", "B"):
        if player in match[team]:
            return team
    return None


def is_full(match):
    size = SPORTS[match["sport"]][0]
    return len(match["A"]) == size and len(match["B"]) == size


def is_weekend(day):
    return date.fromisoformat(str(day)).weekday() > 4


def slots_for(day, open_days, demo=False):
    """Free times of one day. A weekend needs an admin to open it."""
    if not is_weekend(day):
        return [s for s in SLOTS if s not in WEEKEND_SLOTS]
    if demo or not WEEKENDS_NEED_OPEN or str(day) in open_days:
        return list(WEEKEND_SLOTS)
    return []


def find_place(places, place_id):
    for place in places:
        if place["id"] == place_id:
            return place
    raise ValueError("Choose a place.")


def place_taken(matches, place_id, day, slot, ignore=None, time=None,
                end=None):
    """One place can hold only one match at a time."""
    mine = window(slot, time, end)
    return any(m.get("place_id") == place_id and m["day"] == str(day)
               and overlap(window_of(m), mine) and m["status"] != "cancelled"
               and m["id"] != ignore for m in matches)


def require_player(data, name):
    """Only active student accounts (also student admins) can play."""
    account = data["players"].get(name)
    if not account or account["status"] != "active":
        raise ValueError("This account cannot play now.")
    if account["role"] == "teacher":
        raise ValueError("The teacher account does not play.")


def require_admin(data, name):
    account = data["players"].get(name)
    if (not account or account["status"] != "active"
            or account["role"] not in ("admin", "teacher")):
        raise ValueError("Only an admin can do this.")


def require_teacher(data, name):
    account = data["players"].get(name)
    if (not account or account["status"] != "active"
            or account["role"] != "teacher"):
        raise ValueError("Only the teacher can do this.")


def too_late(match, now=None):
    limit = start_of(match) + timedelta(minutes=late_minutes(
        match["slot"], match["time"], match.get("end_time")))
    return (now or now_in_thailand()) > limit


def open_matches_of(matches, player, today):
    return [m for m in matches if m["status"] == "open" and team_of(m, player)
            and m["day"] >= str(today)]


def create_match(data, player, sport, day, slot, place_id, now=None,
                 demo=False, mode="friendly", invited=None, time=None,
                 end=None, link=None):
    """place_id None: no fixed place (the team agrees on it), or online."""
    require_player(data, player)
    players, matches = data["players"], data["matches"]
    now = now or now_in_thailand()
    if sport not in SPORTS:
        raise ValueError("Choose a sport.")
    if sport in HIDDEN:
        raise ValueError("This sport is not available now.")
    if mode not in MODES:
        raise ValueError("Choose ranked or friendly.")
    online = is_online(sport)
    if slot == CUSTOM:
        time, end = custom_window(time, end, online)
    else:
        if slot not in slots_for(day, data["open_days"], demo):
            raise ValueError("School is not open for matches at that time.")
        time, end = window(slot)
    if not can_use(level_of(players, player), slot):
        raise ValueError("This time is not for your level.")
    if online:
        place_id, place_name = None, PLACE_ONLINE
    elif place_id is None:
        place_name = PLACE_LATER
    else:
        place = find_place(data["places"], place_id)
        if not place["active"] or sport not in place["sports"]:
            raise ValueError("This place is not available for that sport.")
        if place_taken(matches, place_id, day, slot, time=time, end=end):
            raise ValueError("This place already has a match at that time.")
        place_name = place["name"]
    if busy(matches, player, str(day), slot, time=time, end=end):
        raise ValueError("You already have a match at this time.")
    if not demo and len(open_matches_of(matches, player, now.date())) >= MAX_OPEN:
        raise ValueError(f"Finish a match first: the limit is {MAX_OPEN}.")
    if not slot_is_open(day, slot, now, demo, time, end):
        raise ValueError("That time is already over. Choose a later time.")
    match = {"id": max([m["id"] for m in matches], default=0) + 1,
             "sport": sport, "day": str(day), "slot": slot, "time": time,
             "end_time": end, "link": clean_link(link) if online else "",
             "place": place_name, "place_id": place_id,
             "A": [player], "B": [], "status": "open", "result": None,
             "score": None, "reported_by": None, "scored": False,
             "mode": mode, "invited": invited, "seq": None,
             "created_by": player, "created_at": stamp_now(now),
             "first_join_at": None,
             "full_at": None, "reported_at": None, "minutes": None}
    matches.append(match)
    track_fill(match, now)
    return match


def balance(data, match):
    """Ranked: share the players so both teams have a similar strength.
    Strongest first, always to the weaker team that still has room."""
    records, _ = ranking.compute(data["matches"])

    def rating(player):
        return ranking.record(records, match["sport"], player)["rating"]

    size = SPORTS[match["sport"]][0]
    teams = {"A": [], "B": []}
    for player in sorted(match["A"] + match["B"],
                         key=lambda p: (-rating(p), p)):
        free = [t for t in ("A", "B") if len(teams[t]) < size]
        best = min(free, key=lambda t: (sum(map(rating, teams[t])),
                                        len(teams[t]), t))
        teams[best].append(player)
    match.update(teams)


def lobby(data, player, sport, day, slot, mode, now=None, demo=False,
          time=None):
    """The open match that suits this player best, or None.
    Ranked: the closest average rating. Friendly: the one nearest to full."""
    size = SPORTS[sport][0]
    found = [m for m in data["matches"]
             if m["status"] == "open" and m["sport"] == sport
             and m["mode"] == mode and not m["invited"]
             and m["day"] == str(day) and same_time(m, slot, time)
             and not is_full(m) and not team_of(m, player)
             and (demo or not too_late(m, now))]
    if not found:
        return None
    if mode == "friendly":
        return min(found, key=lambda m: (2 * size - len(m["A"]) - len(m["B"]),
                                         m["id"]))
    records, _ = ranking.compute(data["matches"])
    mine = ranking.record(records, sport, player)["rating"]

    def distance(m):
        values = [ranking.record(records, sport, p)["rating"]
                  for p in m["A"] + m["B"]]
        return abs(sum(values) / len(values) - mine), m["id"]

    return min(found, key=distance)


def free_places(data, sport, day, slot, time=None, end=None):
    return [p for p in data["places"] if p["active"] and sport in p["sports"]
            and not place_taken(data["matches"], p["id"], day, slot,
                                time=time, end=end)]


def find_match(data, player, sport, day, slot, mode, now=None, demo=False,
               time=None, end=None, link=None):
    """Join the best open match, or create one in the first free place
    (or with the place to be agreed, when all places are taken)."""
    match = lobby(data, player, sport, day, slot, mode, now, demo, time)
    if match:
        team = "A" if len(match["A"]) <= len(match["B"]) else "B"
        join(data, match["id"], player, team, now=now, demo=demo)
        return match, False
    if slot == CUSTOM:
        time, end = custom_window(time, end, is_online(sport))
    free = free_places(data, sport, day, slot, time, end)
    match = create_match(data, player, sport, day, slot,
                         free[0]["id"] if free else None, now=now,
                         demo=demo, mode=mode, time=time, end=end, link=link)
    return match, True


def challenge(data, player, opponent, sport, day, slot, place_id, mode,
              now=None, demo=False, time=None, end=None, link=None):
    """A duel: one player asks one other player. Only for 1 against 1."""
    require_player(data, player)
    require_player(data, opponent)
    if sport not in SPORTS or SPORTS[sport][0] != 1:
        raise ValueError("Duels are only for 1 against 1 sports.")
    if opponent == player:
        raise ValueError("Choose another student.")
    if not can_use(level_of(data["players"], opponent), slot):
        raise ValueError("This time is not for the level of your opponent.")
    if slot == CUSTOM:
        time, end = custom_window(time, end, is_online(sport))
    if busy(data["matches"], opponent, str(day), slot, time=time, end=end):
        raise ValueError("Your opponent already has a match at this time.")
    today = (now or now_in_thailand()).date()
    waiting = [m for m in data["matches"]
               if m["status"] == "open" and m["invited"] and not m["B"]
               and player in m["A"] and m["day"] >= str(today)]
    if not demo and len(waiting) >= MAX_DUELS:
        raise ValueError(f"You already have {MAX_DUELS} challenges waiting.")
    return create_match(data, player, sport, day, slot, place_id, now=now,
                        demo=demo, mode=mode, invited=opponent, time=time,
                        end=end, link=link)


def decline(data, match_id, player):
    require_player(data, player)
    match = find(data["matches"], match_id)
    if match["status"] != "open" or match["invited"] != player or match["B"]:
        raise ValueError("There is no challenge to decline.")
    match["status"] = "cancelled"


def drop_player(data, name):
    """Take a player out of every open match (used when blocking)."""
    for match in list(data["matches"]):
        if match["status"] != "open":
            continue
        team = team_of(match, name)
        if match["invited"] and (team or match["invited"] == name):
            match["status"] = "cancelled"
        elif team:
            match[team].remove(name)
            if not match["A"] and not match["B"]:
                data["matches"].remove(match)
            else:
                if match["mode"] == "ranked":
                    balance(data, match)
                track_fill(match)


# ---------- Project questions ----------

KNEW = ["No one", "Some of them", "Everyone"]
WOULD = ["Yes", "No", "Not sure"]
MAX_SUGGESTIONS = 5


def give_feedback(data, match_id, player, knew, would):
    """Two quick questions after a confirmed match, one answer per player."""
    require_player(data, player)
    match = find(data["matches"], match_id)
    if match["status"] != "confirmed" or not team_of(match, player):
        raise ValueError("You can answer after a confirmed match you played.")
    if knew not in KNEW or would not in WOULD:
        raise ValueError("Choose an answer for both questions.")
    rows = data.setdefault("feedback", [])
    if any(r["match_id"] == match_id and r["player"] == player for r in rows):
        raise ValueError("You already answered for this match.")
    rows.append({"match_id": match_id, "player": player, "knew": knew,
                 "would": would, "at": stamp_now()})


def needs_feedback(data, player):
    """Confirmed matches of this player without an answer yet."""
    done = {r["match_id"] for r in data.get("feedback", [])
            if r["player"] == player}
    return [m for m in data["matches"] if m["status"] == "confirmed"
            and team_of(m, player) and m["id"] not in done]


def suggest_sport(data, player, sport):
    require_player(data, player)
    sport = " ".join(sport.split())
    if not 2 <= len(sport) <= 30 or any(c in "*_[]<>#`:|~$\\" for c in sport):
        raise ValueError("Write the sport in 2 to 30 letters or numbers.")
    rows = data.setdefault("suggestions", [])
    if sum(r["by"] == player for r in rows) >= MAX_SUGGESTIONS:
        raise ValueError(f"You can suggest {MAX_SUGGESTIONS} sports.")
    if any(r["by"] == player and r["sport"].casefold() == sport.casefold()
           for r in rows):
        raise ValueError("You already suggested this sport.")
    rows.append({"at": stamp_now(), "by": player, "sport": sport})


# ---------- Admin actions ----------

def clean_name(name, existing):
    name = " ".join(name.split())
    if not 2 <= len(name) <= 30 or any(c in "*_[]<>#`:|~$\\" for c in name):
        raise ValueError("Use a name of 2 to 30 letters or numbers.")
    if name.lower() in [other.lower() for other in existing]:
        raise ValueError("That name already exists.")
    return name


def add_sport(data, actor, name, size, draw, place_ids=(), cover=None,
              online=False):
    """Add a sport. It can be put in places at once and get a cover picture.
    An online sport needs no place and can be played at any hour."""
    require_admin(data, actor)
    name = clean_name(name, list(DEFAULT_SPORTS) + list(data["sports"]))
    if not 1 <= size <= 11:
        raise ValueError("A team has 1 to 11 players.")
    data["sports"][name] = [int(size), bool(draw)]
    if online:
        data.setdefault("sport_flags", {})[name] = {"online": True,
                                                    "hidden": False}
    apply_sports(data)
    for place_id in place_ids:
        place = find_place(data["places"], place_id)
        if name not in place["sports"]:
            place["sports"].append(name)
    log(data, actor, f"added {'online ' if online else ''}sport {name}")
    if cover:
        set_image(data, actor, f"sport:{name}", cover)


def set_sport_hidden(data, actor, name, hidden):
    """Hide a sport (also the normal ones): nobody can start new matches,
    but old matches, ranks and statistics stay. Show it again any time."""
    require_admin(data, actor)
    if name not in SPORTS:
        raise ValueError("Sport not found.")
    if hidden and len([s for s in active_sports() if s != name]) < 1:
        raise ValueError("Keep at least one sport visible.")
    flags = data.setdefault("sport_flags", {})
    flags.setdefault(name, {"online": name in ONLINE_DEFAULT,
                            "hidden": False})["hidden"] = bool(hidden)
    apply_sports(data)
    log(data, actor, f"{'hid' if hidden else 'showed'} sport {name}")


def can_delete_sport(data, name):
    """Only a sport made by an admin, with no matches, is deleted for good."""
    return (name in data["sports"]
            and not any(m["sport"] == name for m in data["matches"]))


def remove_sport(data, actor, name):
    require_admin(data, actor)
    if name not in data["sports"]:
        raise ValueError("Normal sports can be hidden, not deleted.")
    if any(m["sport"] == name for m in data["matches"]):
        raise ValueError("This sport already has matches. Hide it instead.")
    del data["sports"][name]
    data.get("sport_flags", {}).pop(name, None)
    apply_sports(data)
    data["images"].pop(f"sport:{name}", None)
    for place in data["places"]:
        if name in place["sports"]:
            place["sports"].remove(name)
    log(data, actor, f"removed sport {name}")


def check_sports(sports):
    if not sports or any(s not in SPORTS for s in sports):
        raise ValueError("Choose at least one sport for the place.")
    return list(sports)


def add_place(data, actor, name, sports, note="", photo=None):
    require_admin(data, actor)
    places = data["places"]
    place = {"id": max([p["id"] for p in places], default=0) + 1,
             "name": clean_name(name, [p["name"] for p in places]),
             "sports": check_sports(sports), "note": note.strip()[:200],
             "photo": None, "active": True}
    places.append(place)
    log(data, actor, f"added place {place['name']}")
    if photo:
        set_photo(data, actor, place["id"], photo)
    return place


def update_place(data, actor, place_id, name, sports, note, active,
                 photo=None):
    require_admin(data, actor)
    place = find_place(data["places"], place_id)
    others = [p["name"] for p in data["places"] if p["id"] != place_id]
    name = clean_name(name, others)
    sports = check_sports(sports)
    if photo:
        set_photo(data, actor, place_id, photo)
    place.update(name=name, sports=sports, note=note.strip()[:200],
                 active=bool(active))
    log(data, actor, f"changed place {name}")


def save_picture(content, prefix, crop=None):
    """Check a picture, make it smaller and keep it in the photos folder."""
    if len(content) > MAX_PHOTO_MB * 1024 * 1024:
        raise ValueError(f"The picture must be under {MAX_PHOTO_MB} MB.")
    try:
        picture = Image.open(BytesIO(content),
                             formats=["JPEG", "PNG", "WEBP", "MPO"])
        picture = ImageOps.exif_transpose(picture).convert("RGB")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise ValueError("Use a JPG, PNG or WEBP picture.")
    if crop:  # cut the edges so every banner has the same shape
        picture = ImageOps.fit(picture, crop)
    else:
        picture.thumbnail((1200, 1200))
    PHOTO_DIR.mkdir(exist_ok=True)
    stamp = now_in_thailand().strftime("%Y%m%d%H%M%S%f")
    filename = f"{prefix}_{stamp}.jpg"
    for quality in (84, 70, 55):
        output = BytesIO()
        picture.save(output, "JPEG", quality=quality)
        if output.tell() < 900_000:  # fits in one Firebase document
            break
    else:
        raise ValueError("This picture is too detailed. Use a smaller one.")
    (PHOTO_DIR / filename).write_bytes(output.getvalue())
    if photo_cloud:
        photo_cloud.put(filename, output.getvalue())
    return filename


def local_picture(filename):
    """Path of a saved picture. In the web version, download it if needed."""
    if not filename:
        return None
    path = PHOTO_DIR / filename
    if not path.exists():
        if not photo_cloud:
            return None
        try:
            content = photo_cloud.get(filename)
        except OSError:
            return None
        if not content:
            return None
        PHOTO_DIR.mkdir(exist_ok=True)
        part = path.with_name(f"{filename}.{uuid4().hex}.part")
        part.write_bytes(content)
        part.replace(path)
    return str(path)


def set_photo(data, actor, place_id, content):
    require_admin(data, actor)
    place = find_place(data["places"], place_id)
    place["photo"] = save_picture(content, f"place{place_id}")
    log(data, actor, f"new picture for {place['name']}")


def image_slots(data):
    """Every picture space of the app: key -> title."""
    slots = {f"banner:{key}": f"Banner: {title}"
             for key, title in BANNERS.items()}
    for sport in list(DEFAULT_SPORTS) + list(data["sports"]):
        slots[f"sport:{sport}"] = f"Sport cover: {sport}"
    return slots


def set_image(data, actor, key, content):
    require_admin(data, actor)
    slots = image_slots(data)
    if key not in slots:
        raise ValueError("Choose a picture space.")
    size = BANNER_SIZE if key.startswith("banner:") else COVER_SIZE
    data["images"][key] = save_picture(content, "image", size)
    log(data, actor, f"new picture: {slots[key]}")


def remove_image(data, actor, key):
    require_admin(data, actor)
    if data["images"].pop(key, None):
        log(data, actor, f"removed picture: {key}")


def image_path(data, key):
    return local_picture(data["images"].get(key))


def remove_photo(data, actor, place_id):
    require_admin(data, actor)
    place = find_place(data["places"], place_id)
    place["photo"] = None
    log(data, actor, f"removed the picture of {place['name']}")


def photo_path(place):
    return local_picture(place["photo"]) if place else None


def open_day(data, actor, day, today=None):
    require_admin(data, actor)
    if not is_weekend(day):
        raise ValueError("Choose a Saturday or a Sunday.")
    if date.fromisoformat(str(day)) < (today or now_in_thailand().date()):
        raise ValueError("That day has passed.")
    if str(day) in data["open_days"]:
        raise ValueError("That day is already open.")
    data["open_days"] = sorted(data["open_days"] + [str(day)])
    log(data, actor, f"opened {day}")


def close_day(data, actor, day):
    """Close a weekend day. Its matches that are still open get cancelled."""
    require_admin(data, actor)
    if day not in data["open_days"]:
        raise ValueError("That day is not open.")
    data["open_days"].remove(day)
    for match in data["matches"]:
        if match["day"] == day and match["status"] == "open":
            match["status"] = "cancelled"
    log(data, actor, f"closed {day}")


def update_event(data, actor, match_id, day, slot, place_id, now=None,
                 time=None, end=None):
    """An admin moves an open match to another day, time or place."""
    require_admin(data, actor)
    now = now or now_in_thailand()
    match = find(data["matches"], match_id)
    if match["status"] != "open":
        raise ValueError("Only an open match can be changed.")
    online = is_online(match["sport"])
    if slot == CUSTOM:
        time, end = custom_window(time, end, online)
    else:
        if slot not in slots_for(day, data["open_days"]):
            raise ValueError("School is not open for matches at that time.")
        time, end = window(slot)
    if not slot_is_open(day, slot, now, False, time, end):
        raise ValueError("That time is already over. Choose a later time.")
    if online:
        place_id, place_name = None, PLACE_ONLINE
    elif place_id is None:
        place_name = PLACE_LATER
    else:
        place = find_place(data["places"], place_id)
        if not place["active"] or match["sport"] not in place["sports"]:
            raise ValueError("This place is not available for that sport.")
        if place_taken(data["matches"], place_id, day, slot, ignore=match_id,
                       time=time, end=end):
            raise ValueError("This place already has a match at that time.")
        place_name = place["name"]
    for player in match["A"] + match["B"]:
        if not can_use(level_of(data["players"], player), slot):
            raise ValueError(f"This time is not for the level of {player}.")
        if busy(data["matches"], player, day, slot, ignore=match_id,
                time=time, end=end):
            raise ValueError(f"{player} already has a match at that time.")
    match.update(day=str(day), slot=slot, time=time, end_time=end,
                 place=place_name, place_id=place_id)
    log(data, actor, f"changed match {match_id}: {day} {slot}, {place_name}")


def cancel_event(data, actor, match_id):
    """An admin cancels a match that is still open."""
    require_admin(data, actor)
    match = find(data["matches"], match_id)
    if match["status"] != "open":
        raise ValueError("Only an open match can be cancelled.")
    match["status"] = "cancelled"
    log(data, actor, f"cancelled match {match_id}")


def join(data, match_id, player, team="A", now=None, demo=False):
    require_player(data, player)
    players, matches = data["players"], data["matches"]
    match = find(matches, match_id)
    if match["status"] != "open":
        raise ValueError("This match is closed.")
    if not demo and too_late(match, now):
        raise ValueError("It is too late to join this match.")
    if match["invited"] and player != match["invited"]:
        raise ValueError("This duel is for another student.")
    if match["invited"]:
        team = "B"
    elif match["mode"] == "ranked":
        if is_full(match):
            raise ValueError("This match is full.")
        team = "A" if len(match["A"]) <= len(match["B"]) else "B"
    if team not in ("A", "B"):
        raise ValueError("Choose Team A or Team B.")
    if team_of(match, player):
        raise ValueError("You are already in this match.")
    if len(match[team]) >= SPORTS[match["sport"]][0]:
        raise ValueError("That team is full.")
    if not can_use(level_of(players, player), match["slot"]):
        raise ValueError("This time is not for your level.")
    if busy(matches, player, match["day"], match["slot"],
            time=match["time"], end=match.get("end_time")):
        raise ValueError("You already have a match at this time.")
    today = (now or now_in_thailand()).date()
    if not demo and len(open_matches_of(matches, player, today)) >= MAX_OPEN:
        raise ValueError(f"Finish a match first: the limit is {MAX_OPEN}.")
    match[team].append(player)
    if match["mode"] == "ranked":
        balance(data, match)
    track_fill(match, now)


def leave(data, match_id, player, now=None, demo=False):
    require_player(data, player)
    matches = data["matches"]
    match = find(matches, match_id)
    team = team_of(match, player)
    if match["status"] != "open" or not team:
        raise ValueError("You cannot leave this match.")
    if (match["mode"] == "ranked" and is_full(match) and not demo
            and (now or now_in_thailand()) >= start_of(match)):
        raise ValueError("A ranked match cannot be left after it starts. "
                         "Send the score or ask the teacher.")
    if match["invited"] and match["B"]:
        match["status"] = "cancelled"
        return
    match[team].remove(player)
    if not match["A"] and not match["B"]:
        matches.remove(match)
    else:
        if match["mode"] == "ranked":
            balance(data, match)
        track_fill(match, now)


def creator_of(match):
    return match.get("created_by") or (match["A"][0] if match["A"] else None)


def cancel_own(data, match_id, player, now=None, demo=False):
    """The player who made a match can take it away while it is open.
    Alone in it: it disappears (a mistake leaves no trace in the statistics).
    With others: it is cancelled and they see that."""
    require_player(data, player)
    match = find(data["matches"], match_id)
    if match["status"] != "open" or creator_of(match) != player:
        raise ValueError("Only the player who made an open match can cancel it.")
    if (match["mode"] == "ranked" and is_full(match) and not demo
            and (now or now_in_thailand()) >= start_of(match)):
        raise ValueError("A ranked match cannot be cancelled after it starts. "
                         "Send the score or ask the teacher.")
    if len(match["A"]) + len(match["B"]) <= 1:
        data["matches"].remove(match)
    else:
        match["status"] = "cancelled"


def winner(sport, score_a, score_b):
    """Turn a score into 'A', 'B' or 'draw'."""
    if not (0 <= score_a <= 200 and 0 <= score_b <= 200):
        raise ValueError("Scores must be from 0 to 200.")
    if score_a > score_b:
        return "A"
    if score_b > score_a:
        return "B"
    if not SPORTS[sport][1]:
        raise ValueError("This sport cannot end in a draw.")
    return "draw"


def report(data, match_id, player, score_a, score_b, now=None, demo=False,
           minutes=None):
    """One player sends the score (and, if they want, how long they played)."""
    require_player(data, player)
    match = find(data["matches"], match_id)
    if match["status"] != "open" or not team_of(match, player):
        raise ValueError("Only a player in an open match can report.")
    if not is_full(match):
        raise ValueError("Both teams must be full first.")
    if not demo and (now or now_in_thailand()) < start_of(match):
        raise ValueError("The match has not started yet.")
    result = winner(match["sport"], score_a, score_b)
    if minutes is not None and not 1 <= int(minutes) <= 300:
        raise ValueError("Minutes played must be from 1 to 300.")
    match.update(status="waiting", result=result,
                 score=[score_a, score_b], reported_by=player,
                 reported_at=stamp_now(now),
                 minutes=None if minutes is None else int(minutes))


def same_players_count(matches, match, today):
    """How many counted ranked matches these players had in 7 days."""
    group = set(match["A"] + match["B"])
    start = str(today - timedelta(days=6))
    return sum(1 for m in matches
               if m["scored"] and m["sport"] == match["sport"]
               and set(m["A"] + m["B"]) == group
               and m["confirmed_on"] >= start)


def accept(matches, match, today):
    match["scored"] = (match["mode"] == "ranked" and same_players_count(
        matches, match, today) < WEEKLY_LIMIT)
    match["seq"] = max([m["seq"] or 0 for m in matches], default=0) + 1
    match["confirmed_on"] = str(today)
    match["status"] = "confirmed"


def answer(data, match_id, player, agrees, today=None):
    """A player from the OTHER team agrees or disagrees."""
    require_player(data, player)
    matches = data["matches"]
    match = find(matches, match_id)
    if match["status"] != "waiting":
        raise ValueError("There is no result to confirm.")
    mine = team_of(match, player)
    if not mine or mine == team_of(match, match["reported_by"]):
        raise ValueError("Only the other team can confirm.")
    if agrees:
        accept(matches, match, today or now_in_thailand().date())
    else:
        match["status"] = "disputed"


def resolve(data, match_id, actor, score_a=None, score_b=None, today=None):
    """The teacher decides a match that is disputed, waiting, or full and
    without a score. No score means cancel."""
    require_teacher(data, actor)
    matches = data["matches"]
    match = find(matches, match_id)
    stuck = match["status"] == "open" and is_full(match)
    if match["status"] not in ("waiting", "disputed") and not stuck:
        raise ValueError("This match does not need a decision.")
    if score_a is None:
        match["status"] = "cancelled"
        log(data, actor, f"cancelled match {match_id}")
        return
    match["result"] = winner(match["sport"], score_a, score_b)
    match["score"] = [score_a, score_b]
    accept(matches, match, today or now_in_thailand().date())
    log(data, actor, f"decided match {match_id}: {score_a}-{score_b}")
