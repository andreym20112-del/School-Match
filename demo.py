"""Sample data for presentations. It lives in demo.db, never in the real
database."""
from datetime import timedelta

import accounts
import database
import school_match as sm

PIN = "246810"
STUDENTS = {"Ant": "M3/1", "Beam": "M3/2", "Cake": "M5/4", "Dream": "M2/6",
            "Earth": "M6/1", "Fah": "M4/3", "Game": "M1/4", "Ice": "M6/11",
            "June": "M3/5", "Kan": "M4/8"}
TT, BAD = "Table Tennis (singles)", "Badminton (doubles)"
# past ranked matches: sport, players, did the first player's team win?
PAST = [
    (TT, ["Ant", "Beam"], True), (TT, ["Ant", "Cake"], True),
    (TT, ["Beam", "Cake"], True), (TT, ["Ant", "Dream"], True),
    (TT, ["Dream", "Cake"], False), (TT, ["Beam", "Dream"], True),
    (TT, ["Ant", "Earth"], True), (TT, ["Earth", "Cake"], True),
    (TT, ["Ant", "Fah"], True), (TT, ["Fah", "Beam"], False),
    (BAD, ["Ant", "Beam", "Cake", "Dream"], True),
    (BAD, ["Ant", "Earth", "Fah", "June"], True),
    (BAD, ["Beam", "Cake", "June", "Kan"], False),
    (BAD, ["Ant", "Dream", "Kan", "Earth"], True),
]


def create(path, real_path):
    """Make demo.db once. It copies the real places and pictures."""
    database.create(path)
    if database.load(path)["players"]:
        return
    real = None
    if real_path.exists():
        database.create(real_path)
        real = database.load(real_path)
    with database.transaction(path) as data:
        if data["players"]:  # another browser made it just now
            return
        if real:
            for part in ("places", "sports", "images"):
                data[part] = real[part]
        sm.use_sports(data["sports"])
        accounts.create_teacher(data, "Teacher", PIN)
        for name, class_name in STUDENTS.items():
            accounts.new_account(data["players"], name, PIN, "student",
                                 "active", class_name)
        fill(data)


def place_for(data, sport):
    for place in data["places"]:
        if place["active"] and sport in place["sports"]:
            return place["id"]
    return sm.add_place(data, "Teacher", f"Demo place {len(data['places'])}",
                        [sport])["id"]


def sample_times(data, match, number):
    """Made-up times and answers, so the Statistics page has something to
    show in the presentation."""
    start = sm.start_of(match)
    made = start - timedelta(hours=20 + number)
    wait = 5 + 7 * (number % 4)
    match.update(
        created_at=sm.stamp_now(made),
        first_join_at=sm.stamp_now(made + timedelta(minutes=wait)),
        full_at=sm.stamp_now(made + timedelta(minutes=wait + 10 * (number % 3))),
        reported_at=sm.stamp_now(start + timedelta(minutes=45)),
        minutes=25 + 5 * (number % 5))
    for turn, name in enumerate(match["A"] + match["B"]):
        if (number + turn) % 3:
            data["feedback"].append({
                "match_id": match["id"], "player": name,
                "knew": sm.KNEW[(number + turn) % 3],
                "would": sm.WOULD[1 if turn % 2 else (number % 3)],
                "at": sm.stamp_now(start + timedelta(hours=1))})
    for turn, name in enumerate(("Padel", "Padel", "Frisbee", "Padel")):
        if number == 0:
            data["suggestions"].append({
                "at": sm.stamp_now(), "by": list(STUDENTS)[turn],
                "sport": name})


def fill(data):
    today = sm.now_in_thailand().date()
    day = today - timedelta(days=60)
    for number, (sport, names, first_wins) in enumerate(PAST):
        day += timedelta(days=1)
        match = sm.create_match(data, names[0], sport, day,
                                sm.slots_for(day, [], True)[-1],
                                place_for(data, sport), demo=True,
                                mode="ranked")
        for name in names[1:]:
            sm.join(data, match["id"], name, demo=True)
        a_wins = (names[0] in match["A"]) == first_wins
        score = (11, 7) if a_wins else (7, 11)
        sm.report(data, match["id"], match["A"][0], *score, demo=True)
        sm.answer(data, match["id"], match["B"][0], True, today=day)
        sample_times(data, match, number)
    slot = sm.slots_for(today, [], True)[-1]
    lobby = sm.create_match(data, "Beam", BAD, today, slot,
                            place_for(data, BAD), demo=True, mode="ranked")
    for name in ("Cake", "Dream"):
        sm.join(data, lobby["id"], name, demo=True)
    tomorrow = today + timedelta(days=1)
    sm.challenge(data, "Earth", "Ant", TT, tomorrow,
                 sm.slots_for(tomorrow, [], True)[-1], place_for(data, TT),
                 "ranked", demo=True)
